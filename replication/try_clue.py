"""Apply the three fitted heads locally, without an answer, a parser or a decoy label."""
from pathlib import Path
import argparse,json
import numpy as np
from projection import embed
from transfer import SCENES,HERE,unit

def predict(x,folder):
    result={}
    for method,filename in [('plain','BGE-centroids'),('augmented','BGE-augmented'),('projected','BGE-projected')]:
        with np.load(folder/(filename+'.npz'),allow_pickle=False) as f:
            z=x
            if 'basis' in f:
                v=f['basis']
                z=unit(x-(x@v.T)@v)
            scores=unit(z-f['mean'])@f['centroids'].T
            result[method]=[SCENES[i] for i in scores.argmax(1)]
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model_dir',type=Path)
    p.add_argument('clue',nargs='+')
    p.add_argument('--heads',type=Path,default=HERE/'run')
    a=p.parse_args()
    if any(len(s)>220 or not s.strip() for s in a.clue):
        p.error('Each clue must contain text and be at most 220 characters.')
    print(json.dumps(predict(embed(a.clue,a.model_dir),a.heads),indent=2))
