"""Post-score diagnostics only. Never export excerpts or modify the locked data."""
import argparse
import collections
import itertools
import json
from pathlib import Path
from extract import reports, SLOTS, VOCAB, clean
from sources import get
from extra import extra_data, segments


def shingles(seq, n):
    return set(zip(*(seq[i:] for i in range(n))))


def audit(folder):
    core, ids, _ = reports(folder)
    extra, meta = extra_data(folder)
    docs = [segments(json.loads(line)['text']) for line in
            get(folder,'fs.jsonl').read_text(encoding='utf8').splitlines()]
    groups = {}
    for name, rows, slots, target in [
        ('train', ids[:25], SLOTS, list(itertools.chain(*core[:25]))),
        ('primary', ids[25:], SLOTS, list(itertools.chain(*core[25:]))),
        ('extra', meta['heldout'], None, extra[200:])
    ]:
        windows = [docs[i][s][60:660] for j,i in enumerate(rows)
                   for s in (slots or (('ka','tr') if j<15 else ('da','di')))]
        assert [clean(w) for w in windows] == target
        groups[name] = windows
    result = {}
    for name, windows in groups.items():
        negated = lost = available = 0
        for w in windows:
            pos = [i for i,x in enumerate(w) if x in VOCAB]
            available += len(pos)
            lost += max(0, len(pos)-48)
            negated += any(i>0 and w[i-1] in {'no','not','never','without'} for i in pos[:48])
        result[name] = dict(sections=len(windows), raw_words=sum(map(len,windows)),
                            available_matches=available, dropped_by_cap=lost,
                            possible_lost_negation_sections=negated,
                            unique_terms=len(set(' '.join(map(clean,windows)).split())))
    for a,b in itertools.combinations(groups,2):
        stats = {}
        for title, size, tokens in [('unfiltered_10gram',10,lambda x:x),
                                     ('filtered_4gram',4,lambda x:clean(x).split())]:
            left,right = [[shingles(tokens(w),size) for w in groups[k]] for k in (a,b)]
            pairs = [(len(s&t),len(s|t)) for s,t in itertools.product(left,right)]
            stats[title] = dict(pairs=len(pairs),pairs_sharing_any=sum(i>0 for i,_ in pairs),
                                max_jaccard=max(i/j for i,j in pairs))
        result[a+'_vs_'+b]=stats
    return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    a.output.write_text(json.dumps(audit(a.inputs),indent=2)+'\n', encoding='utf8', newline='')
