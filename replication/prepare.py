"""Prepare the two arms. Keep the generated label file away from the prediction worker."""
from pathlib import Path
import json,hashlib,secrets,shutil,argparse
HERE=Path(__file__).resolve().parent
def dump(p,o):
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(o,f,separators=(',',':'));f.write('\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def perm(n,r):
    ans=[]
    for _ in range(n//5):
        base=r.sample(range(5),5)
        ans.extend(base[k:]+base[:k] for k in range(5))
    r.shuffle(ans)
    return ans
def prepare(d):
    r=secrets.SystemRandom()
    d.mkdir(exist_ok=False,parents=True)
    old={str(row['code']) for name in ['training','blind'] for row in read(HERE.parent/'models'/'run'/(name+'.json'))}
    def code():
        while True:
            q=str(100000+r.randrange(900000))
            if q not in old:old.add(q);return q
    rows=[dict(code=code(),mode=mode,order=o)for mode in ['Analytical','Intuitive'] for o in perm(100,r)]
    r.shuffle(rows)
    dump(d/'blind.json',rows)
    dump(d/'labels.json',[dict(code=row['code'],target=r.randrange(5)) for row in rows])
    for name in ('protocol.md','clues.json','stopwords.txt'):
        shutil.copyfile(HERE/name,d/name)
    source=read(d/'clues.json')
    cues=[(s,j)for j,group in enumerate(source['test'])for s in group]
    assert len(cues)==40 and len(source['neutral'])==8
    r.shuffle(cues)
    inputs=[];truth=[]
    for (s,j),order in zip(cues,perm(40,r)):
        k=code();shift=r.randrange(1,5)
        truth.append(dict(code=k,target=j))
        for view,menu in [('original',order),('rotated',order[shift:]+order[:shift])]:
            inputs.append(dict(code=k,cue=s,view=view,order=menu))
    for s in source['neutral']:
        k=code();order=r.sample(range(5),5)
        for v in range(5):inputs.append(dict(code=k,cue=s,view='neutral'+str(v),order=order[v:]+order[:v]))
    r.shuffle(inputs)
    dump(d/'challenge.json',inputs);dump(d/'challenge-labels.json',truth)
    dump(d/'commitment.json',{f.name:sha(f) for f in sorted(d.iterdir())})
def lock(d,part):
    file='qwen.jsonl' if part=='blind' else 'challenge.jsonl'
    rows=read(d/('blind.json' if part=='blind' else 'challenge.json'))
    record=[json.loads(x) for x in (d/file).read_text().splitlines()]
    assert len(rows)==len(record) and all(r['code']==a['code'] and r.get('view')==a.get('view') for r,a in zip(rows,record))
    dump(d/(part+'-lock.json'),{file:sha(d/file)})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('step',choices=('prepare','blind','challenge'));p.add_argument('dir',type=Path);a=p.parse_args()
    prepare(a.dir) if a.step=='prepare' else lock(a.dir,a.step)
