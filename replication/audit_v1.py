"""Independent, post-hoc V1 diagnostics. Python standard library, read-only, one thread."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import comb, factorial, fsum, isclose
from pathlib import Path
import re
from statistics import mean

FAMILIES = ('flan', 'smol')
CONDITIONS = ('blind', 'informative', 'misleading')
SCENES = ('desert dunes', 'glacier valley', 'erupting volcano', 'city at night', 'forest waterfall')


def check(test, description):
    if not test:
        raise ValueError(description)


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def inventory(models):
    run = models/'run'
    files = {}
    for name in ('commitment.json', 'blind-lock.json', 'control-lock.json'):
        if name != 'control-lock.json':
            check(load(models/name) == load(run/name), 'Retained receipt mismatch')
        for f, digest in load(run/name).items():
            check(Path(f).name == f and sha256((run/f).read_bytes()).hexdigest() == digest, f)
            files[f] = load(run/f)
    with (run/'outcomes.csv').open(encoding='utf8') as stream:
        rows = list(csv.DictReader(stream))
    indexed = {(r['family'], r['condition'], int(r['code'])): r for r in rows}
    check(len(rows) == len(indexed) == 1200, 'Expected 1,200 unique records')
    for family in FAMILIES:
        for j, condition in enumerate(CONDITIONS):
            stage = 'controls' if j else 'blind'
            for i, key in enumerate(files['key.json']):
                pos = i + (200 if j == 2 else 0)
                prompt = files[stage+'.json'][pos]
                pred = files[family+'-'+stage+'.json'][pos]
                r = indexed[family, condition, key['code']]
                check(key['code'] == prompt['code'] == pred['code'] and
                      prompt['mode'] == r['mode'] and prompt['cue'] == r['cue'] and
                      SCENES[key['target']] == r['target'], 'Input mismatch')
                cue_label = '' if not j else SCENES[key['target' if j == 1 else 'wrong']]
                check(r['cue_scene'] == cue_label, 'Cue mismatch')
                for h in ('native', 'trained'):
                    outcome = 'Hit' if r[h] == r['target'] else 'Miss'
                    check(r[h] == SCENES[pred[h]] and r[h+'_result'] == outcome and
                          float(r[h+'_gap']) == pred[h+'_gap'], 'Decision mismatch')
    return files['training.json'], rows, load(run/'summary.json')


def upper(n, k, p):
    return fsum(comb(n, j) * p**j * (1-p)**(n-j) for j in range(k, n+1))


def conditional_tail(guess, target, hits):
    """Exact one-sided tail under random matching with both class margins fixed.

    Count placements of j disjoint matches in the five class blocks. Multiply
    by (n-j)! to complete a permutation, then invert the binomial moments.
    """
    n, ways = sum(target.values()), [1]
    for label in SCENES:
        a, b = guess[label], target[label]
        block = [comb(a, k)*comb(b, k)*factorial(k) for k in range(min(a, b)+1)]
        out = [0]*(len(block)+len(ways)-1)
        for i, x in enumerate(ways):
            for j, y in enumerate(block):
                out[i+j] += x*y
        ways = out
    moments = [x*factorial(n-j) for j, x in enumerate(ways)]
    exact = [sum((-1)**(j-k)*comb(j, k)*moments[j] for j in range(k, len(ways)))
             for k in range(len(ways))]
    check(min(exact) >= 0 and sum(exact) == factorial(n), 'Permutation count')
    return sum(exact[hits:])/factorial(n)


def blind_audit(rows, reported):
    guesses = Counter(r['trained'] for r in rows)
    targets = Counter(r['target'] for r in rows)
    hits = Counter(r['target'] for r in rows if r['trained'] == r['target'])
    k = sum(hits.values())
    a = sum(r['mode'] == 'Analytical' and r['target'] == r['trained'] for r in rows)
    p_mode = sum(comb(100, i)*comb(100, k-i) for i in range(max(k-100, 0), min(k, 100)+1)
                 if abs(2*i-k) >= abs(2*a-k))/comb(200, k)
    lo, hi = reported['interval95']
    check(k == reported['hits'] and isclose(reported['p'], upper(200, k, .2)) and
          isclose(reported['mode_p'], p_mode) and
          isclose(upper(200, k, lo), .025) and isclose(upper(200, 200-k, 1-hi), .025),
          'Primary estimate or exact probability mismatch')
    return dict(hits=k, p=upper(200, k, .2), wording_p=p_mode,
                balanced_accuracy=mean(hits[s]/targets[s] for s in SCENES),
                fixed_margin_expected_hits=sum(guesses[s]*targets[s] for s in SCENES)/200,
                fixed_margin_p=conditional_tail(guesses, targets, k),
                native_dominant_count=max(Counter(r['native'] for r in rows).values()))


def tokens(text):
    return set(re.findall('[a-z]+', text.lower()))


def dictionary(train):
    words, menu = defaultdict(set), defaultdict(set)
    for r in train:
        if r['cue'] != 'none':
            for w in tokens(r['cue']):
                words[w].add(SCENES[r['label']])
    for s in SCENES:
        for w in tokens(s):
            menu[w].add(s)

    def match(phrase, source):
        cue = tokens(phrase)
        index = [words] if source == 'train' else [words, menu]
        options = set().union(*(d.get(t, set()) for d in index for t in cue))
        if not options and source == 'prefix':
            options = set().union(*(labels for d in index for w, labels in d.items()
                                    if len(w) >= 4 and any(t[:4] == w[:4] for t in cue)))
        return options
    return words, match


def lexical_audit(rows, match):
    """Expected score under uniform tie breaking and uniform fallback. No test labels in lookup."""
    result = {}
    for source in ('train', 'menu', 'prefix'):
        sets = [match(r['cue'], source) for r in rows]
        def expected(field):
            return fsum((r[field] in (s or SCENES))/len(s or SCENES)
                        for r, s in zip(rows, sets))
        result[source] = dict(coverage=sum(bool(s) for s in sets),
                              ambiguous=sum(len(s) > 1 for s in sets),
                              uncovered=sorted({r['cue'] for r, s in zip(rows, sets) if not s}),
                              expected_hits=expected('target'), expected_follows=expected('cue_scene'))
    return result


def follow(rows, match):
    groups = defaultdict(list)
    for r in rows:
        groups[r['cue']].append(r['trained'] == r['cue_scene'])
    rates = [mean(values) for values in groups.values()]
    unseen = [v for cue, values in groups.items() if not match(cue, 'menu') for v in values]
    return dict(followed=sum(sum(v) for v in groups.values()), phrase_macro=mean(rates),
                unique_phrases=len(groups), frequency_range=[min(map(len, groups.values())),
                                                            max(map(len, groups.values()))],
                no_exact_overlap=[sum(unseen), len(unseen)], worst=min(rates), best=max(rates))


def audit(models):
    train, rows, report = inventory(models)
    select = lambda f, c: [r for r in rows if r['family'] == f and r['condition'] == c]
    code_set = {r['code'] for r in rows}
    by_label = Counter((r['label'], r['mode'], r['cue'] == 'none') for r in train)
    check(len(train) == len({r['code'] for r in train}) == 250 and len(code_set) == 200 and
          not code_set.intersection(str(r['code']) for r in train) and
          all(by_label[y, m, blank] == (5 if blank else 20) for y in range(5)
              for m in ('Analytical', 'Intuitive') for blank in (True, False)), 'Training balance')
    cues = {r['cue'] for r in train if r['cue'] != 'none'}
    held = {r['cue'] for r in rows if r['cue'] != 'none'}
    words, match = dictionary(train)
    train_stats = dict(training_phrases=len(cues), test_phrases=len(held),
                       shared_phrases=sorted(cues & held), tokens=len(words),
                       class_exclusive=sum(len(v) == 1 for v in words.values()),
                       train_overlap=sum(bool(match(s, 'train')) for s in held),
                       train_or_menu_overlap=sum(bool(match(s, 'menu')) for s in held))
    lexical = {c: lexical_audit(select('flan', c), match) for c in CONDITIONS[1:]}
    controls = {f: {c: follow(select(f, c), match) for c in CONDITIONS[1:]} for f in FAMILIES}
    blind = {f: blind_audit(select(f, 'blind'), report['families'][f]['blind']['trained'])
             for f in FAMILIES}
    prev = 0
    for j, f in enumerate(sorted(FAMILIES, key=lambda f: blind[f]['p'])):
        prev = min(1., max(prev, (2-j)*blind[f]['p']))
        check(isclose(prev, report['families'][f]['blind']['trained']['p_holm']), 'Holm adjustment')
    success = [{r['code'] for r in select(f, 'blind') if r['trained'] == r['target']} for f in FAMILIES]
    d = len(success[0] ^ success[1])
    mcnemar = min(1., 2*upper(d, max(len(s) for s in success)-len(set.intersection(*success)), .5))
    check(isclose(mcnemar, report['paired']['p']), 'Paired test')
    threshold = next(i for i in range(201) if upper(200, i, .2) <= .025)
    return dict(training=train_stats, blind=blind, paired_p=mcnemar, cue_following=controls,
                lexical=lexical, first_holm_gate=dict(hits=threshold, power_at_25=upper(200, threshold, .25),
                                                      power_at_30=upper(200, threshold, .30)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--models', type=Path, default=Path(__file__).resolve().parents[1]/'models')
    args = parser.parse_args()
    print(json.dumps(audit(args.models), indent=2))
