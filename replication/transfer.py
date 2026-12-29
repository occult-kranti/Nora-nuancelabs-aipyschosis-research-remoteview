"""Measure generalization to new descriptions. No hidden scene labels are used in fitting."""
from pathlib import Path
import csv,json,itertools,hashlib,math,random,re,argparse
from collections import Counter
import numpy as np
from encode import HERE,corpus,raw,digest

SCENES=raw(HERE.parent/'models'/'run'/'summary.json')['scenes']
NAMES=['BGE','FLAN','Smol','TFIDF']
SETS=['old100','new100','old200','mixed200']
ROWS=corpus()
STR=[r[2] for r in ROWS]
Y=np.asarray([r[1] for r in ROWS])
OLD=np.arange(200); NEW=np.arange(200,300); DEV=np.arange(300,320); TEST=np.arange(320,360)
STOP=set((HERE/'stopwords.txt').read_text().split())
def tokens(t):
    return [w for w in re.findall('[a-z]+',t.lower()) if w not in STOP]
def choose(seed):
    r=random.Random(seed)
    return np.array(sum([r.sample(range(k,k+40),20)for k in range(0,200,40)],[]))
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
def vectors(name,train,mat):
    if name!='TFIDF':return mat
    from sklearn.feature_extraction.text import TfidfVectorizer
    blocks=[]
    for analyzer,n in [('word',(1,1)),('char_wb',(3,5))]:
        m=TfidfVectorizer(analyzer=analyzer,ngram_range=n,lowercase=True)
        m.fit([STR[i] for i in train])
        blocks.append(m.transform(STR).toarray())
    return unit(np.hstack(blocks))
def fit(matrix,inds,classes):
    mean=matrix[inds].mean(axis=0)
    u=unit(matrix-mean)
    center=unit(np.stack([u[inds[classes==k]].mean(axis=0) for k in range(5)]))
    return mean,center,u@center.T
def paired(old,new):
    a=int(np.sum(old&~new));b=int(np.sum(new&~old))
    p=min(1,2*sum(math.comb(a+b,j) for j in range(min(a,b)+1))/2**(a+b))
    return dict(old_only=a,new_only=b,both=int(np.sum(old&new)),neither=int(np.sum(~old&~new)),training_p=p)
def labels_match():
    other=raw(HERE.parent/'models'/'run'/'controls.json')
    add=[x['cue'] for x in other]+STR[300:320]+raw(HERE/'clues.json')['neutral']
    def prefixes(texts):return {w[:4] for s in texts for w in tokens(s)}
    roots=prefixes(STR[:300]+SCENES)
    overlap=[sorted(roots & prefixes([STR[i]])) for i in TEST]
    extra=[sorted(prefixes(add)&prefixes([STR[i]])) for i in TEST]
    assert not any(overlap),'Unexpected content-word overlap with training data or menu'
    return {'primary_prefix_matches':sum(map(bool,overlap)),
            'auxiliary_prefix_matches':sum(map(bool,extra)),
            'auxiliary_stems':sorted({s for row in extra for s in row}),
            'test_words':dict(Counter(len(STR[i].split()) for i in TEST))}
def lexical():
    lookup={}
    for label,text in [(Y[i],STR[i]) for i in range(300)]+list(enumerate(SCENES)):
        for w in tokens(text):lookup.setdefault(w[:4],set()).add(label)
    possible=[set().union(*(lookup.get(w[:4],set()) for w in tokens(STR[i]))) or set(range(5)) for i in TEST]
    return math.fsum(float(Y[i] in v)/len(v) for i,v in zip(TEST,possible))
def main(features,out):
    out.mkdir(exist_ok=True,parents=True)
    cv={'scores':{},'dev_scores':{},'resample':{},'input_hashes':{},'prefix_audit':labels_match(),
        'lookup_expected_hits':lexical(),'test_n':40,'dev_n':20,'classes':SCENES}
    sets=[choose(9317),NEW,OLD,np.r_[choose(9317),NEW]]
    table=[];comparison=[]
    for name in NAMES:
        mat=None
        if name!='TFIDF':
            path=features/(name+'.npy')
            x=np.load(path,allow_pickle=False)
            assert x.shape[0]==len(Y) and np.isfinite(x).all()
            mat=unit(x.astype(np.float64))
            cv['input_hashes'][name]=digest(path)
        cv['scores'][name]={};cv['dev_scores'][name]={}
        for tag,train in zip(SETS,sets):
            matrix=vectors(name,train,mat)
            mean,cent,sim=fit(matrix,train,Y[train])
            pred=sim.argmax(axis=1)
            cv['scores'][name][tag]=int((pred[TEST]==Y[TEST]).sum())
            cv['dev_scores'][name][tag]=int((pred[DEV]==Y[DEV]).sum())
            if name=='BGE' and tag in ['old100','new100']:
                comparison.append(pred[TEST]==Y[TEST])
            if name!='TFIDF' and tag=='new100':
                with (out/(name+'-centroids.npz')).open('xb') as f:
                    np.savez(f,mean=mean,centroids=cent)
            for i in [*DEV,*TEST]:
                hit=Y[i]==pred[i]
                table.append([name,tag,ROWS[i][0],i,STR[i],SCENES[Y[i]],SCENES[pred[i]],'Hit' if hit else 'Miss',
                              *[round(v,8) for v in sim[i]]])
        alt=[]
        for seed in range(100,132):
            take=choose(seed)
            _,_,s=fit(vectors(name,take,mat),take,Y[take])
            alt.append(int((s[TEST].argmax(axis=1)==Y[TEST]).sum()))
        cv['resample'][name]=dict(min=min(alt),median=float(np.median(alt)),max=max(alt),old100_hits=alt)
        if name=='BGE':
            # Identical training words and class counts. Only their pairing changes.
            rng=np.random.default_rng(54619)
            hits=[]
            u=unit(mat-mat[NEW].mean(axis=0))
            for _ in range(999):
                y=rng.permutation(Y[NEW])
                ctr=unit(np.stack([u[NEW[y==k]].mean(axis=0) for k in range(5)]))
                hits.append(int(np.sum((u[TEST]@ctr.T).argmax(1)==Y[TEST])))
            cv['label_shuffle']=dict(seed=54619,n=len(hits),mean=float(np.mean(hits)),max=max(hits),
                at_least_observed=sum(v>=cv['scores'][name]['new100'] for v in hits),histogram=dict(sorted(Counter(hits).items())))
    cv.update(paired(*comparison))
    with (out/'transfer-results.csv').open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['encoder','data','split','id','cue','target','chosen','result',*SCENES])
        w.writerows(table)
    with (out/'language.json').open('x') as f:json.dump(cv,f,indent=2,allow_nan=False);f.write('\n')
def combine(out):
    cv=raw(out/'language.json');p=raw(out/'blind-summary.json')['p'];q=cv['training_p']
    lower=min(1.,2*min(p,q));upper=max(lower,max(p,q))
    cv['blind_holm'],cv['training_holm']=(lower,upper) if p<=q else (upper,lower)
    cv['blind_p']=p
    with (out/'transfer.json').open('x') as f:json.dump(cv,f,indent=2,allow_nan=False);f.write('\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('--features',type=Path,help='Fit and evaluate. Without this, combine the two completed tests.')
    a=p.parse_args()
    if a.features:main(a.features,a.out)
    else:combine(a.out)
