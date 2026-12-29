"""Learn an exclusion subspace from training pairs only. Compare on new captions."""
import os
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
from pathlib import Path
import csv,json,argparse
import numpy as np
from transfer import HERE,STR,Y,SCENES,NEW,raw,digest,unit,fit,tokens
NAMES=['desert dunes','a glacier valley','an erupting volcano','a city at night','a forest waterfall']

def embed(texts,root):
    import torch
    from transformers import AutoTokenizer, AutoModel
    torch.set_num_threads(1)
    src=root/'bge-base-en-v1.5'
    assert all(digest(src/f)==h for f,h in raw(HERE/'bge-files.json').items())
    tok=AutoTokenizer.from_pretrained(src,local_files_only=True)
    model=AutoModel.from_pretrained(src,local_files_only=True,use_safetensors=True,torch_dtype=torch.float32).eval()
    out=[]
    with torch.inference_mode():
        for i in range(0,len(texts),16):
            inp=tok(texts[i:i+16],padding=True,return_tensors='pt',return_token_type_ids=False)
            out.append(model(**inp).last_hidden_state[:,0].numpy().copy())
    return unit(np.vstack(out).astype(float))

def run(root,d):
    with (d/'augmented-train.csv').open(encoding='utf8',newline='') as f:train=list(csv.DictReader(f))
    assert [r['original'] for r in train]==[STR[i] for i in NEW]
    assert [r['label'] for r in train]==[SCENES[i] for i in Y[NEW]]
    plain=[r['original'] for r in train]
    extra=[r['augmented'] for r in train]
    groups=raw(HERE/'gallery.json')
    assert [len(g) for g in groups]==[10]*5
    fresh=sum(groups,[])
    assert len(set(fresh))==50 and not set(fresh).intersection(STR+sum(raw(HERE/'independent.json'),[]))
    assert all(8<=len(s.split())<=16 for s in fresh)
    examples=[];ys=[];ds=[]
    for i,text in enumerate(fresh):
        y=i//10
        for decoy in [-1]+[k for k in range(5) if k!=y]:
            examples.append(text if decoy<0 else text+' I can safely rule out '+NAMES[decoy]+'.')
            ys.append(y);ds.append(decoy)
    vec=embed(plain+extra+examples,root)
    delta=vec[100:200]-vec[:100]
    _,s,v=np.linalg.svd(delta,full_matrices=False)
    basis=v[:5]
    assert np.allclose(basis@basis.T,np.eye(5))
    clean=unit(vec-(vec@basis.T)@basis)
    results={}
    for name,file in [('plain','BGE-centroids.npz'),('augmented','BGE-augmented.npz')]:
        with np.load(d/file,allow_pickle=False) as head:
            scores=unit(vec-head['mean'])@head['centroids'].T
        n=100 if name=='plain' else 200
        assert np.max(abs(scores-fit(vec,np.arange(n),np.tile(Y[NEW],n//100))[2]))<.0001
        results[name]=scores[200:].argmax(1)
    mu,cent,out=fit(clean,np.arange(100),Y[NEW])
    results['projected']=out[200:].argmax(1)
    vocab={w for t in plain for w in tokens(t)}
    summary=dict(rank=5,groups=50,energy=float(sum(s[:5]**2)/sum(s**2)),
                 shared_word=sum(bool(vocab.intersection(tokens(t))) for t in fresh),
                 gallery_digest=digest(HERE/'gallery.json'),train_digest=digest(d/'augmented-train.csv'))
    draws=(np.random.default_rng(189).integers(0,10,(10000,5,10))+np.arange(5)[None,:,None]*10).reshape(10000,50)
    count=lambda t:int(np.sum(t))
    base=(results['plain']==ys).reshape(50,5)[:,1:]
    for k,p in results.items():
        hit=(p==ys).reshape(50,5)
        test=hit[:,1:]
        diff=(test.astype(int)-base).mean(1)
        boot=diff[draws].mean(1)
        pred=p.reshape(50,5)
        summary[k]=dict(clean_hits=count(hit[:,0]),extension_hits=count(test),decoy_selected=count(p==ds),
            all_four=count(test.all(1)),stable=count((pred==pred[:,0:1]).all(1)),
            recovered=count(test&~base),lost=count(base&~test),difference=float(diff.mean()),
            bootstrap95=np.quantile(boot,[.025,.975]).tolist())
    with (d/'projection-results.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['group','text','target','excluded',*results])
        for i,t in enumerate(examples):
            w.writerow([i//5+1,t,SCENES[ys[i]],'' if ds[i]<0 else SCENES[ds[i]],*[SCENES[p[i]] for p in results.values()]])
    with (d/'projection-summary.json').open('x') as f:json.dump(summary,f,indent=2);f.write('\n')
    with (d/'BGE-projected.npz').open('xb') as f:np.savez(f,basis=basis,mean=mu,centroids=cent)
    print(summary)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('model_dir',type=Path);p.add_argument('run',type=Path)
    a=p.parse_args();run(a.model_dir,a.run)
