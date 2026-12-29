"""Verify released ledgers and the offline viewer using only Python's standard library."""
import json
import math
import tempfile
from collections import defaultdict, Counter
from pathlib import Path
from sources import digest
from view import build, rows, METHODS

ROOT = Path(__file__).resolve().parent
RUN = ROOT/'run'


def read(name):
    return json.loads((RUN/name).read_text(encoding='utf-8'))


def check_training():
    split = read('../split.json')
    cfg = read('fusion.json')
    assert len(set(split['archive_rows'])) == len(split['archive_rows']) == 45
    assert split['n_reports'] == 180 and sum(split['rejected'].values()) == 318-45
    new = cfg['metadata']['heldout']
    assert len(set(new)) == len(new) == 25 and not set(new).intersection(split['archive_rows'])
    assert digest((ROOT/'sensory.txt').read_bytes()) == split['lexicon_sha']
    training = read('training.json')
    assert (training['train_docs'], training['train_reports'], training['pairs']) == (25, 100, 300)
    assert set(training['checkpoint_hashes']) == {'tfidf.json'} | {
        k+'.npz' for k in ['BGE-fit', 'BGE-shuffle', 'Smol-fit', 'Smol-shuffle']}
    for k, h in training['checkpoint_hashes'].items():
        assert digest((RUN/k).read_bytes()) == h, k
    for k in ('plain', 'augmented', 'uniform'):
        assert set(cfg[k]) == {'BGE', 'TFIDF', 'Smol'}
        assert math.isclose(sum(cfg[k].values()), 1) and min(cfg[k].values()) >= 0


def check_ranks():
    summary = read('summary.json')
    transfer = read('transfer.json')
    expected = {'archive': (240, 4, METHODS), 'control': (100, 10, METHODS),
                'transfer': (50, 5, ['TFIDF','BGE','Smol','BGE-fit','Smol-fit','uniform','plain','augmented'])}
    plans = {}
    decisions = defaultdict(dict)
    for row in rows(RUN/'scores.csv') + rows(RUN/'transfer.csv'):
        t = row.get('task', 'transfer')
        m, i, p = row['method'], int(row['item']), int(row['panel'])
        n, panels, methods = expected[t]
        assert m in methods and i not in decisions[t,m] and 1 <= i <= n
        assert p == 1+(i-1)//(n//panels) and row['source'] != row['reference']
        candidates = row['options'].split('|')
        values = list(map(float, row['scores'].split('|')))
        assert len(candidates) == len(set(candidates)) == len(values) == 5
        assert all(math.isfinite(x) and abs(x) <= 1.000000001 for x in values)
        plan = (row['source'], row['reference'], row['truth'], candidates)
        assert plans.setdefault((t,i), plan) == plan
        order = sorted(range(5), key=values.__getitem__, reverse=True)
        rank = order.index(candidates.index(row['truth'])) + 1
        assert int(row['rank']) == rank and row['choice'] == candidates[order[0]], (t,m,i)
        assert row['result'] == ('Hit' if rank == 1 else 'Miss')
        decisions[t,m][i] = (rank, p, values, values.count(max(values)) > 1)
    for t, (n, panels, methods) in expected.items():
        for m in methods:
            d = decisions[t,m]
            assert len(d) == n
            s = transfer[m] if t == 'transfer' else summary[t]['methods'][m]
            counts = Counter(p for r,p,_,_ in d.values() if r == 1)
            assert s['hits'] == sum(counts.values())
            assert s['panels'] == [counts[p] for p in range(1,panels+1)]
            assert s['reversed_changes'] == sum(x[3] for x in d.values())
            assert math.isclose(s['mrr'], math.fsum(1/x[0] for x in d.values()) / n)
            if t != 'transfer':
                assert s['misses'] == n-s['hits']
                assert s['by_rank'] == [sum(x[0]==r for x in d.values()) for r in range(1,6)]
        pairs = [('augmented', 'uniform')] if t == 'transfer' else [('Smol-fit','Smol'), ('BGE-fit','BGE')]
        for a,b in pairs:
            cases = Counter((decisions[t,a][i][0]==1,decisions[t,b][i][0]==1) for i in range(1,n+1))
            s = transfer['paired'] if t == 'transfer' else summary[t]['contrasts'][a]
            for name, case in zip(('gains','losses','both','neither'), ((1,0),(0,1),(1,1),(0,0))):
                assert cases[case] == s[name]
    config = read('fusion.json')
    for m in ('plain','augmented','uniform'):
        for i in range(1,51):
            for j, score in enumerate(decisions['transfer',m][i][2]):
                recomputed = sum(w*decisions['transfer',k][i][2][j] for k,w in config[m].items())
                assert abs(score-recomputed) < 1.1e-10
    assert sum(map(len, decisions.values())) == 2780


def check_filters():
    original = {(r.get('task','transfer'), int(r['item'])): r for r in
                rows(RUN/'scores.csv') + rows(RUN/'transfer.csv')
                if r['method']=='TFIDF' and r.get('task')!='control'}
    filters = read('lexical.json')
    baseline = read('tfidf.json')
    assert filters['original']['terms'] == baseline['terms']
    assert all(math.isclose(x,y) for x,y in zip(baseline['idf'],filters['original']['idf'],strict=True))
    assert len(original) == 290 and set(filters) == {'original','mask','full','full_mask'}
    seen = set()
    totals = defaultdict(Counter)
    for row in rows(RUN/'ablation.csv'):
        m,t,i = row['method'],row['task'],int(row['item'])
        base = original[t,i]
        assert m in filters and (m,t,i) not in seen
        seen.add((m,t,i))
        assert all(row[k]==base[k] for k in ['source','reference','truth','panel','options'])
        opts = row['options'].split('|')
        v = list(map(float,row['scores'].split('|')))
        assert len(v)==5 and all(0<=x<=1 for x in v)
        order = sorted(range(5),key=v.__getitem__,reverse=True)
        hit = opts[order[0]]==row['truth']
        assert row['choice']==opts[order[0]] and int(row['rank'])==order.index(opts.index(row['truth']))+1
        assert row['result']==('Hit' if hit else 'Miss')
        if m=='original':
            assert row['choice']==base['choice'] and row['rank']==base['rank']
            assert all(abs(x-float(y))<=1.1e-10 for x,y in zip(v,base['scores'].split('|')))
        c=totals[m,t]
        c['n']+=1
        c['hits']+=hit
        c['gains']+=hit and base['result']=='Miss'
        c['losses']+=not hit and base['result']=='Hit'
        c[int(row['panel'])]+=hit
    assert len(seen)==1160
    for (mode,task),c in totals.items():
        stats=read('ablation.json')[mode][task]
        assert all(stats[k]==c[k] for k in ['n','hits','gains','losses'])
        assert stats['panels']==[c[i+1] for i in range(4 if task=='archive' else 5)]


def check_confidence():
    stats = read('calibration-summary.json')
    assert stats['plan_sha256'] == digest((ROOT/'calibration.md').read_bytes())
    model = stats['model']
    data = rows(RUN/'calibration-results.csv')
    assert len(data) == stats['test_n'] == 1074
    assert len({r['session_id'] for r in data}) == stats['test_sessions'] == 124
    losses = defaultdict(list)
    for i,r in enumerate(data,1):
        assert int(r['id']) == i and r['outcome'] in ('Hit','Miss')
        z = (float(r['confidence']) - model['mean']) / model['sd']
        prob = 1/(1+math.exp(-model['intercept']-model['slope']*z))
        assert abs(prob-float(r['probability'])) < 1e-12
        assert r['prediction'] == ('Hit' if prob >= .5 else 'Miss')
        assert int(r['correct']) == (r['prediction']==r['outcome'])
        for name,p in [('confidence',prob),('training_rate',model['rate']),('half',.5)]:
            losses[name].append((p-(r['outcome']=='Hit'))**2)
    for k,v in losses.items():
        assert abs(math.fsum(v)/len(v)-stats['performance'][k]['brier']) < 1e-12


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without optimization to enable verification')
    check_training()
    check_ranks()
    check_filters()
    check_confidence()
    with tempfile.TemporaryDirectory() as d:
        page = Path(d)/'test.html'
        build(RUN, page)
        assert page.read_bytes() == (ROOT/'Remote-Viewing-Lab.html').read_bytes()
    print('Verified splits, checkpoints, 2,780 rankings, 1,160 filter rows, 1,074 forecasts and HTML rebuild.')
