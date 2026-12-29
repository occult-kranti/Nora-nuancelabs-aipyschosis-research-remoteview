"""Post-hoc 2 by 2 training-data ablation. Preserve all original candidate schedules."""
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
from extract import VOCAB
from sources import get
from extra import segments

MODES = ['original','mask','full','full_mask']
NEG = {'no','not','without','never'}


def tokens(seq, mode):
    positions = [i for i,w in enumerate(seq) if w in VOCAB]
    if 'full' not in mode:
        positions = positions[:48]
    # Mask only after fixing the window. A removed word never shifts the cap.
    return [seq[i] for i in positions if 'mask' not in mode or i==0 or seq[i-1] not in NEG]


def fit(rows):
    df = Counter(w for row in rows for w in set(row))
    return {w:1+math.log((1+len(rows))/(1+df[w])) for w in sorted(df)}


def vector(row, weights):
    rep = {t:(1+math.log(c))*weights[t] for t,c in Counter(row).items() if t in weights}
    norm = math.sqrt(math.fsum(w*w for w in rep.values()))
    assert norm > 0
    return {k:v/norm for k,v in rep.items()}


def run(inputs, out):
    assert tokens('not blue light without water'.split(),'mask') == ['light']
    assert tokens(['not','blue']+['red']*47+['water'],'mask') == ['red']*47
    assert tokens(['not','blue']+['red']*47+['water'],'full_mask') == ['red']*47+['water']
    docs = [segments(json.loads(line)['text']) for line in
            get(inputs,'fs.jsonl').read_text(encoding='utf8').splitlines()]
    primary = json.loads(Path(__file__).with_name('split.json').read_text())['archive_rows']
    extra = json.loads((out/'fusion.json').read_text())['metadata']['heldout']
    data = {}
    for ids, prefix, slots, start in [(primary,'P',['in','az','ye','sh'],0),
                                      (extra[:15],'H',['ka','tr'],0),(extra[15:],'H',['da','di'],15)]:
        for i,j in enumerate(ids,1+start):
            for s in slots:
                data[prefix+f'{i:02d}', 'ABCDEFGH'['in az ye sh ka tr da di'.split().index(s)]] = docs[j][s][60:660]
    assert len(data)==230
    results,models,ledger = {},{},[]
    for mode in MODES:
        groups = {k:tokens(w,mode) for k,w in data.items()}
        train = [seq for (key,_),seq in groups.items() if key.startswith('P') and int(key[1:]) <= 25]
        assert len(train)==100
        weights = fit(train)
        models[mode] = dict(terms=list(weights),idf=list(weights.values()))
        v = {k:vector(w,weights) for k,w in groups.items()}
        results[mode]={}
        for task,filename in [('archive','scores.csv'),('transfer','transfer.csv')]:
            changes,counts = Counter(),Counter()
            with (out/filename).open(newline='') as f:
                rows = [r for r in csv.DictReader(f) if r.get('task',task)==task and r['method']=='TFIDF']
            for row in rows:
                query = v[row['truth'],row['source']]
                options = row['options'].split('|')
                values = [math.fsum(a*v[k,row['reference']].get(w,0.) for w,a in query.items()) for k in options]
                order = sorted(range(5),key=values.__getitem__,reverse=True)
                rank = order.index(options.index(row['truth'])) + 1
                choice = options[order[0]]
                if mode=='original':
                    assert choice==row['choice'] and rank==int(row['rank'])
                    assert all(abs(y-float(x))<5.1e-11 for x,y in zip(row['scores'].split('|'),values))
                changes[rank==1,row['result']=='Hit']+=1
                counts[int(row['panel'])]+=int(rank==1)
                ledger.append([task,mode,row['panel'],row['item'],row['source'],row['reference'],
                        row['truth'],choice,rank,'Hit' if rank==1 else 'Miss',row['options'],
                        '|'.join(f'{x:.10f}' for x in values)])
            results[mode][task] = dict(n=len(rows),hits=sum(counts.values()),gains=changes[1,0],
                                        losses=changes[0,1], panels=[counts[k] for k in sorted(counts)])
    for name,d in [('ablation.json',results),('lexical.json',models)]:
        (out/name).write_text(json.dumps(d,separators=(',',':'))+'\n',encoding='utf8',newline='')
    with (out/'ablation.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('task method panel item source reference truth choice rank result options scores'.split())
        w.writerows(ledger)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('inputs',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    run(args.inputs,args.out)
