"""Frozen family representations + supervised ridge readout. No access to the held-out labels."""
import os
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse,time,json
from pathlib import Path
import numpy as np
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM,AutoModelForSeq2SeqLM
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from design import digest,read,save,SCENES,MODES
NAMES={'flan':'flan-t5-small','smol':'SmolLM2-135M-Instruct'}
WEIGHTS={'flan':'495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749',
         'smol':'5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c'}
LETTERS='ABCDE'
def prompt(r):
    assert r['mode'] in MODES
    m=('Compare possibilities analytically.' if r['mode']=='Analytical' else 'Use first impressions without analysis.')
    return ('Hidden scene '+str(r['code'])+'. '+m+' Sensory cue: '+r['cue']+
            '. Choose one letter. '+ ' '.join(a+'. '+s for a,s in zip(LETTERS,SCENES))+'\nAnswer:')

def study(family,step,folder,base,batch):
    tic=time.time()
    flan=family=='flan'
    src=base/NAMES[family]
    assert digest(src/'model.safetensors')==WEIGHTS[family]
    assert not (folder/f'{family}-{step}.json').exists()
    if step=='controls':assert (folder/'blind-lock.json').exists()
    tok=AutoTokenizer.from_pretrained(src,local_files_only=True,trust_remote_code=False)
    model=(AutoModelForSeq2SeqLM if flan else AutoModelForCausalLM).from_pretrained(
      src,torch_dtype=torch.float32,local_files_only=True,use_safetensors=True,trust_remote_code=False).eval()
    letters=[tok.encode(a,add_special_tokens=False) for a in LETTERS]
    assert all(len(x)==1 for x in letters)
    out_ids=[x[0] for x in letters]
    print(family,'parameters',sum(x.numel() for x in model.parameters()),'letter IDs',out_ids,flush=True)
    @torch.inference_mode()
    def encode(rows):
        vec=[]
        for i in range(0,len(rows),batch):
            sentences=[prompt(r) for r in rows[i:i+batch]]
            if not flan:
                sentences=[tok.apply_chat_template([{'role':'user','content':s}],add_generation_prompt=True,tokenize=False) for s in sentences]
            inputs=tok(sentences,add_special_tokens=flan,padding=True,return_tensors='pt',return_token_type_ids=False)
            if flan:
                result=model(**inputs,decoder_input_ids=torch.zeros((len(sentences),1),dtype=torch.long),
                             use_cache=False,output_hidden_states=True)
                z=result.decoder_hidden_states[-1][:,0]
            else:
                h=model.model(**inputs,use_cache=False).last_hidden_state
                z=h[torch.arange(len(sentences)),inputs.attention_mask.sum(dim=1)-1]
            vec.append(z.clone().numpy())
            if i%(batch*5)==0:print(family,i,'/',len(rows),'after',round(time.time()-tic,2),flush=True)
        return np.concatenate(vec)
    train=read(folder/'training.json')
    rows=read(folder/(step+'.json'))
    assert all(set(r)=={'code','mode','cue'} for r in rows)
    assert not ({r['code'] for r in train}&{r['code'] for r in rows})
    assert len(train)==250 and len(rows)==(200 if step=='blind' else 400)
    assert step!='blind' or all(r['cue']=='none' for r in rows)
    head=folder/(family+'-head.npz')
    if step=='blind':
        x=encode(train).astype(np.float64)
        scaler=StandardScaler().fit(x)
        clf=Ridge(alpha=10.,solver='cholesky').fit(scaler.transform(x),np.eye(5)[[r['label'] for r in train]])
        np.savez(head,mean=scaler.mean_,scale=scaler.scale_,weights=clf.coef_,offset=clf.intercept_)
    z=encode(rows)
    with np.load(head,allow_pickle=False) as a:
        scores=((z-a['mean'])/a['scale'])@a['weights'].T+a['offset']
    native=z@model.lm_head.weight.detach().numpy()[out_ids].T
    assert np.isfinite(scores).all() and np.isfinite(native).all()
    # Store top decisions and decision margins, not private reasoning.
    def margin(s):return round(float(np.diff(np.sort(s)[-2:])[0]),6)
    preds=[dict(code=r['code'],native=int(n.argmax()),trained=int(t.argmax()),
                native_gap=margin(n),trained_gap=margin(t)) for r,n,t in zip(rows,native,scores)]
    save(folder/f'{family}-{step}.json',preds)
    print(family,step,'finished',round(time.time()-tic,1),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('step',choices=('blind','controls'))
    p.add_argument('model_dir',type=Path);p.add_argument('directory',type=Path)
    p.add_argument('--family',choices=list(NAMES),nargs='+',default=list(NAMES))
    p.add_argument('--batch',type=int,default=12)
    a=p.parse_args()
    torch.set_num_threads(int(os.getenv('STUDY_THREADS','4')))
    torch.manual_seed(0)
    for family in a.family:study(family,a.step,a.directory,a.model_dir,a.batch)
