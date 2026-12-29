"""Fit shared contrastive projections to the first 25 projects and freeze before scoring."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
import argparse, json, itertools
from pathlib import Path
import numpy as np
from extract import HERE,corpus
from sources import digest

PAIRS=list(itertools.permutations(range(4),2))
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)

def load(inputs,features):
    text,meta=corpus(inputs)
    assert json.loads(json.dumps(meta))==json.loads((features/'manifest.json').read_text())==json.loads((HERE/'split.json').read_text())
    assert len(text)==280
    reps={}
    for name,width in [('BGE',768),('Smol',576)]:
        x=np.load(features/(name+'.npy'),allow_pickle=False)
        assert x.shape==(280,width) and np.isfinite(x).all()
        reps[name]=unit(x.astype(np.float64))
    return text,reps

def objective(w,x,base):
    """Symmetric many-to-many training. All unordered slot pairs enter in both directions."""
    z=x@w
    y=unit(z)
    sims=(base+y@y.T)*5.0
    # rows and columns index different slots over all 25 projects
    idx=np.arange(100).reshape(25,4).T
    row=np.array([idx[a] for a,b in PAIRS])[:,:,None]
    col=np.array([idx[b] for a,b in PAIRS])[:,None,:]
    scores=sims[row,col]
    scores=scores-scores.max(axis=2,keepdims=True)
    exp=np.exp(scores)
    loss=(np.log(exp.sum(axis=2))-np.diagonal(scores,axis1=1,axis2=2)).mean()
    grad=np.zeros((100,100))
    grad[row,col]=(exp/exp.sum(axis=2,keepdims=True)-np.eye(25))*5.0/300
    dy=(grad+grad.T)@y
    dz=(dy-y*(y*dy).sum(axis=1,keepdims=True))/np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1e-12)
    return float(loss),x.T@dz,float((scores.argmax(axis=2)==np.arange(25)).mean())

def train(x,shuffle):
    assert x.shape[0]==100
    if shuffle:
        rng=np.random.default_rng(38626)
        pos=np.stack([rng.permutation(25)*4+s for s in range(4)],axis=1).reshape(-1)
        x=x[pos]
    base=x@x.T
    w=np.random.default_rng(194).normal(size=(x.shape[1],32))/np.sqrt(32)
    first=0;second=0;trace=[]
    for step in range(61):
        loss,g,rate=objective(w,x,base)
        if step%10==0:trace.append(dict(step=step,loss=loss,training_top1=rate))
        if step==60:break
        first=.9*first+.1*g;second=.999*second+.001*g*g
        w-=.003*(first/(1-.9**(step+1)))/(np.sqrt(second/(1-.999**(step+1)))+1e-8)
    assert np.isfinite(w).all()
    return w,trace

def fit(inputs,features,out):
    from sklearn.feature_extraction.text import TfidfVectorizer
    text,reps=load(inputs,features)
    out.mkdir(parents=True,exist_ok=True)
    info={'train_docs':25,'train_reports':100,'pairs':300,'trajectory':{},'checkpoint_hashes':{},
        'input_hashes':{name:digest((features/(name+'.npy')).read_bytes()) for name in reps}}
    for name,x in reps.items():
        mu=x[:100].mean(0)
        for shuffle in [False,True]:
            label=name+('-shuffle' if shuffle else '-fit')
            w,trace=train(unit(x[:100]-mu),shuffle)
            info['trajectory'][label]=trace
            with (out/(label+'.npz')).open('xb') as f:np.savez(f,projection=w,mean=mu)
    vectorizer=TfidfVectorizer(sublinear_tf=True)
    vectorizer.fit(text[:100])
    with (out/'tfidf.json').open('x',newline='') as f:
        json.dump(dict(terms=vectorizer.get_feature_names_out().tolist(),idf=vectorizer.idf_.tolist()),f);f.write('\n')
    for p in [out/'tfidf.json',*(out/(k+'.npz') for k in info['trajectory'])]:
        info['checkpoint_hashes'][p.name]=digest(p.read_bytes())
    with (out/'training.json').open('x',newline='') as f:json.dump(info,f,indent=2);f.write('\n')
    print('Saved two fitted models, two label-shuffle controls and training-only TF-IDF.')
def self_test():
    rng=np.random.default_rng(12)
    x=unit(rng.normal(size=(100,19)));w=rng.normal(size=(19,32))
    g=objective(w,x,x@x.T)[1]
    for _ in range(8):
        d=unit(rng.normal(size=w.shape))
        a,b=[objective(w+c*d,x,x@x.T)[0] for c in (1e-5,-1e-5)]
        assert abs((a-b)/2e-5-(g*d).sum())<1e-7
    print('Projection gradients agree with finite differences.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sources',type=Path);p.add_argument('features',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();self_test();fit(a.sources,a.features,a.out)
