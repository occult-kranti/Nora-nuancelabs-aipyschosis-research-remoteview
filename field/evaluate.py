"""Five-way same-project retrieval. No project information enters the trained features."""
import argparse,csv,json,itertools,random,math
from pathlib import Path
from train import unit,load,np
from sources import digest
from collections import Counter

def matrices(folder,features,models):
    text,reps=load(folder,features)
    info=json.loads((models/'training.json').read_text())
    for name in reps:assert digest((features/(name+'.npy')).read_bytes())==info['input_hashes'][name]
    for f,sha in info['checkpoint_hashes'].items():
        assert Path(f).name==f and digest((models/f).read_bytes())==sha
    tf=json.loads((models/'tfidf.json').read_text())
    v=np.array([[counter[t] for t in tf['terms']] for counter in map(lambda s:Counter(s.split()),text)],dtype=float)
    v[v>0]=1+np.log(v[v>0])
    rows={'TFIDF':unit(v*np.array(tf['idf']))}
    for method,x in reps.items():
        for variant in ['-fit','-shuffle']:
            with np.load(models/(method+variant+'.npz'),allow_pickle=False) as z:
                assert np.allclose(z['mean'],x[:100].mean(0),atol=1e-10)
                original=unit(x-z['mean'])
                rows[method]=original
                rows[method+variant]=np.concatenate([original,unit(original@z['projection'])],axis=1)/np.sqrt(2)
    return rows

def schedule(n,slots,k,seed):
    rng=np.random.default_rng(seed)
    queries=[];candidates=[];positions=[];groups=[]
    for panel in range(n//k):
        ids=np.arange(panel*k,panel*k+k)
        for a,b in itertools.permutations(range(slots),2):
            for j in ids:
                order=rng.permutation(ids)
                queries.append(j*slots+a)
                candidates.append(order*slots+b)
                positions.append(np.where(order==j)[0][0])
                groups.append(panel+1)
    return [np.array(t) for t in [queries,candidates,positions,groups]]
def pick(sim,plan):
    q,c,t,g=plan
    scores=sim[q[:,None],c]
    winner=scores.argmax(1)
    truth=scores[np.arange(len(q)),t][:,None]
    ranks=1+(scores>truth).sum(1)+((scores==truth)&(np.arange(c.shape[1])<t[:,None])).sum(1)
    assert np.array_equal(ranks==1,winner==t)
    return winner,ranks,scores

def distribution(a):
    return dict(n=len(a),mean=float(np.mean(a)),q025=float(np.quantile(a,.025)),median=float(np.median(a)),q975=float(np.quantile(a,.975)),minimum=int(np.min(a)),maximum=int(np.max(a)))

def diagnostics(sim,slots,plan,shuffle=True):
    q,c,t,g=plan
    n=len(q)//slots//(slots-1)
    assert n%5==0
    winner,rank,scores=pick(sim,plan)
    hit=winner==t
    out=dict(n=len(t),hits=int(hit.sum()),misses=int((~hit).sum()),mrr=float((1/rank).mean()),
        by_rank=np.bincount(rank,minlength=6)[1:].tolist(),
        panels=[int(hit[g==i].sum()) for i in range(1,max(g)+1)],
        reversed_changes=int(np.sum(winner!=4-scores[:,::-1].argmax(1))),
        by_pair={chr(65+a)+chr(65+b):int(hit[(q%slots==a)&(c[:,0]%slots==b)].sum())
                 for a,b in itertools.permutations(range(slots),2)})
    if n==20:
        extra=pick(sim,schedule(n,slots,n,1901))[1]
        out['twenty_way']=dict(hits=int((extra==1).sum()),mrr=float((1/extra).mean()))
    # A perfect copy control ranks a query against itself and the other projects in its speaker slot.
    copy=pick(sim,(q,(c//slots)*slots+(q%slots)[:,None],t,g))[1]
    out['copy_hits']=int((copy==1).sum())
    rng=np.random.default_rng(4707)
    trial=[]
    for _ in range(100):
        mapping=(rng.permutation(n)[:,None]*slots+np.arange(slots)).ravel()
        trial.append(int((pick(sim,(mapping[q],mapping[c],t,g))[1]==1).sum()))
    out['regrouped']=distribution(trial)
    if shuffle:
        # Keep choices fixed. Permute the assignment of project IDs to each slot within
        # a panel. The same assignment is used for all directions and all references.
        rng=np.random.default_rng(85240)
        ref=c[np.arange(len(c)),winner]
        null=[]
        for _ in range(50):
            ids=np.argsort(rng.random((100,n//5,slots,5)),axis=-1)
            ids=ids.transpose((0,1,3,2)).reshape(100,n*slots)
            null.extend((ids[:,q]==ids[:,ref]).sum(1).tolist())
        out['random_alignment']=distribution(null)
    return out,hit,winner,rank,scores

def run(inputs,features,models,out):
    rows=matrices(inputs,features,models)
    results={};records=[]
    for task,n,slots,start,seed in [('archive',20,4,100,1856),('control',50,2,180,6167)]:
        plan=schedule(n,slots,5,seed)
        q,c,t,panels=plan
        def key(i):return ('P%02d'%(26+i//slots) if task=='archive' else 'C%02d'%(1+i//slots))
        summary=dict(first_option=int((t==0).sum()),n=len(q),methods={},contrasts={})
        hits={}
        for method,v in rows.items():
            y=v[start:start+slots*n]
            assert len(y)==slots*n and np.isfinite(y).all()
            sim=y@y.T
            stats,hit,choice,ranks,scores=diagnostics(sim,slots,plan)
            summary['methods'][method]=stats;hits[method]=hit
            if method.endswith('-fit'):
                other=hits[method[:-4]]
                summary['contrasts'][method]=dict(gains=int((hit&~other).sum()),losses=int((~hit&other).sum()),
                    both=int((hit&other).sum()),neither=int((~hit&~other).sum()),
                    panel_change=[int(hit[panels==i].sum()-other[panels==i].sum()) for i in range(1,1+n//5)])
            for j,idx in enumerate(q):
                opts=c[j];selected=opts[choice[j]]
                records.append([task,method,panels[j],j+1,chr(65+idx%slots),chr(65+selected%slots),
                    key(idx),key(selected),ranks[j],'Hit' if hit[j] else 'Miss',
                    '|'.join(map(key,opts)),'|'.join(format(x,'.10f') for x in scores[j])])
        results[task]=summary
    out.mkdir(exist_ok=True,parents=True)
    with (out/'scores.csv').open('x',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('task method panel item source reference truth choice rank result options scores'.split())
        w.writerows(records)
    with (out/'summary.json').open('x',newline='') as f:json.dump(results,f,indent=2,allow_nan=False);f.write('\n')
    print('Wrote',len(records),'decisions.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['inputs','features','models','out']:p.add_argument(k,type=Path)
    a=p.parse_args()
    run(a.inputs,a.features,a.models,a.out)
