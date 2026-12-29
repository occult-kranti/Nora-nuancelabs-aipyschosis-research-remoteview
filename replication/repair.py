"""Retrain BGE class centroids with explicit exclusions. Separate exploratory endpoint."""
import os
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
from pathlib import Path
import csv,json,argparse,collections
import numpy as np
from transfer import HERE,STR,Y,SCENES,NEW,raw,digest,unit,fit,tokens

def experiment(root,folder):
    import torch
    from transformers import AutoTokenizer,AutoModel
    torch.set_num_threads(1)
    src=root/'bge-base-en-v1.5'
    assert all(digest(src/f)==h for f,h in raw(HERE/'bge-files.json').items())
    tok=AutoTokenizer.from_pretrained(src,local_files_only=True)
    model=AutoModel.from_pretrained(src,local_files_only=True,use_safetensors=True,torch_dtype=torch.float32).eval()
    names=['desert dunes','a glacier valley','an erupting volcano','a city at night','a forest waterfall']
    fresh=raw(HERE/'independent.json')
    assert [len(g) for g in fresh]==[8]*5
    train=[STR[i] for i in NEW];new=sum(fresh,[])
    assert len(set(new))==40 and not set(new).intersection(STR)
    def decoys(n):
        return np.array([(i+1+j%4)%5 for i in range(5) for j in range(n)])
    a=decoys(20);b=decoys(8)
    extra=[s+' The picture does not show '+names[k]+'.' for s,k in zip(train,a)]
    altered=[s+' The observer rules out '+names[k]+'.' for s,k in zip(new,b)]
    texts=train+extra+new+altered
    reps=[]
    with torch.inference_mode():
        for j in range(0,len(texts),16):
            inputs=tok(texts[j:j+16],padding=True,return_tensors='pt',return_token_type_ids=False)
            h=model(**inputs).last_hidden_state[:,0]
            reps.append(h.numpy().copy())
    x=unit(np.vstack(reps).astype(float))
    with np.load(folder/'BGE-centroids.npz',allow_pickle=False) as pack:
        base=unit(x-pack['mean'])@pack['centroids'].T
    assert np.max(abs(base-fit(x,np.arange(100),Y[NEW])[2]))<.0001
    mu,cent,aug=fit(x,np.arange(200),np.tile(Y[NEW],2))
    labels=np.repeat(np.arange(5),8)
    assert np.all(b!=labels)
    ori=base[200:240].copy()
    def mask(fields):
        z=ori.copy()
        z[np.arange(40),fields]=-np.inf
        return z.argmax(axis=1)
    pred=dict(plain_clean=ori.argmax(1),plain_exclusion=base[240:].argmax(1),
              augmented_clean=aug[200:240].argmax(1),augmented_exclusion=aug[240:].argmax(1),
              structured=mask(b),bad_metadata=mask(labels))
    assert np.all(pred['bad_metadata']!=labels)
    report={}
    for k,r in pred.items():
        reference=pred['plain_clean' if k.endswith('clean') else 'plain_exclusion']
        n=lambda t:int(np.sum(t))
        report[k]=dict(hits=n(r==labels),misses=n(r!=labels),decoy=n(r==b),
            recovered=n((r==labels)&(reference!=labels)),lost=n((r!=labels)&(reference==labels)))
    for tag,key in [('word',lambda w:w),('prefix',lambda w:w[:4])]:
        vocab={key(w) for t in train for w in tokens(t)}
        report[tag+'_overlap_count']=sum(any(key(w) in vocab for w in tokens(t)) for t in new)
    report['target_counts']=np.bincount(labels).tolist()
    report['decoy_counts']=np.bincount(b).tolist()
    report['fresh_digest']=digest(HERE/'independent.json')
    report['training_source']=digest(HERE/'clues.json')
    with (folder/'repair.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['item','target','decoy','description','extended',*pred])
        for i in range(len(new)):
            w.writerow([i+1,SCENES[labels[i]],SCENES[b[i]],new[i],altered[i],*[SCENES[p[i]] for p in pred.values()]])
    with (folder/'augmented-train.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['label','original','excluded','augmented'])
        for i,k in enumerate(a):w.writerow([SCENES[Y[NEW[i]]],train[i],SCENES[k],extra[i]])
    with (folder/'repair.json').open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    with (folder/'BGE-augmented.npz').open('xb') as f:np.savez(f,mean=mu,centroids=cent)
    print(report)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('model_dir',type=Path);p.add_argument('folder',type=Path)
    a=p.parse_args();experiment(a.model_dir,a.folder)
