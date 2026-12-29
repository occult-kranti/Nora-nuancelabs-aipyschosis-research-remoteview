"""Generate a synthetic run. Only this script and the scoring step read the answer key."""
from pathlib import Path
import json,random,hashlib,secrets,argparse
SCENES=['desert dunes','glacier valley','erupting volcano','city at night','forest waterfall']
CUES=[
 (['sandy','dry','windy','golden','sunbaked','gritty','arid','hot'],['ridges','sand','ripples','horizon','slopes']),
 (['icy','frozen','cold','glassy','blue','snowy','jagged','pale'],['cliffs','ice','cracks','peaks','snow']),
 (['fiery','glowing','burning','red','molten','smoky','blackened','scorching'],['lava','ash','crater','smoke','cinders']),
 (['urban','neon','lit','crowded','bright','busy','nocturnal','electric'],['traffic','windows','towers','streets','skyline']),
 (['green','wet','mossy','flowing','roaring','lush','misty','damp'],['stream','spray','cascade','foliage','water'])]
NEW=[['windblown sand','dry dunes','ochre desert','sand hills','rippling ochre sand'],
 ['cracked glacier','a blue ice wall','a frozen valley','snowbound mountains','an icy ravine'],
 ['river of lava','smoking mountain','volcanic ash plume','a cone spewing fire','erupting crater'],
 ['skyline after sunset','a neon metropolis','lit skyscrapers','streets at midnight','office tower lights'],
 ['water over rocks','a woodland cascade','falling water','a curtain of spray','a forest stream']]
MODES=['Analytical','Intuitive']
FAMILIES=['flan','smol']
def save(path,data):
    with path.open('x',encoding='utf8',newline='\n') as f:json.dump(data,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
def read(path):return json.loads(path.read_text(encoding='utf8'))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def prepare(d):
    d.mkdir(exist_ok=False,parents=True)
    rnd=random.Random(47021)
    codes=rnd.sample(range(100000,1000000),450)
    train=[]
    for y,(adjs,nouns) in enumerate(CUES):
        for i,clue in enumerate([a+' '+b for a in adjs for b in nouns]+['none']*10):
            train.append(dict(code=codes.pop(),mode=MODES[i%2],cue=clue,label=y))
    rnd.shuffle(train)
    save(d/'training.json',train)
    r=secrets.SystemRandom()
    modes=MODES*100
    r.shuffle(modes)
    rows=[dict(code=c,mode=m,cue='none') for c,m in zip(codes,modes)]
    save(d/'blind.json',rows)
    key=[]
    for row in rows:
        y=r.randrange(5)
        key.append(dict(code=row['code'],target=y,wrong=(y+r.randrange(1,5))%5,variant=r.randrange(5)))
    save(d/'key.json',key)
    save(d/'commitment.json',{k:digest(d/k) for k in ('training.json','blind.json','key.json')})
def verify(d,receipt):
    for name,h in read(d/receipt).items():
        if digest(d/name)!=h:raise ValueError('Changed file: '+name)
def controls(d):
    verify(d,'commitment.json')
    blind=read(d/'blind.json')
    for f in FAMILIES:
        pred=read(d/(f+'-blind.json'))
        assert len(pred)==200 and all(p['code']==r['code'] for p,r in zip(pred,blind))
    save(d/'blind-lock.json',{f+'-blind.json':digest(d/(f+'-blind.json')) for f in FAMILIES})
    key=read(d/'key.json')
    save(d/'controls.json',[dict(r,cue=NEW[k[j]][k['variant']]) for j in ('target','wrong') for r,k in zip(blind,key)])
def lock(d):
    verify(d,'commitment.json');verify(d,'blind-lock.json')
    save(d/'control-lock.json',{k:digest(d/k) for k in ['controls.json']+[f+'-controls.json' for f in FAMILIES]})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('step',choices=['prepare','controls','lock']);p.add_argument('directory',type=Path)
    a=p.parse_args()
    {'prepare':prepare,'controls':controls,'lock':lock}[a.step](a.directory)
