"""Share or reassemble frozen synthetic representations. No model, network or pickle."""
from pathlib import Path
import argparse,numpy as np
from encode import HERE,raw,corpus,digest
import json,hashlib
def run(which,folder):
    cache=HERE/'features'
    ident=hashlib.sha256(json.dumps(corpus(),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    if which=='restore':
        manifest=raw(cache/'index.json')
        if manifest['input']!=ident:raise ValueError('The input corpus has changed')
        folder.mkdir(exist_ok=False,parents=True)
    else:
        cache.mkdir(exist_ok=False,parents=True)
        manifest={'input':ident,'shards':{},'features':{}}
    for name,width in [('FLAN',512),('Smol',576),('BGE',768)]:
        rawpath=folder/(name+'.npy')
        if which=='export':
            a=np.load(rawpath,allow_pickle=False)
            assert a.shape==(360,width) and a.dtype==np.float32
            manifest['features'][name]=digest(rawpath)
        restored=[]
        for i in range(3):
            p=cache/f'{name}-{i}.npz'
            if which=='export':
                np.savez_compressed(p,x=a[i*120:(i+1)*120])
                manifest['shards'][p.name]=digest(p)
            else:
                if digest(p)!=manifest['shards'][p.name]:raise ValueError('Changed file '+str(p))
                with np.load(p,allow_pickle=False) as f:
                    x=f['x']
                    assert x.shape==(120,width) and x.dtype==np.float32 and np.isfinite(x).all()
                    restored.append(x)
        if which=='restore':
            np.save(rawpath,np.vstack(restored),allow_pickle=False)
            if digest(rawpath)!=manifest['features'][name]:raise ValueError('Bad restored array')
        print(which,name,360,width)
    if which=='export':(cache/'index.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['restore','export']);p.add_argument('directory',type=Path)
    a=p.parse_args();run(a.mode,a.directory)
