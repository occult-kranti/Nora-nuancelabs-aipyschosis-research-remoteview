"""Validate a fully locked offline five-scene run and score all decisions.

Usage: python models/score.py DIRECTORY [--commitment ORIGINAL_RECEIPT]
Only local standard-library calculations. Compare with a separately kept original
commitment when available. Matching files alone cannot attest to lock chronology,
the provenance of predictions, or absence of early access to the key.
"""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import random

from design import CUES, FAMILIES, MODES, NEW, SCENES

CONDITIONS = ('blind', 'informative', 'misleading')
HEADS = ('native', 'trained')
FIELDS = ('family', 'code', 'mode', 'condition', 'cue', 'cue_scene', 'target',
          'native', 'native_result', 'trained', 'trained_result', 'native_gap', 'trained_gap')
LOCKS = {
    'commitment.json': ['training.json', 'blind.json', 'key.json'],
    'blind-lock.json': [f+'-blind.json' for f in FAMILIES],
    'control-lock.json': ['controls.json'] + [f+'-controls.json' for f in FAMILIES],
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    d = dict(pairs)
    check(len(d) == len(pairs), 'Duplicate JSON field')
    return d


def parse(raw):
    return json.loads(raw.decode('utf8'), object_pairs_hook=unique)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def locked_inputs(folder, commitment=None):
    """Check all three manifests before parsing any study data, including labels."""
    receipts = {name: (folder / name).read_bytes() for name in LOCKS}
    manifests = {name: parse(b) for name, b in receipts.items()}
    if commitment is not None:
        check(parse(commitment.read_bytes()) == manifests['commitment.json'],
              'Different study commitment')
    for name, keys in LOCKS.items():
        record = manifests[name]
        check(type(record) is dict and set(record) == set(keys), 'Invalid manifest: '+name)
    files = {}
    for name, keys in LOCKS.items():
        for k in keys:
            raw = (folder / k).read_bytes()
            check(sha(raw) == manifests[name][k], 'Changed input: '+k)
            files[k] = raw
    return ({k: parse(raw) for k, raw in files.items()},
            {k: sha(v) for k, v in receipts.items()})


def integer(x, size=5):
    return type(x) is int and 0 <= x < size


def records(data, key, n, fields):
    rows = data[key]
    check(type(rows) is list and len(rows) == n and
          all(type(r) is dict and set(r) == set(fields.split()) and
              type(r['code']) is int for r in rows), 'Wrong format or row count: '+key)
    return rows


def validate(data):
    # Regenerate only the fixed training pool and code schedule from design.prepare.
    rnd = random.Random(47021)
    codes = rnd.sample(range(100000, 1000000), 450)
    expected = []
    for y, (adj, noun) in enumerate(CUES):
        cues = [a+' '+b for a in adj for b in noun] + ['none']*10
        for i, cue in enumerate(cues):
            expected.append(dict(code=codes.pop(), mode=MODES[i % 2], cue=cue, label=y))
    rnd.shuffle(expected)
    train = records(data, 'training.json', 250, 'code mode cue label')
    check(train == expected and all(integer(r['label']) for r in train),
          'Wrong training labels, cues or schedule')
    blind = records(data, 'blind.json', 200, 'code mode cue')
    check(all(r['code'] == c and r['cue'] == 'none' and r['mode'] in MODES
              for c, r in zip(codes, blind)) and
          Counter(r['mode'] for r in blind) == Counter({m: 100 for m in MODES}),
          'Wrong blind code, cue or mode assignment')
    keys = records(data, 'key.json', 200, 'code target wrong variant')
    check(all(k['code'] == c and all(integer(k[j]) for j in ('target', 'wrong', 'variant'))
              and k['target'] != k['wrong'] for c, k in zip(codes, keys)),
          'Inconsistent labels or codes')
    controls = records(data, 'controls.json', 400, 'code mode cue')
    check(controls == [dict(r, cue=NEW[k[field]][k['variant']])
                       for field in ('target', 'wrong') for r, k in zip(blind, keys)],
          'Control cues or order do not match the committed labels')
    for family in FAMILIES:
        for stage, inputs in (('blind', blind), ('controls', controls)):
            name = f'{family}-{stage}.json'
            preds = records(data, name, len(inputs), 'code native trained native_gap trained_gap')
            for i, (p, r) in enumerate(zip(preds, inputs), 1):
                check(p['code'] == r['code'] and all(integer(p[h]) for h in HEADS),
                      f'Unexpected choice or code in {name} at row {i}')
                for h in HEADS:
                    gap = p[h+'_gap']
                    check(type(gap) in (int, float) and math.isfinite(gap) and gap >= 0,
                          f'Invalid {h} gap in {name} at row {i}')


def ledger(data):
    for family in FAMILIES:
        for j, condition in enumerate(CONDITIONS):
            stage = 'controls' if j else 'blind'
            offset = 200 if j == 2 else 0
            for i, k in enumerate(data['key.json']):
                r = data[stage+'.json'][offset+i]
                p = data[f'{family}-{stage}.json'][offset+i]
                cue_scene = '' if j == 0 else SCENES[k['target' if j == 1 else 'wrong']]
                row = dict(family=family, **r, condition=condition, cue_scene=cue_scene,
                           target=SCENES[k['target']])
                for h in HEADS:
                    row[h] = SCENES[p[h]]
                    row[h+'_result'] = 'Hit' if p[h] == k['target'] else 'Miss'
                    row[h+'_gap'] = p[h+'_gap']
                yield row


def exact95(k, n=200):
    """Two-sided, equal-tailed Clopper-Pearson interval."""
    def bound(s):
        if s == 0:
            return 0.0
        lo, hi = 0.0, 1.0
        weights = [(j, math.comb(n, j)) for j in range(s, n+1)]
        for _ in range(55):
            p = (lo + hi) / 2
            tail = math.fsum(c * p**j * (1-p)**(n-j) for j, c in weights)
            if tail < .025:
                lo = p
            else:
                hi = p
        return (lo + hi) / 2
    return [bound(k), 1 - bound(n-k)]


def blind_p(k):
    # Binomial(200, 1/5), upper tail. Exact integer numerator and denominator.
    return sum(math.comb(200, j)*4**(200-j) for j in range(k, 201)) / 5**200


def permutation_p(a, b):
    # Assign exactly 100 of 200 fixed outcomes to the Analytical wording.
    hits = a+b
    return sum(math.comb(hits, j)*math.comb(200-hits, 100-j)
               for j in range(101) if abs(2*j-hits) >= abs(a-b)) / math.comb(200, 100)


def paired(first, second):
    check(len(first) == len(second) == 200 and
          all(a['code'] == b['code'] and a['target'] == b['target']
              for a, b in zip(first, second)), 'Invalid blind pairing')
    counts = Counter((a['trained'] == a['target'], b['trained'] == b['target'])
                     for a, b in zip(first, second))
    a, b = counts[True, False], counts[False, True]
    d = a+b
    p = min(1., 2*sum(math.comb(d, j) for j in range(min(a, b)+1)) / 2**d)
    return dict(flan_only=a, smol_only=b, both=counts[True, True],
                neither=counts[False, False], difference=(a-b)/200, p=p)


def distribution(rows, field):
    counts = Counter(r[field] for r in rows)
    return {s: counts[s] for s in SCENES}


def metrics(rows, h, condition):
    def count(subset):
        n = len(subset)
        k = sum(r[h] == r['target'] for r in subset)
        return dict(n=n, hits=k, misses=n-k, rate=k/n)
    result = count(rows)
    modes = {m: count([r for r in rows if r['mode'] == m]) for m in MODES}
    a, b = (modes[m]['hits'] for m in MODES)
    followed = None if condition == 'blind' else sum(r[h] == r['cue_scene'] for r in rows)
    result.update(modes=modes, difference=(a-b)/100, choices=distribution(rows, h),
                  cue_followed=followed, cue_rate=None if followed is None else followed/200,
                  confusion={s: distribution([r for r in rows if r['target'] == s], h)
                             for s in SCENES})
    if h == 'trained' and condition == 'blind':
        k = result['hits']
        result.update(interval95=exact95(k), p=blind_p(k), mode_p=permutation_p(a, b))
    return result


def summarize(rows, receipts):
    groups = {(f, c): [r for r in rows if r['family'] == f and r['condition'] == c]
              for f in FAMILIES for c in CONDITIONS}
    families = {}
    for f in FAMILIES:
        families[f] = {}
        for c in CONDITIONS:
            subset = groups[f, c]
            m = {h: metrics(subset, h, c) for h in HEADS}
            m['trained_minus_native'] = (m['trained']['hits'] - m['native']['hits']) / 200
            m['changed_choices'] = sum(r['trained'] != r['native'] for r in subset)
            if c != 'blind':
                m['minus_blind'] = {h: (m[h]['hits'] - families[f]['blind'][h]['hits']) / 200
                                    for h in HEADS}
            families[f][c] = m
    first, second = sorted([families[f]['blind']['trained'] for f in FAMILIES],
                           key=lambda result: result['p'])
    first['p_holm'] = min(1., 2*first['p'])
    second['p_holm'] = max(first['p_holm'], second['p'])
    return dict(
        study='Local five-scene text classification pilot', codes=200, rows=len(rows),
        chance=.2, scenes=SCENES, target_counts=distribution(groups['flan', 'blind'], 'target'),
        receipt_sha256=receipts, families=families,
        paired=paired(groups['flan', 'blind'], groups['smol', 'blind']),
        interpretation=[
            'One target per code, shared across all decisions. Do not pool repeated passes.',
            'Only trained blind results are primary. The two upper-tail binomial tests against 20% '
            'share one Holm family. Individual exact 95% intervals are unadjusted.',
            'Paired is FLAN minus Smol on trained blind decisions with two-sided exact McNemar.',
            'Difference is Analytical minus Intuitive. Mode p is an exploratory exact two-sided '
            'permutation test conditional on total hits. All rates and differences are proportions.',
            'Confusion matrices use targets as rows and selected classes as columns. Cue following '
            'counts a choice matching the supplied scene. Misleading cues point to a wrong scene.',
            'Native decisions and both cue conditions are descriptive. This offline test uses '
            'synthetic inputs and no Nuance personas. A digest cannot establish independent custody.'
        ])


def score(folder, commitment=None):
    outputs = (folder/'outcomes.csv', folder/'summary.json')
    check(not any(p.exists() for p in outputs), 'Refusing to replace existing output')
    inputs, receipts = locked_inputs(folder, commitment)
    validate(inputs)
    rows = list(ledger(inputs))
    report = summarize(rows, receipts)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    payloads = (stream.getvalue(), json.dumps(report, indent=2, allow_nan=False)+'\n')
    created = []
    try:
        for path, text in zip(outputs, payloads):
            with path.open('x', encoding='utf8', newline='') as output:
                created.append(path)
                output.write(text)
    except OSError:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--commitment', type=Path, help='Separately saved original commitment')
    args = parser.parse_args()
    try:
        score(args.directory, args.commitment)
    except (OSError, ValueError, OverflowError) as err:
        parser.error(str(err))
    print('Validated all three manifests. Saved outcomes.csv and summary.json.')
