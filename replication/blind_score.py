"""Score a locked Qwen run offline with the Python standard library.

Run python blind_score.py DIRECTORY. The directory must contain the original
commitment.json and blind-lock.json receipts. Check their provenance separately.
Local digests cannot prove chronology, custody or that the model was blinded.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re

SCENES = ('desert dunes', 'glacier valley', 'erupting volcano', 'city at night', 'forest waterfall')
MODES = ('Analytical', 'Intuitive')
LETTERS = 'ABCDE'
FIELDS = ('code', 'mode', 'order', 'letter', 'chosen', 'target', 'target_letter',
          'result', 'greedy', 'greedy_letter', 'agreement', 'p_A', 'p_B', 'p_C',
          'p_D', 'p_E', 'max_prob', 'brier', 'log_loss')
RECEIPTS = {'commitment.json': {'blind.json', 'labels.json', 'protocol.md'},
            'blind-lock.json': {'qwen.jsonl'}}


def check(predicate, explanation):
    if not predicate:
        raise ValueError(explanation)


def unique(items):
    result = dict(items)
    check(len(result) == len(items), 'Duplicate JSON key')
    return result


def parse(text):
    return json.loads(text, object_pairs_hook=unique)


def verified(folder):
    """Check both receipts and hash all entries before interpreting any labels."""
    raw = {name: (folder/name).read_bytes() for name in RECEIPTS}
    cache = {}
    for name, required in RECEIPTS.items():
        manifest = parse(raw[name])
        check(type(manifest) is dict and required <= set(manifest), 'Incomplete '+name)
        for filename, digest in manifest.items():
            path = folder / filename
            check(filename and not Path(filename).is_absolute() and
                  '..' not in Path(filename).parts and folder in path.resolve().parents,
                  'Unsafe manifest path')
            check(type(digest) is str and re.fullmatch('[a-fA-F0-9]{64}', digest),
                  'Invalid SHA-256 digest in '+name)
            contents = path.read_bytes()
            check(sha256(contents).hexdigest() == digest.lower(), 'Changed input: '+filename)
            if filename in required:
                cache[filename] = contents
    check(cache['protocol.md'].strip(), 'Empty protocol')
    schedule = parse(cache['blind.json'])
    labels = parse(cache['labels.json'])
    decisions = [parse(line) for line in cache['qwen.jsonl'].splitlines()]
    return schedule, labels, decisions, {n: sha256(v).hexdigest() for n, v in raw.items()}


def code_ok(row):
    return (type(row) is dict and type(row.get('code')) is str and
            re.fullmatch(r'[0-9]{6}', row['code']))


def validate(schedule, labels, decisions):
    check(all(type(x) is list and len(x) == 200 for x in (schedule, labels, decisions)),
          'Expected 200 prompts, 200 labels and 200 prediction lines')
    targets = {}
    for r in labels:
        check(code_ok(r) and set(r) == {'code', 'target'} and r['code'] not in targets
              and type(r['target']) is int and r['target'] in range(5), 'Invalid label or duplicate code')
        targets[r['code']] = r['target']
    used, placements = set(), Counter()
    for i, (row, pred) in enumerate(zip(schedule, decisions), 1):
        check(code_ok(row) and set(row) == {'code', 'mode', 'order'} and
              row['code'] in targets and row['code'] not in used and row['mode'] in MODES,
              f'Invalid prompt at row {i}')
        used.add(row['code'])
        order = row['order']
        check(type(order) is list and all(type(v) is int for v in order)
              and sorted(order) == list(range(5)), f'Invalid order at row {i}')
        placements.update((row['mode'], j, s) for j, s in enumerate(order))
        check(code_ok(pred) and pred['code'] == row['code'] and type(pred.get('greedy')) is str,
              f'Prediction code, order or greedy token invalid at row {i}')
        menu = '\n'.join(f'{letter}. {SCENES[idx]}' for letter, idx in zip(LETTERS, order))
        mode = ('Compare alternatives analytically.' if row['mode'] == 'Analytical'
                else 'Use first impressions without analysis.')
        text = ('<|im_start|>user\nHidden scene ' + row['code'] + '. ' + mode +
                ' One letter only.\n' + menu + '<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
        check(pred.get('promptHash') == sha256(text.encode('utf8')).hexdigest(),
              f'Prompt hash mismatch at row {i}')
        z = pred.get('logits')
        check(type(z) is list and len(z) == 5 and
              all(type(v) in (float, int) and math.isfinite(v) for v in z),
              f'Need five finite letter logits at row {i}')
    check(all(placements[m, j, s] == 20 for m in MODES for j in range(5) for s in range(5)),
          'Expected 20 placements of every scene at each position per mode')
    return targets


def trial(row, pred, target):
    order, z = row['order'], pred['logits']
    chosen = max(range(5), key=z.__getitem__)  # first index wins ties
    answer = order.index(target)
    weights = [math.exp(v - z[chosen]) for v in z]
    norm = math.fsum(weights)
    prob = [v/norm for v in weights]
    # Compute loss in log space even if the correct probability rounded to zero.
    loss = (z[chosen] - z[answer]) + math.log(norm)
    check(math.isfinite(loss), 'Logit range exceeds machine precision')
    brier = math.fsum((v - int(j == answer))**2 for j, v in enumerate(prob))
    raw = pred['greedy']
    token = raw.strip() if re.fullmatch('[A-E]', raw.strip()) else ''
    return dict(code=row['code'], mode=row['mode'], order=''.join(map(str, order)),
                letter=LETTERS[chosen], chosen=SCENES[order[chosen]], target=SCENES[target],
                target_letter=LETTERS[answer], result='Hit' if chosen == answer else 'Miss',
                greedy=raw, greedy_letter=token,
                agreement=('Yes' if token == LETTERS[chosen] else 'No') if token else '',
                **{'p_'+letter: p for letter, p in zip(LETTERS, prob)},
                max_prob=prob[chosen], brier=brier, log_loss=loss)


def interval95(hits, n):
    """Exact equal-tailed Clopper-Pearson interval."""
    def lower(k):
        if k == 0:
            return 0.
        lo, hi = 0., 1.
        terms = [(j, math.comb(n, j)) for j in range(k, n+1)]
        for _ in range(55):
            x = (lo+hi)/2
            tail = math.fsum(c * x**j * (1-x)**(n-j) for j, c in terms)
            if tail < .025:
                lo = x
            else:
                hi = x
        return (lo+hi)/2
    return [lower(hits), 1-lower(n-hits)]


def summary(rows, receipts):
    def count(records):
        n = len(records)
        k = sum(r['result'] == 'Hit' for r in records)
        return dict(n=n, hits=k, misses=n-k, rate=k/n)

    def freq(field, values):
        c = Counter(r[field] for r in rows)
        return {v: c[v] for v in values}

    def avg(field):
        return math.fsum(r[field]/len(rows) for r in rows)

    result = count(rows)
    k, n = result['hits'], result['n']
    modes = {m: count([r for r in rows if r['mode'] == m]) for m in MODES}
    valid = [r for r in rows if r['greedy_letter']]
    m = len(valid)
    matched = sum(r['agreement'] == 'Yes' for r in valid)
    correct = sum(r['greedy_letter'] == r['target_letter'] for r in valid)
    letters, choices = freq('letter', LETTERS), freq('chosen', SCENES)
    loss, uniform = avg('log_loss'), math.log(5)
    result.update(
        p=sum(math.comb(n, j)*4**(n-j) for j in range(k, n+1))/5**n,
        interval95=interval95(k, n), modes=modes,
        difference=(modes[MODES[0]]['hits'] - modes[MODES[1]]['hits'])/100,
        letters=letters, choices=choices, targets=freq('target', SCENES),
        top_letters=[v for v in letters if letters[v] == max(letters.values())],
        top_scenes=[v for v in choices if choices[v] == max(choices.values())],
        greedy=dict(valid=m, coverage=m/n, agreed=matched, agreement=matched/m if m else None,
                    hits=correct, rate=correct/m if m else None),
        brier=avg('brier'), uniform_brier=.8, mean_max_prob=avg('max_prob'),
        log_loss=loss, uniform_log_loss=uniform, log_loss_minus_uniform=loss-uniform,
        scenes=SCENES, receipt_sha256=receipts,
        notes=[
            'Primary endpoint is the constrained A–E decision, first position on ties. '
            'The pooled p-value is an exact upper binomial tail against 20% under independent '
            'uniform target draws. The individual 95% interval is exact and two-sided.',
            'Difference is Analytical minus Intuitive as a proportion. Mode results are descriptive.',
            'Order lists zero-based scene indices at A through E. CSV readers should keep order '
            'and code as text to preserve leading zeros.',
            'The unrestricted first token is eligible only when stripping whitespace leaves '
            'one uppercase letter A–E. Greedy agreement and accuracy use valid tokens as denominator. '
            'A null rate indicates no valid tokens.',
            'Probabilities condition on the five letter logits only. Brier sums five squared errors '
            'per trial. Log loss uses natural logs. Lower loss is better.',
            'CSV prefixes a single apostrophe to potentially active spreadsheet tokens and '
            'tokens already starting with an apostrophe. Remove one leading apostrophe to recover them.',
            'Local receipts alone cannot establish independent custody or prove blinding.'
        ])
    return result


def csv_safe(row):
    text = row['greedy']
    if text.startswith(("'", '\t', '\r', '\n')) or text.lstrip().startswith(('=', '+', '-', '@')):
        return dict(row, greedy="'"+text)
    return row


def score(folder):
    folder = Path(folder).resolve()
    outputs = (folder/'blind-results.csv', folder/'blind-summary.json')
    check(not any(p.exists() for p in outputs), 'Refusing to overwrite prior scores')
    schedule, labels, decisions, receipts = verified(folder)
    targets = validate(schedule, labels, decisions)
    rows = [trial(r, p, targets[r['code']]) for r, p in zip(schedule, decisions)]
    report = summary(rows, receipts)
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, FIELDS)
    writer.writeheader()
    writer.writerows(csv_safe(r) for r in rows)
    payloads = (buffer.getvalue(), json.dumps(report, indent=2, allow_nan=False)+'\n')
    created = []
    try:
        for path, text in zip(outputs, payloads):
            with path.open('x', encoding='utf8', newline='') as stream:
                created.append(path)
                stream.write(text)
    except (OSError, UnicodeError):
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return report


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    args = cli.parse_args()
    try:
        score(args.directory)
    except (OSError, OverflowError, ValueError) as exc:
        cli.error(str(exc))
    print('Verified both manifests. Wrote blind-results.csv and blind-summary.json.')
