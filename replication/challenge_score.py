"""Offline check of menu rotation sensitivity. Usage: python challenge_score.py DIRECTORY.

The 40 descriptions each have two views. The eight neutral descriptions each
have five views and no correct label. No significance tests or pooled accuracy.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re
from statistics import median

SCENES = ('desert dunes', 'glacier valley', 'erupting volcano', 'city at night', 'forest waterfall')
LETTERS = 'ABCDE'
PAIRED = ('original', 'rotated')
NEUTRAL = tuple(f'neutral{i}' for i in range(5))
FIELDS = ('code', 'view', 'cue', 'order', 'letter', 'chosen', 'target', 'target_letter',
          'result', 'greedy', 'greedy_letter', 'agreement', 'p_A', 'p_B', 'p_C',
          'p_D', 'p_E', 'max_prob', 'brier', 'log_loss')
RECEIPTS = {'commitment.json': {'challenge.json', 'challenge-labels.json', 'clues.json', 'protocol.md'},
            'challenge-lock.json': {'challenge.jsonl'}}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unique(items):
    result = dict(items)
    check(len(result) == len(items), 'Duplicate JSON key')
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def verified(folder):
    manifests = {name: (folder/name).read_bytes() for name in RECEIPTS}
    cache = {}
    for name, required in RECEIPTS.items():
        manifest = parse(manifests[name])
        check(type(manifest) is dict and required <= set(manifest), 'Incomplete '+name)
        for filename, digest in manifest.items():
            path = folder/filename
            check(filename and not Path(filename).is_absolute() and
                  '..' not in Path(filename).parts and folder in path.resolve().parents,
                  'Unsafe manifest path')
            check(type(digest) is str and re.fullmatch('[a-fA-F0-9]{64}', digest),
                  'Invalid SHA-256 digest in '+name)
            raw = path.read_bytes()
            check(sha256(raw).hexdigest() == digest.lower(), 'Changed input: '+filename)
            if filename in required:
                cache[filename] = raw
    check(cache['protocol.md'].strip(), 'Empty protocol')
    return (parse(cache['challenge.json']), parse(cache['challenge-labels.json']),
            parse(cache['clues.json']), [parse(line) for line in cache['challenge.jsonl'].splitlines()],
            {name: sha256(raw).hexdigest() for name, raw in manifests.items()})


def prompt_hash(row):
    """Rebuild the exact challenge string from qwen.mjs, which omits the tracking code."""
    menu = '\n'.join(f'{letter}. {SCENES[idx]}' for letter, idx in zip(LETTERS, row['order']))
    text = ('<|im_start|>user\nScene: ' + row['cue'] + ' One letter only.\n' + menu +
            '<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
    return sha256(text.encode('utf8')).hexdigest()


def rotate(order, k):
    return order[k:] + order[:k]


def code_ok(r):
    return (type(r) is dict and type(r.get('code')) is str and
            re.fullmatch('[0-9]{6}', r['code']))


def validate(inputs, labels, clues, preds):
    check(type(inputs) is list and len(inputs) == 120 and len(preds) == 120 and
          type(labels) is list and len(labels) == 40, 'Expected 120 prompts and 40 targets')
    check(type(clues) is dict and type(clues.get('test')) is list and len(clues['test']) == 5
          and all(type(g) is list and len(g) == 8 for g in clues['test'])
          and type(clues.get('neutral')) is list and len(clues['neutral']) == 8,
          'Wrong test or neutral set size')
    source = [(s, j) for j, group in enumerate(clues['test']) for s in group]
    source.extend((s, None) for s in clues['neutral'])
    check(all(type(s) is str and s.strip() and '<' not in s and
              len(s.encode('utf-16-le')) <= 360 for s, _ in source) and len(dict(source)) == 48,
          'Need 48 distinct valid descriptions')
    expected = dict(source)
    targets = {}
    for r in labels:
        check(code_ok(r) and set(r) == {'code', 'target'} and r['code'] not in targets
              and type(r['target']) is int and r['target'] in range(5), 'Invalid target record')
        targets[r['code']] = r['target']
    groups = defaultdict(dict)
    for i, (r, pred) in enumerate(zip(inputs, preds), 1):
        check(code_ok(r) and set(r) == {'code', 'view', 'cue', 'order'} and
              type(r['cue']) is str and r['cue'] in expected and r['view'] in PAIRED + NEUTRAL
              and r['view'] not in groups[r['code']], f'Invalid or duplicate prompt {i}')
        order = r['order']
        check(type(order) is list and all(type(v) is int for v in order)
              and sorted(order) == list(range(5)), f'Invalid menu at row {i}')
        check(code_ok(pred) and pred['code'] == r['code'] and pred.get('view') == r['view']
              and pred.get('promptHash') == prompt_hash(r) and type(pred.get('greedy')) is str
              and type(pred.get('tokens')) is int and 0 < pred['tokens'] < 240,
              f'Wrong prompt, order or token metadata at row {i}')
        z = pred.get('logits')
        check(type(z) is list and len(z) == 5 and
              all(type(v) in (float, int) and math.isfinite(v) for v in z),
              f'Invalid letter scores at row {i}')
        groups[r['code']][r['view']] = r
    check(len(groups) == 48 and set(targets) <= set(groups), 'Wrong code inventory')
    seen, initial = set(), Counter()
    for code, group in groups.items():
        cue = next(iter(group.values()))['cue']
        check(cue not in seen and all(r['cue'] == cue for r in group.values())
              and expected[cue] == targets.get(code), 'Cue or target differs within or across groups')
        seen.add(cue)
        if code in targets:
            check(set(group) == set(PAIRED), 'Incomplete scored pair')
            order = group['original']['order']
            check(any(rotate(order, k) == group['rotated']['order'] for k in range(1, 5)),
                  'Expected nonzero cyclic shift')
            initial[tuple(order)] += 1
        else:
            check(set(group) == set(NEUTRAL) and
                  all(rotate(group['neutral0']['order'], j) == group[view]['order']
                      for j, view in enumerate(NEUTRAL)), 'Invalid neutral rotations')
    check(all(initial[rotate(o, k)] == n for o, n in initial.items() for k in range(5)),
          'Initial menus must form complete cyclic blocks')
    check(all(sum(n for o, n in initial.items() if o[j] == scene) == 8
              for j in range(5) for scene in range(5)), 'Unbalanced initial positions')
    return targets


def trial(r, pred, target):
    z, order = pred['logits'], r['order']
    best = max(range(5), key=z.__getitem__)
    weights = [math.exp(x - z[best]) for x in z]
    norm = math.fsum(weights)
    p = [w/norm for w in weights]
    token = pred['greedy'].strip()
    valid = token if re.fullmatch('[A-E]', token) else ''
    row = dict(code=r['code'], view=r['view'], cue=r['cue'], order=''.join(map(str, order)),
               letter=LETTERS[best], chosen=SCENES[order[best]], target='', target_letter='',
               result='', greedy=pred['greedy'], greedy_letter=valid, brier='', log_loss='',
               agreement=('Yes' if valid == LETTERS[best] else 'No') if valid else '',
               max_prob=p[best], **{'p_'+letter: p[i] for i, letter in enumerate(LETTERS)})
    if target is not None:
        j = order.index(target)
        loss = (z[best] - z[j]) + math.log(norm)
        check(math.isfinite(loss), 'Logit range exceeds machine precision')
        row.update(target=SCENES[target], target_letter=LETTERS[j],
                   result='Hit' if j == best else 'Miss', log_loss=loss,
                   brier=math.fsum((x-int(k == j))**2 for k, x in enumerate(p)))
    return row


def describe(rows, scored):
    n = len(rows)
    def avg(key):
        return math.fsum(r[key]/n for r in rows)
    def counts(key, space):
        frequencies = Counter(r[key] for r in rows)
        return {v: frequencies[v] for v in space}
    def entropy(dist):
        return -math.fsum((x/n)*math.log2(x/n) for x in dist.values() if x)
    letters, choices = counts('letter', LETTERS), counts('chosen', SCENES)
    valid = [r for r in rows if r['greedy_letter']]
    m = len(valid)
    agreed = sum(r['agreement'] == 'Yes' for r in valid)
    greedy = dict(valid=m, coverage=m/n, agreed=agreed, agreement=agreed/m if m else None)
    result = dict(n=n, mean_max_prob=avg('max_prob'), letters=letters, choices=choices,
                  distinct_letters=sum(bool(x) for x in letters.values()),
                  distinct_scenes=sum(bool(x) for x in choices.values()),
                  letter_entropy_bits=entropy(letters), scene_entropy_bits=entropy(choices),
                  greedy=greedy)
    if scored:
        k = sum(r['result'] == 'Hit' for r in rows)
        correct = sum(r['greedy_letter'] == r['target_letter'] for r in valid)
        greedy.update(hits=correct, rate=correct/m if m else None)
        result.update(hits=k, misses=n-k, rate=k/n, brier=avg('brier'), log_loss=avg('log_loss'))
    else:
        values = [r['max_prob'] for r in rows]
        result.update(min_max_prob=min(values), median_max_prob=median(values),
                      max_max_prob=max(values), at_least_80=sum(x >= .8 for x in values),
                      at_least_90=sum(x >= .9 for x in values))
    return result


def summarize(rows, receipts):
    groups = defaultdict(dict)
    for r in rows:
        groups[r['code']][r['view']] = r
    pairs = [(v['original'], v['rotated']) for v in groups.values() if 'original' in v]
    scores = Counter((a['result'] == 'Hit', b['result'] == 'Hit') for a, b in pairs)
    a_only, b_only = scores[True, False], scores[False, True]
    letter = sum(a['letter'] == b['letter'] for a, b in pairs)
    scene = sum(a['chosen'] == b['chosen'] for a, b in pairs)
    n = len(pairs)
    paired = dict(n=n, both=scores[True, True], original_only=a_only, rotated_only=b_only,
                  neither=scores[False, False], difference=(b_only-a_only)/n,
                  same_letter=letter, same_scene=scene, same_letter_rate=letter/n, same_scene_rate=scene/n)
    neutral = describe([r for r in rows if r['view'] in NEUTRAL], False)
    neutral['groups'] = {code: describe(list(v.values()), False) for code, v in groups.items()
                         if 'neutral0' in v}
    neutral['constant_scene_groups'] = sum(g['distinct_scenes'] == 1 for g in neutral['groups'].values())
    neutral['constant_letter_groups'] = sum(g['distinct_letters'] == 1 for g in neutral['groups'].values())
    return dict(original=describe([a for a, _ in pairs], True),
                rotated=describe([b for _, b in pairs], True), paired=paired, neutral=neutral,
                uniform_brier=.8, uniform_log_loss=math.log(5), uniform_max_prob=.2,
                scenes=SCENES, receipt_sha256=receipts, notes=[
                    'Descriptive only. The same 40 descriptions are used twice. Difference is rotated '
                    'minus original as a proportion. The both field counts descriptions correct in both views.',
                    'Order contains zero-based scene indices at A through E. Read the field as text. '
                    'Ties resolve to the earliest maximum.',
                    'Probabilities are conditional on the five letter logits. Brier sums five squared '
                    'errors per item. Log loss uses natural logs.',
                    'Greedy coverage counts first tokens that become one uppercase A–E after whitespace '
                    'trimming. Accuracy and agreement use valid tokens only and are null without any.',
                    'Neutral prompts have no target. The maximum probabilities and descriptive counts '
                    'at 80% and 90% measure probability concentration. Entropy uses observed choice '
                    'frequencies. Eight distinct neutral prompts each have five cyclic views.',
                    'In CSV, remove one leading apostrophe from cue or greedy if present. It guards '
                    'against active spreadsheet values and preserves literal leading apostrophes.',
                    'Digest agreement alone cannot prove custody, provenance or lock timing.'
                ])


def csv_safe(text):
    if text.startswith(("'", '\t', '\r', '\n')) or text.lstrip().startswith(('=', '+', '-', '@')):
        return "'"+text
    return text


def score(folder):
    folder = Path(folder).resolve()
    paths = (folder/'challenge-results.csv', folder/'challenge-summary.json')
    check(not any(p.exists() for p in paths), 'Refusing to replace existing scores')
    inputs, labels, clues, preds, receipts = verified(folder)
    targets = validate(inputs, labels, clues, preds)
    rows = [trial(r, p, targets.get(r['code'])) for r, p in zip(inputs, preds)]
    report = summarize(rows, receipts)
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, FIELDS)
    writer.writeheader()
    writer.writerows(dict(r, cue=csv_safe(r['cue']), greedy=csv_safe(r['greedy'])) for r in rows)
    payloads = (buf.getvalue(), json.dumps(report, indent=2, allow_nan=False)+'\n')
    created = []
    try:
        for path, text in zip(paths, payloads):
            with path.open('x', encoding='utf8', newline='') as stream:
                created.append(path)
                stream.write(text)
    except (OSError, UnicodeError):
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    try:
        score(args.directory)
    except (OSError, OverflowError, ValueError) as error:
        parser.error(str(error))
    print('Verified both manifests and all prompt hashes. Wrote challenge-results.csv and challenge-summary.json.')
