"""Exploratory BGE negation intervention. Run after transfer.py on a local model."""
import os
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
from pathlib import Path
import argparse, csv, json
import numpy as np
from transfer import HERE, STR, Y, TEST, unit, SCENES, raw, digest

def experiment(root,folder):
    import torch
    from transformers import AutoTokenizer,AutoModel
    torch.set_num_threads(1)
    src=root/'bge-base-en-v1.5'
    assert all(digest(src/f)==h for f,h in raw(HERE/'bge-files.json').items())
    tok=AutoTokenizer.from_pretrained(src,local_files_only=True)
    model=AutoModel.from_pretrained(src,local_files_only=True,use_safetensors=True,torch_dtype=torch.float32).eval()
    with np.load(folder/'BGE-centroids.npz',allow_pickle=False) as pack:
        mean=pack['mean'];weights=pack['centroids']
    names=['desert dunes','a glacier valley','an erupting volcano','a city at night','a forest waterfall']
    items=[];samples=[]
    for i in TEST:
        target=int(Y[i]);decoy=(target+1+int(i)%4)%5
        samples.append((i,target,decoy))
        items.extend([STR[i]+suffix for suffix in ['',f' The picture does show {names[decoy]}.',f' The picture does not show {names[decoy]}.']])
    reps=[]
    with torch.inference_mode():
        for a in range(0,len(items),12):
            inp=tok(items[a:a+12],padding=True,return_tensors='pt',return_token_type_ids=False)
            h=model(**inp).last_hidden_state[:,0]
            reps.append(h.numpy().copy())
    x=unit(np.vstack(reps).astype(float))
    preds=(unit(x-mean)@weights.T).argmax(1).reshape(len(TEST),3)
    with (folder/'transfer-results.csv').open() as f:
        before=[r['chosen'] for r in csv.DictReader(f) if r['encoder']=='BGE' and r['data']=='new100' and r['split']=='test']
    assert [SCENES[j]for j in preds[:,0]]==before,'Original classifications changed with new batch shape'
    y=Y[TEST];z=np.array([s[-1] for s in samples])
    b,a,n=preds.T
    count=lambda x:int(np.sum(x))
    report=dict(n=len(y),clean_hits=count(b==y),exclusion_hits=count(n==y),
        clean_named=count(b==z),affirmed_named=count(a==z),excluded_named=count(n==z),
        exclusion_lost_clean_hit=count((b==y)&(n!=y)),exclusion_changed_to_named=count((b!=z)&(n==z)),
        polarity_changed_choice=count(a!=n),affirmed_and_excluded_named=count((a==z)&(n==z)))
    with (folder/'stress.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['id','target','decoy','clean_text','affirmative_text','exclusion_text','clean','affirmative','exclusion'])
        for j,(i,label,wrong) in enumerate(samples):
            w.writerow([i,SCENES[label],SCENES[wrong],*items[3*j:3*j+3],*[SCENES[k] for k in preds[j]]])
    with (folder/'stress.json').open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(report)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('model_dir',type=Path);p.add_argument('folder',type=Path)
    a=p.parse_args();experiment(a.model_dir,a.folder)
