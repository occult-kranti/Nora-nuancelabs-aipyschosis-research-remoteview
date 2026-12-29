"""Compare a supplied report with five supplied candidates using local checkpoints."""
import argparse
import contextlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path
from train import np, unit
from extract import HERE, words, clean
from embed import encode
from sources import digest


def rank(samples, weights, models):
    if not isinstance(samples, list) or len(samples) != 6 or any(
            not isinstance(s, str) or len(s) > 10000 for s in samples):
        raise ValueError("Expected a JSON list of six short strings, query first")
    texts = [clean(words(t)) for t in samples]
    if min(len(t.split()) for t in texts) < 2:
        raise ValueError("Each input requires at least two words in sensory.txt")
    def read(name):
        return json.loads((models/name).read_text(encoding='utf-8'))
    for file, expected in read('training.json')['checkpoint_hashes'].items():
        if Path(file).name != file or digest((models/file).read_bytes()) != expected:
            raise ValueError('Local training artifacts failed validation')
    vocab = read('tfidf.json')
    counts = [Counter(t.split()) for t in texts]
    tf = np.array([[c[w] for w in vocab['terms']] for c in counts], float)
    if not tf.any(axis=1).all():
        raise ValueError('An input has no overlap with the training vocabulary')
    tf[tf > 0] = 1 + np.log(tf[tf > 0])
    reps = {'TFIDF': unit(tf * np.array(vocab['idf']))}
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(sys.stderr):
        for name in ['BGE', 'Smol']:
            encode(name, None, weights, Path(d), extractor=lambda _: (texts, {'count': 6}))
            x = np.load(Path(d)/(name+'.npy'), allow_pickle=False).astype(float)
            with np.load(models/(name+'-fit.npz'), allow_pickle=False) as h:
                base = unit(unit(x) - h['mean'])
                reps[name] = base
                reps[name+'-fit'] = np.hstack([base, unit(base@h['projection'])])/np.sqrt(2)
    scores = {name: x[1:] @ x[0] for name, x in reps.items()}
    cfg = read('fusion.json')
    for k in ['plain', 'augmented', 'uniform']:
        scores[k] = sum(w * scores[n] for n, w in cfg[k].items())
    def record(s):
        top = np.flatnonzero(s == s.max()) + 1
        return {'top_candidates': top.tolist(), 'scores': s.round(10).tolist()}
    return {'task': 'Provided text similarity only. Scores are not probabilities.',
            'retained_words': [len(t.split()) for t in texts],
            'results': {k: record(s) for k, s in scores.items()}}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('samples', type=Path)
    cli.add_argument('weights', type=Path)
    cli.add_argument('--models', type=Path, default=HERE/'run')
    args = cli.parse_args()
    print(json.dumps(rank(json.loads(args.samples.read_text(encoding='utf-8')),
                          args.weights, args.models), indent=2, allow_nan=False))
