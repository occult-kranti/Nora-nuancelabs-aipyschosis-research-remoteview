"""Offline analysis of recorded confidence and trial correctness. Python 3.9+.

Run python calibration.py INPUT_DIR OUTPUT_DIR. See calibration.md for the
frozen plan, provenance and limitations. No dependencies or network calls.
"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from math import exp, fsum, isfinite, log, log1p, sqrt
from pathlib import Path
import io
import json
import random

PLAN = 'f58fa330cae7dae35bfd20bb62ff80d6debdba753613592568b3d947f10523f9'
SHA = {
    'greg.csv':'cd4d7a63796d1433de180876f2edb578b70c98c8574859c664a7c4578f7e501a',
    'greg_session.csv':'d2d22911e27c02ebe2fb0c37425b0a82b6efda35dde65605c48756bbe8bb8dd8',
    'gtransform.zip':'a3f7209b113d3b6f2f9c60db198aa38e3787daf6d504407ed67549556b54439c',
}
CREDIT = """Contains information from Greg Kolodziejzyk's 13-year associative remote
viewing experiment results and its session-level derivative. Both are made
available under the Open Data Commons Attribution License 1.0.
https://opendatacommons.org/licenses/by/1-0/
Trial archive by Greg Kolodziejzyk https://doi.org/10.5281/zenodo.14165916
Session transformation by Adrian Ryan https://doi.org/10.5281/zenodo.14165838
Changes include binary outcome recoding, session reconstruction, a temporal
split and new statistical estimates. Retain this notice with derived files.
"""
BINS = ('<1', '[1,1.5)', '[1.5,2)', '[2,2.5)', '>=2.5')
N_BOOT = 20000


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_inputs(src):
    raw = {}
    for name, expected in SHA.items():
        data = (src/name).read_bytes()
        check(sha256(data).hexdigest() == expected, 'SHA-256 mismatch for '+name)
        if name.endswith('.csv'):
            raw[name] = data
    def records(name):
        return csv.DictReader(io.StringIO(raw[name].decode('utf-8-sig'), newline=''))
    rows = []
    for r in records('greg.csv'):
        t = datetime.strptime(r['RV Date MST']+' '+r['RV Time MST'], '%d/%m/%Y %H:%M:%S')
        feedback = datetime.strptime(r['Feedback Date MST'], '%d/%m/%Y').date()
        score, observed = float(r['Conf.Score']), int(r['Right.Wrong'])
        check(isfinite(score) and observed in (-1, 1), 'Invalid score or outcome')
        rows.append((t, feedback, score, int(observed == 1)))
    rows.sort(key=lambda r: r[0])
    sessions, trial, hits = [], Counter(), Counter()
    last, tag = None, 0
    for t, day, score, y in rows:
        if last is None or t-last > timedelta(minutes=30):
            tag += 1
        last = t
        trial[tag] += 1
        hits[tag] += y
        sessions.append((t.year, day, score, y, tag, day < t.date()))
    published = [(int(r['Session']), int(r['N']), int(r['hits']))
                 for r in records('greg_session.csv')]
    check(tag == 825 and published == [(k, trial[k], hits[k]) for k in range(1, tag+1)],
          'Session counts disagree with the published transformation')
    check(len(rows) == 5677 and max(x[0] for x in sessions) == 2011, 'Unexpected archive span')
    return sessions


def logistic(z):
    return 1/(1+exp(-z)) if z >= 0 else exp(z)/(1+exp(z))


def fit(train):
    """Newton optimization for a standardized single predictor with ridge slope."""
    n = len(train)
    mu = fsum(r[2] for r in train)/n
    sd = sqrt(fsum((r[2]-mu)**2 for r in train)/n)
    points = [((x-mu)/sd, y) for _, _, x, y, _, _ in train]
    base = sum(y for x, y in points)/n
    a, b = log(base/(1-base)), 0.
    for _ in range(50):
        parts = [(x, y, logistic(a+b*x)) for x, y in points]
        g0 = fsum(p-y for x, y, p in parts)
        g1 = fsum((p-y)*x for x, y, p in parts) + b
        h00 = fsum(p*(1-p) for x, y, p in parts)
        h01 = fsum(p*(1-p)*x for x, y, p in parts)
        h11 = fsum(p*(1-p)*x*x for x, y, p in parts) + 1.
        det = h00*h11-h01**2
        da, db = (g0*h11-g1*h01)/det, (g1*h00-g0*h01)/det
        a, b = a-da, b-db
        if max(abs(da), abs(db)) < 1e-12:
            return dict(mean=mu, sd=sd, intercept=a, slope=b, rate=base,
                        log_odds_per_point=b/sd, odds_ratio_per_point=exp(b/sd))
    raise ValueError('Model failed to converge')


def components(test):
    """Transitive closure of shared sessions or valid feedback dates."""
    parent = list(range(len(test)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    first = {}
    for i, (_, day, _, _, session, invalid) in enumerate(test):
        keys = [session] if invalid else [session, day]
        for key in keys:
            parent[root(i)] = root(first.setdefault(key, i))
    clusters = defaultdict(list)
    for i in range(len(test)):
        clusters[root(i)].append(i)
    return list(clusters.values())  # insertion order follows earliest viewing


def quantile(values, p):
    j = (len(values)-1)*p
    k = int(j)
    return values[k]+(j-k)*(values[k+1]-values[k])


def bootstrap(groups, differences, block, seed):
    """Resample clusters or circular blocks of clusters. Weight by trial count."""
    rng = random.Random(seed)
    n = len(groups)
    stats = [(len(g), *(fsum(d[i] for i in g) for d in differences)) for g in groups]
    series = [[], []]
    for _ in range(N_BOOT):
        draws = []
        for _ in range((n+block-1)//block):
            first = rng.randrange(n)
            draws.extend(stats[(first+j) % n] for j in range(block))
        draws = draws[:n]
        total = sum(r[0] for r in draws)
        for j, values in enumerate(series):
            values.append(fsum(r[j+1] for r in draws)/total)
    for values in series:
        values.sort()
    return [[quantile(v, .025), quantile(v, .975)] for v in series]


def analyze(source):
    rows = read_inputs(source)
    earlier = [r for r in rows if r[0] < 2011]
    train = [r for r in earlier if r[1].year < 2011]
    test = [r for r in rows if r[0] == 2011]
    check(not {r[4] for r in train} & {r[4] for r in test}, 'Session crosses split')
    model = fit(train)
    ledger = []
    for i, (_, _, x, y, session, _) in enumerate(test, 1):
        p = logistic(model['intercept'] + model['slope']*(x-model['mean'])/model['sd'])
        classify = lambda yes: 'Hit' if yes else 'Miss'
        ledger.append(dict(id=i, session_id=session, outcome=classify(y), confidence=x,
                           probability=p, prediction=classify(p >= .5), correct=int((p >= .5) == y)))
    n = len(test)
    y = [r[3] for r in test]
    strengths = [r['probability'] for r in ledger]
    losses, metrics = {}, {}
    for key, probs in [('confidence', strengths), ('training_rate', [model['rate']]*n), ('half', [.5]*n)]:
        losses[key] = [(p-a)**2 for p, a in zip(probs, y)]
        metrics[key] = dict(mean_probability=fsum(probs)/n, brier=fsum(losses[key])/n,
                            log_loss=-fsum(log(p) if a else log1p(-p) for p, a in zip(probs, y))/n)
    groups = components(test)
    references = ['training_rate', 'half']
    differences = [[a-b for a,b in zip(losses['confidence'], losses[k])] for k in references]
    single = bootstrap(groups, differences, 1, 47021)
    block = bootstrap(groups, differences, 4, 47022)
    contrasts = {k: dict(difference=fsum(differences[i])/n, cluster95=single[i], block95=block[i])
                 for i,k in enumerate(references)}
    table = []
    for j, label in enumerate(BINS):
        idx = [i for i,r in enumerate(test) if sum(r[2] >= t for t in (1., 1.5, 2., 2.5)) == j]
        actual = sum(y[i] for i in idx)
        table.append(dict(band=label, n=len(idx), hits=actual, misses=len(idx)-actual,
                          observed=actual/len(idx), predicted=fsum(strengths[i] for i in idx)/len(idx)))
    report = dict(plan_sha256=PLAN, sources=SHA, attribution=CREDIT, verified_sessions=825,
                  archive_n=len(rows), archive_hits=sum(r[3] for r in rows),
                  train_n=len(train), train_hits=sum(r[3] for r in train), embargoed=len(earlier)-len(train),
                  train_sessions=len({r[4] for r in train}), model=model, test_year=2011, test_n=n,
                  test_hits=sum(y), test_misses=n-sum(y), test_rate=sum(y)/n,
                  test_sessions=len({r[4] for r in test}), valid_feedback_days=len({r[1] for r in test if not r[5]}),
                  invalid_feedback_dates=sum(r[5] for r in test), components=len(groups),
                  component_sizes=list(map(len, groups)), bootstrap_draws=N_BOOT, performance=metrics,
                  brier_model_minus_baseline=contrasts, reliability=table,
                  threshold_correct=sum(r['correct'] for r in ledger),
                  threshold_predicted_hits=sum(r['prediction']=='Hit' for r in ledger),
                  caution='Conditional estimates for the fitted model on one historical archive. '
                          'The score may be influenced by reporting practices or feedback. '
                          'No mechanism can be inferred from this association.')
    return ledger, table, report


def save(source, destination):
    ledger, table, report = analyze(source)
    destination.mkdir(parents=True, exist_ok=True)
    names = ('calibration-results.csv', 'reliability.csv', 'calibration-summary.json', 'ATTRIBUTION.txt')
    check(not any((destination/name).exists() for name in names), 'Refusing to overwrite previous output')
    for name, rows in zip(names, (ledger, table)):
        with (destination/name).open('x', encoding='utf8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    with (destination/names[2]).open('x', encoding='utf8', newline='\n') as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write('\n')
    with (destination/names[3]).open('x', encoding='utf8', newline='\n') as f:
        f.write(CREDIT)
    print('All 825 session tallies verified. Wrote summary, reliability table, ledger and attribution.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_dir', type=Path)
    parser.add_argument('output_dir', type=Path)
    args = parser.parse_args()
    try:
        save(args.input_dir, args.output_dir)
    except (ValueError, OSError) as error:
        parser.error(str(error))
