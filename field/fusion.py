"""Fit a two-degree-of-freedom ranker. The extra test speakers never enter the objective."""
import csv,json,argparse,itertools
from pathlib import Path
from collections import Counter
from train import PAIRS,unit,load,np
from evaluate import pick,schedule
from extra import extra_data
from sources import digest

def represent(inputs,f1,f2,models):
    first,base=load(inputs,f1)
    more,meta=extra_data(inputs)
    assert json.loads((f2/'manifest.json').read_text())==json.loads(json.dumps(meta))
    matrices={}
    data=json.loads((models/'tfidf.json').read_text())
    v=np.array([[c[t] for t in data['terms']] for c in (Counter(s.split()) for s in first[:100]+more)],float)
    v[v>0]=1+np.log(v[v>0])
    matrices['TFIDF']=unit(v*np.asarray(data['idf']))
    for name,x in base.items():
        z=np.load(f2/(name+'.npy'),allow_pickle=False)
        assert z.shape==(250,x.shape[1]) and np.isfinite(z).all()
        with np.load(models/(name+'-fit.npz'),allow_pickle=False) as h:
            rep=unit(np.vstack([x[:100],unit(z.astype(float))])-h['mean'])
            matrices[name]=rep
            matrices[name+'-fit']=np.hstack([rep,unit(rep@h['projection'])])/np.sqrt(2)
    return matrices,meta

ORDER=['TFIDF','BGE','Smol']
def fit(matrices,nviews):
    from scipy.optimize import minimize
    # The fit can access only the original 25 projects and their two training crops.
    index=np.arange(100).reshape(25,4).T
    stacks=[]
    for name in ORDER:
        x=matrices[name][:nviews*100]
        g=x@x.T
        stacks.append(np.stack([g[np.ix_(index[a]+100*u,index[b]+100*v)] for a,b in PAIRS
                      for u in range(nviews) for v in range(nviews)]))
    sims=np.stack(stacks,axis=-1)/.10
    def loss(w):
        z=sims@w
        z-=z.max(axis=2,keepdims=True)
        exp=np.exp(z);p=exp/exp.sum(axis=2,keepdims=True)
        objective=(np.log(exp.sum(2))-np.diagonal(z,axis1=1,axis2=2)).mean()+.05*np.sum((w-1/3)**2)
        grad=((p-np.eye(25))[...,None]*sims).sum(axis=2).mean(axis=(0,1))+.10*(w-1/3)
        return objective,grad
    r=minimize(loss,np.ones(3)/3,jac=True,bounds=[(0.,1.)]*3,constraints={'type':'eq','fun':lambda w:w.sum()-1},
               method='SLSQP',options={'ftol':1e-12,'maxiter':500})
    if not r.success or abs(r.x.sum()-1)>1e-8:raise RuntimeError(r.message)
    return dict(zip(ORDER,r.x.tolist()))
def blend(x,w):
    return np.hstack([np.sqrt(w[k])*x[k] for k in ORDER])
def run(inputs,f1,f2,models,out,stage):
    xs,meta=represent(inputs,f1,f2,models)
    out.mkdir(parents=True,exist_ok=True)
    fn=out/'fusion.json'
    if stage=='fit':
        config=dict(metadata=meta,uniform={k:1/3 for k in ORDER},plain=fit(xs,1),augmented=fit(xs,3),
                    features={k:digest((f2/(k+'.npy')).read_bytes()) for k in ORDER[1:]})
        with fn.open('x',newline='') as f:json.dump(config,f,indent=2);f.write('\n')
        return
    config=json.loads(fn.read_text())
    assert config['metadata']==json.loads(json.dumps(meta))
    for k in ORDER[1:]:assert digest((f2/(k+'.npy')).read_bytes())==config['features'][k]
    for k in ['uniform','plain','augmented']:xs[k]=blend(xs,config[k])
    report={};rows=[];masks={}
    for name,x in xs.items():
        counts=[];wide=[];ranks=[];tied=0
        for start,n,offset in [(0,15,0),(15,10,3)]:
            first=300+start*2;vals=x[first:first+n*2]
            sim=vals@vals.T
            plan=schedule(n,2,5,915+offset)
            q,c,t,g=plan
            j,r,s=pick(sim,plan)
            tied+=int((j!=4-s[:,::-1].argmax(1)).sum())
            ranks.extend(r.tolist())
            counts.extend(int(((r==1)&(g==p)).sum())for p in range(1,n//5+1))
            wide.append(int((pick(sim,schedule(n,2,n,173+offset))[1]==1).sum()))
            def label(ix):return 'H%02d'%(1+start+ix//2)
            for i,v in enumerate(q):
                source='EF' if not offset else 'GH'
                rows.append([name,offset+g[i],2*start+i+1,source[v%2],source[1-v%2],label(v),label(c[i,j[i]]),
                    r[i],'Hit' if r[i]==1 else 'Miss','|'.join(label(o) for o in c[i]),'|'.join(f'{val:.10f}' for val in s[i])])
        masks[name]=np.array(ranks)==1
        report[name]=dict(hits=sum(counts),panels=counts,omit_partial=sum(counts)-counts[meta['partial_panel']-1],
             all_fifteen=wide[0],all_ten=wide[1],mrr=float(np.mean(1/np.array(ranks))),reversed_changes=tied)
    a=masks['augmented'];b=masks['uniform']
    report['paired']=dict(gains=int((a&~b).sum()),losses=int((b&~a).sum()),both=int((a&b).sum()),neither=int((~a&~b).sum()))
    with (out/'transfer.json').open('x',newline='') as f:json.dump(report,f,indent=2);f.write('\n')
    with (out/'transfer.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('method panel item source reference truth choice rank result options scores'.split());w.writerows(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['fit','score'])
    for k in ['inputs','features','extra','models','out']:p.add_argument(k,type=Path)
    a=p.parse_args()
    run(a.inputs,a.features,a.extra,a.models,a.out,a.stage)
