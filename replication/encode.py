"""Local frozen representations for the scene language experiment. No target key or model API."""
import os, json, hashlib, argparse
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
HERE=Path(__file__).resolve().parent
def raw(path):return json.loads(path.read_text(encoding='utf-8'))
def corpus():
    v1=raw(HERE.parent/'models'/'run'/'training.json')
    c=raw(HERE/'clues.json')
    # Retain within-class order exactly as it appears in the V1 release.
    src=[[r['cue'] for r in v1 if r['label']==i and r['cue']!='none'] for i in range(5)]
    assert [len(g) for g in src]==[40]*5
    rows=[(kind,label,t) for kind,gs in [('old',src),('new',c['train']),('dev',c['dev']),('test',c['test'])]
          for label,group in enumerate(gs) for t in group]
    assert len(rows)==360 and len(set(s.lower() for _,_,s in rows))==360
    return rows
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def encode(name,folder,out):
    import numpy as np
    import torch
    from transformers import AutoTokenizer,AutoModel, T5EncoderModel
    torch.set_num_threads(1)
    torch.manual_seed(43)
    repo={'Smol':'SmolLM2-135M-Instruct','FLAN':'flan-t5-small','BGE':'bge-base-en-v1.5'}[name]
    src=folder/repo
    manifest=raw(HERE/'bge-files.json') if name=='BGE' else raw(HERE.parent/'models'/'sources.json')[repo]
    for filename,h in manifest.items():
        if digest(src/filename)!=h:raise ValueError('Unexpected bytes '+filename)
    tok=AutoTokenizer.from_pretrained(src,local_files_only=True,trust_remote_code=False)
    cls=T5EncoderModel if name=='FLAN' else AutoModel
    model=cls.from_pretrained(src,torch_dtype=torch.float32,use_safetensors=True,local_files_only=True,trust_remote_code=False).eval()
    rows=corpus()
    vec=[]
    for i in range(0,len(rows),16):
        texts=[s for _,_,s in rows[i:i+16]]
        inp=tok(texts,padding=True,return_tensors='pt',return_token_type_ids=False)
        with torch.inference_mode():
            h=model(**inp).last_hidden_state
            mask=inp.attention_mask.unsqueeze(-1)
            pooled=h[:,0] if name=='BGE' else (h*mask).sum(1)/mask.sum(1)
            vec.append(pooled.numpy().copy())
        if i%80==0:print(name,i,'of',len(rows),flush=True)
    a=np.concatenate(vec)
    assert a.shape[0]==360 and np.isfinite(a).all()
    out.mkdir(exist_ok=True,parents=True)
    with (out/(name+'.npy')).open('xb') as f:np.save(f,a,allow_pickle=False)
    print(name,'complete',a.shape,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name',choices=['BGE','FLAN','Smol']);p.add_argument('model_root',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();encode(a.name,a.model_root,a.out)
