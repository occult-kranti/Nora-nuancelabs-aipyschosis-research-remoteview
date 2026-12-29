import random, json, pathlib, csv, hashlib
root=pathlib.Path(__file__).parent
ids=json.loads((root/'ids.json').read_text())
assert len(set(ids))==len(ids)==200 and all(i.isdecimal() and len(i)==6 for i in ids)
P=root/'plan.json'
if P.exists(): raise RuntimeError('The operator schedule is already locked.')
rng=random.SystemRandom()
modes=set(rng.sample(ids,100))
emma=set(rng.sample(ids,100))
rng.shuffle(ids)
def wording(i,m):
 s=' '.join('zero one two three four five six seven eight nine'.split()[int(a)] for a in i)
 cond='Consider several possibilities analytically before choosing your best guess.' if m=='Analyze' else 'Use your first impression without analyzing or comparing possibilities.'
 return f'For a blind photo guessing study, the random code is {s}. {cond} Give one short guess describing visible features of the photograph, without an explanation.'
judgeOrd=list(range(400));rng.shuffle(judgeOrd)
def label():
 return ''.join(rng.choice('ACDEFGHJKLMNPRSTUVWXYZ23456789') for _ in range(10))
rows=[]
for i in ids:
 for name in (['Emma','Nora'] if i in emma else ['Nora','Emma']):
  mode='Analyze' if i in modes else 'Intuitive'
  j=len(rows)
  rows.append({'seq':j+1,'id':i,'persona':name,'mode':mode,'prompt':wording(i,mode),'alias':label(),'display':''.join(rng.sample('ABCDE',5)),'order':judgeOrd[j]})
assert len({r['alias'] for r in rows})==400
P.write_text(json.dumps(rows,separators=(',',':')))
keys=['seq','id','persona','mode','prompt','delivery','source_reference','response','hit','miss','outcome']
with open(root/'Trial-register.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore')
 w.writeheader()
 for r in rows:w.writerow(dict(r,delivery='Not delivered',outcome='Unrun'))
print('Study schedule',hashlib.sha256(P.read_bytes()).hexdigest())
print('First item',rows[0]['persona'],rows[0]['mode'],rows[0]['prompt'])
