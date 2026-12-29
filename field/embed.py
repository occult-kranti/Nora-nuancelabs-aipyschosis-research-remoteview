"""Encode redacted text only. No model API, target field, project title, or site access."""
import argparse,os,sys,json
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
from extract import HERE,corpus
from sources import digest
def encode(name,inputs,root,out,extractor=corpus):
    import torch
    import numpy as np
    from transformers import AutoTokenizer,AutoModel
    torch.set_num_threads(2);torch.manual_seed(18361)
    repo={'BGE':'bge-base-en-v1.5','Smol':'SmolLM2-135M-Instruct'}[name]
    weights=root/repo
    manifest=json.loads((HERE.parent/'replication/bge-files.json').read_text()) if name=='BGE' else json.loads((HERE.parent/'models/sources.json').read_text())[repo]
    for k,h in manifest.items():
        if digest((weights/k).read_bytes())!=h:raise ValueError('Checkpoint mismatch '+k)
    tokenizer=AutoTokenizer.from_pretrained(weights,local_files_only=True,trust_remote_code=False)
    model=AutoModel.from_pretrained(weights,torch_dtype=torch.float32,use_safetensors=True,local_files_only=True,trust_remote_code=False).eval()
    texts,audit=extractor(inputs)
    out.mkdir(exist_ok=True,parents=True)
    audit_file=out/'manifest.json'
    if audit_file.exists():assert json.loads(audit_file.read_text())==json.loads(json.dumps(audit))
    else:audit_file.write_text(json.dumps(audit,indent=2)+'\n')
    batches=[]
    with torch.inference_mode():
        for i in range(0,len(texts),12):
            inp=tokenizer(texts[i:i+12],padding=True,return_tensors='pt',return_token_type_ids=False)
            hidden=model(**inp).last_hidden_state
            mask=inp.attention_mask.unsqueeze(-1)
            vectors=hidden[:,0] if name=='BGE' else (hidden*mask).sum(1)/mask.sum(1)
            batches.append(vectors.numpy().copy())
            if i%60==0:print(name,i,'of',len(texts),flush=True)
    with (out/(name+'.npy')).open('xb') as f:np.save(f,np.concatenate(batches),allow_pickle=False)
    print(name,'done',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name',choices=['BGE','Smol']);p.add_argument('inputs',type=Path);p.add_argument('root',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();encode(a.name,a.inputs,a.root,a.out)
