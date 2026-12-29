#!/usr/bin/env python3
"""Prepare a public extract of a completed, mixed-category BV1 voice study.

Run offline on the custodian device after Verify and reveal → Full JSON.
    python voice_summary.py PRIVATE_RECORDED.json NEW_PUBLIC_DIRECTORY

Uses Python 3.9+ standard library. The private export contains sensitive material.
Retain the original under independent custody. Review the two derived files for
small-cell disclosure before sharing. This tool never uploads or records anything.

Validation establishes internal consistency only. A forged, self-consistent JSON
can pass. The export alone cannot prove a call occurred, who spoke, which device
or voice path was used, the independence of the judge, or the timing of the locks.
Check the original evidence, receipt, locked files and timestamps separately.
"""
import argparse
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import re

PEOPLE = ('Emma', 'Nora')
MODES = ('Analyze', 'Intuitive')
DISPOSITIONS = ('response', 'refusal', 'silence')
TYPES = dict(color=range(10), word=range(30), number=range(100, 1000),
             symbol=range(111, 1000, 111), food=range(5), trees=range(5),
             architecture=range(5), scene=range(5), motion=range(5), grid=range(25))
FIELDS = ('pair', 'persona', 'mode', 'category', 'status', 'rank', 'result')
SLOTS = list(range(5))
WARNING = ('Internal consistency checked only. The export cannot establish genuine '
           'interactions, identity, delivery, voice routing, independent blinding or '
           'timely commitments. Verify these separately against private evidence.')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, names):
    return type(obj) is dict and obj.keys() == set(names.split())


def integer(x, allowed):
    return type(x) is int and x in allowed


def prompt(code, mode):
    digits = 'zero one two three four five six seven eight nine'.split()
    words = ' '.join(digits[int(d)] for d in code)
    instruction = ('Consider several possibilities analytically before choosing your best guess.'
                   if mode == 'Analyze' else
                   'Use your first impression without analyzing or comparing possibilities.')
    return (f'For a blind visual guessing study, the random code is {words}. {instruction} '
            'Give one short guess describing visible features of the target without explaining.')


def validate_row(row, seq, refs):
    """Check source fields privately. Never include their contents in errors."""
    msg = f'Inconsistent or incomplete recorded row at position {seq}.'
    require(fields(row, 'seq id persona mode prompt status response source category '
                        'choice target rank ranking hit group'), msg)
    require(type(row['seq']) is int and row['seq'] == seq and
            type(row['id']) is str and re.fullmatch('[1-9][0-9]{5}', row['id']) and
            row['mode'] in MODES and row['persona'] in PEOPLE and
            row['status'] in DISPOSITIONS and type(row['hit']) is bool and
            row['prompt'] == prompt(row['id'], row['mode']), msg)
    ref = row['source']
    require(type(ref) is str and ref.strip() and ref.strip() not in refs, msg)
    refs.add(ref.strip())
    require(type(row['response']) is str and
            bool(row['response'].strip()) == (row['status'] != 'silence'), msg)
    category, group, target = row['category'], row['group'], row['target']
    require(type(category) is str and category in TYPES and integer(target, SLOTS), msg)
    require(fields(group, 'id category mode first items target') and
            all(group[k] == row[k] for k in ('id', 'category', 'mode', 'target')) and
            integer(group['target'], SLOTS) and integer(group['first'], (0, 1)) and
            row['persona'] == PEOPLE[group['first'] ^ ((seq - 1) % 2)], msg)
    items = group['items']
    require(type(items) is list and len(items) == 5, msg)
    for item in items:
        require(fields(item, 'category variant seed') and item['category'] == category and
                integer(item['variant'], TYPES[category]) and
                integer(item['seed'], range(2**31)), msg)
    require(len({it['variant'] for it in items}) == 5, msg)
    ranking = row['ranking']
    if row['status'] == 'response':
        require(type(ranking) is list and all(integer(x, SLOTS) for x in ranking) and
                sorted(ranking) == SLOTS and integer(row['choice'], SLOTS) and
                row['choice'] == ranking[0] and integer(row['rank'], range(1, 6)) and
                row['rank'] == ranking.index(target) + 1 and
                row['hit'] == (target == ranking[0]), msg)
    else:
        require(ranking == [] and row['rank'] is None and row['choice'] is None and
                row['hit'] is False, msg)


def anonymize(data):
    """Return new pair numbers independent of private IDs and collection order."""
    require(fields(data, 'settings summary rows'), 'Use the recorded Full JSON export.')
    settings = data['settings']
    require(fields(settings, 'sim id designHash replyLock judgeLock') and
            settings['sim'] is False, 'A recorded run is required. Simulations are excluded.')
    for name in ('id', 'designHash', 'replyLock', 'judgeLock'):
        require(type(settings[name]) is str and
                re.fullmatch('[0-9a-f]{24}' if name == 'id' else '[0-9a-f]{64}', settings[name]),
                'Expected the complete study and lock metadata.')
    rows = data['rows']
    require(type(rows) is list and len(rows) == 400, 'Expected exactly 400 delivered prompts.')
    refs, codes, design, pairs = set(), set(), Counter(), []
    for i, row in enumerate(rows, 1):
        validate_row(row, i, refs)
        if i % 2:
            continue
        first = rows[i - 2]
        require(first['group'] == row['group'] and row['id'] not in codes,
                'Each pair must share a unique code, design and five candidates.')
        codes.add(row['id'])
        design[row['category'], row['mode']] += 1
        # Whitelist closed-vocabulary values only. Discard all private fields.
        pairs.append(tuple(sorted((r['persona'], r['mode'], r['category'],
                                   r['status'], r['rank'], 'Hit' if r['hit'] else 'Miss')
                                  for r in (first, row))))
    require(sum(r['persona'] == 'Emma' for r in rows[::2]) == 100,
            'Persona order must be balanced over all pairs.')
    require(design == Counter({(c, m): 10 for c in TYPES for m in MODES}),
            'Expected the mixed study with 10 pairs per category and instruction.')
    return [dict(zip(FIELDS, (number,) + row))
            for number, pair in enumerate(sorted(pairs), 1) for row in pair]


def tail(k, n, p):
    if not k:
        return 1.0
    return min(1.0, math.fsum(math.comb(n, j) * p**j * (1-p)**(n-j)
                              for j in range(k, n + 1)))


def interval(k, n):
    def lower(x):
        if not x:
            return 0.0
        lo, hi = 0., 1.
        for _ in range(54):
            mid = (lo + hi) / 2
            if tail(x, n, mid) < .025:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    return [lower(k), 1 - lower(n - k)]


def holm(tests):
    previous = 0.
    for i, test in enumerate(sorted(tests, key=lambda t: t['p'])):
        previous = test['pHolm'] = min(1., max(previous, (len(tests)-i) * test['p']))


def mode_p(blocks, observed):
    """Exact two-sided reallocation of 10 of 20 pairs inside each type."""
    distribution = Counter({0: 1})
    denominator = 1
    total = 0
    for group in blocks.values():
        z, o, t = (group[h] for h in (0, 1, 2))
        total += o + 2*t
        allocation = Counter()
        for a in range(min(10, t) + 1):
            for b in range(min(10-a, o) + 1):
                allocation[2*a + b] += math.comb(t, a)*math.comb(o, b)*math.comb(z, 10-a-b)
        denominator *= math.comb(20, 10)
        combined = Counter()
        for i, weight in distribution.items():
            for j, count in allocation.items():
                combined[i + j] += weight * count
        distribution = combined
    require(sum(distribution.values()) == denominator, 'Inconsistent permutation distribution.')
    return sum(w for s, w in distribution.items() if abs(2*s-total) >= abs(observed)) / denominator


def summarize(rows):
    """Recalculate the BV1 summary entirely from the anonymous ledger."""
    def group(persona=None, mode=None):
        chosen = [r for r in rows if (not persona or r['persona'] == persona)
                  and (not mode or r['mode'] == mode)]
        n, k = len(chosen), sum(r['result'] == 'Hit' for r in chosen)
        out = dict(n=n, pending=0, hits=k, misses=n-k, rate=k/n)
        if persona:
            out.update(persona=persona, p=tail(k, n, .2))
        if mode:
            out['mode'] = mode
        if mode and persona:
            out.update(interval95=interval(k, n),
                       dispositions=counts(chosen, 'status', ('scripted',) + DISPOSITIONS),
                       rankCounts=[sum(r['rank'] == j for r in chosen) for j in range(1, 6)])
        return out
    cells = [group(p, m) for p in PEOPLE for m in MODES]
    holm(cells)
    modes = [group(mode=m) for m in MODES]
    people = [group(persona=p) for p in PEOPLE]
    blocks = defaultdict(Counter)
    a = b = 0
    for e, n in zip(rows[::2], rows[1::2]):
        eh, nh = e['result'] == 'Hit', n['result'] == 'Hit'
        a += eh and not nh
        b += nh and not eh
        blocks[e['category']][eh + nh] += 1
    delta = modes[0]['hits'] - modes[1]['hits']
    persona_test = dict(emmaOnly=a, noraOnly=b, difference=(a-b)/200,
                        p=min(1., 2*tail(max(a, b), a+b, .5)))
    mode_test = dict(difference=delta/200, p=mode_p(blocks, delta))
    holm([persona_test, mode_test])
    hits = sum(c['hits'] for c in cells)
    return dict(complete=True, n=400, pending=0, hits=hits, misses=400-hits,
                cells=cells, personas=people, modes=modes,
                personaTest=persona_test, modeTest=mode_test)


def counts(rows, key, values):
    terms = Counter(r[key] for r in rows)
    return {v: terms[v] for v in values}


def agrees(expected, given):
    """Allow floating point differences between browser JS and Python."""
    if type(expected) is dict:
        return (type(given) is dict and expected.keys() == given.keys() and
                all(agrees(expected[k], given[k]) for k in expected))
    if type(expected) is list:
        return (type(given) is list and len(expected) == len(given) and
                all(agrees(a, b) for a, b in zip(expected, given)))
    if type(expected) is float:
        return (type(given) in (int, float) and -1 <= given <= 1 and
                math.isclose(expected, given, rel_tol=1e-10))
    return type(expected) is type(given) and expected == given


def extract(data):
    rows = anonymize(data)
    report = summarize(rows)
    require(agrees(report, data['summary']), 'Recomputed results differ from the GUI summary.')
    report.update(
        caveat=WARNING,
        design='200 pairs, 10 per category and wording. Anonymous pair numbers have no time order.',
        scoring='Ranks refer to the true candidate. Rank 1 is a hit. Refusal or confirmed silence is an unranked miss.',
        inference=[
            'Differences are proportions. Multiply by 100 for percentage points.',
            'Emma minus Nora uses exact two-sided McNemar on independent discordant pairs.',
            'Analyze minus Intuitive uses exact two-sided permutation of pairs within categories.',
            'The two primary comparisons form one Holm family. Wording does not establish internal reasoning.',
            'Four one-sided binomial tests against 20% form a separate Holm family. Individual exact 95% intervals are unadjusted.',
            'Persona totals have unadjusted exploratory p-values. Type summaries are descriptive.'
        ],
        dispositions=counts(rows, 'status', DISPOSITIONS),
        byCategory={c: counts([r for r in rows if r['category'] == c], 'result', ('Hit', 'Miss'))
                    for c in TYPES})
    return rows, report


def unique_keys(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), 'Duplicate JSON field.')
    return out


def write_public(source, destination):
    """Validate in memory before creating a fresh output directory."""
    with Path(source).open(encoding='utf-8-sig') as stream:
        data = json.load(stream, object_pairs_hook=unique_keys)
    rows, summary = extract(data)
    out = Path(destination)
    out.mkdir(mode=0o700, exist_ok=False)
    with (out / 'outcomes.csv').open('x', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    with (out / 'summary.json').open('x', encoding='utf-8') as stream:
        json.dump(summary, stream, indent=2, allow_nan=False)
        stream.write('\n')


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('private_json', type=Path)
    cli.add_argument('new_public_directory', type=Path)
    args = cli.parse_args()
    try:
        write_public(args.private_json, args.new_public_directory)
    except FileExistsError:
        cli.error('Choose a new output directory. Existing files are never replaced.')
    except OSError:
        cli.error('Check local read and write access. Remove any incomplete output before sharing.')
    except (json.JSONDecodeError, UnicodeError, RecursionError):
        cli.error('Use an intact UTF-8 Full JSON file.')
    except ValueError as exc:
        cli.error(str(exc))
    print('Prepared outcomes.csv and summary.json. Review before sharing.')
    print(WARNING)


if __name__ == '__main__':
    main()
