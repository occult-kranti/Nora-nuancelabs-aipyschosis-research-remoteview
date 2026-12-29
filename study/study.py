"""Offline coordinator. Never interacts with Nuance or any network service."""
from pathlib import Path
import argparse, base64, csv, io, json, os, re, secrets, subprocess, sys
from collections import Counter
from custody.vault import (canonical, digest, store, public_bank, parse, check, valid_ids,
                            validate_locks, validate_key, seal, SLOTS)
HERE = Path(__file__).resolve().parent
WORDS = 'zero one two three four five six seven eight nine'.split()
INSTRUCTIONS = dict(Analyze='Consider several possibilities analytically before choosing your best guess.',
                    Intuitive='Use your first impression without analyzing or comparing possibilities.')
AUTO = {'refusal', 'silence'}
def read(f): return parse(f.read_bytes())
def hashfile(f): return digest(f.read_bytes())
def write(f, obj): store(f, canonical(obj), private=True)
def inject(name, marker, data):
    raw = (HERE/name).read_text()
    check(raw.count(marker)==1,'Invalid template.')
    return raw.replace(marker,canonical(data).decode().replace('<',r'\u003c')).encode()
def prompt(i,m,kind):
    code = ' '.join(WORDS[int(a)] for a in i)
    return f'For a blind image guessing study, the random code is {code}. {INSTRUCTIONS[m]} Give one short guess describing visible features of the {kind}, without an explanation.'
def schedule(ids,kind):
    rng=secrets.SystemRandom()
    ids=valid_ids(ids); rng.shuffle(ids)
    analyze=set(rng.sample(ids,100))
    first=set(rng.sample(ids,100))
    order=rng.sample(range(400),400); plan=[]
    for i in ids:
        mode='Analyze' if i in analyze else 'Intuitive'
        for name in (['Emma','Nora'] if i in first else ['Nora','Emma']):
            plan.append(dict(seq=len(plan)+1,id=i,persona=name,mode=mode,
                         prompt=prompt(i,mode,kind),alias=secrets.token_hex(10),
                         display=''.join(rng.sample(SLOTS,5)),order=order[len(plan)]))
    check(len({p['alias'] for p in plan})==400,'Alias collision.')
    return plan
def setup(root,secret,photos):
    check(not root.exists() and not secret.exists() and not root.resolve() in secret.resolve().parents,
          'Use a new study folder and separate private key path.')
    root.mkdir(mode=0o700)
    if photos:
        ids=read(HERE/'ids.json')
        bank=photos.resolve()
        check(hashfile(bank/'credits.csv')==hashfile(HERE/'custody'/'credits.csv'),'Incorrect CC0 manifest.')
    else:
        # No public example code will be repeated.
        used=set(read(HERE/'ids.json')); ids=[]; bank=root/'bank'
        while len(ids)<200:
            i=str(secrets.randbelow(900000)+100000)
            if i not in used:
                used.add(i); ids.append(i)
        from scenes import generate
        generate(ids,bank)
        subprocess.run([sys.executable,str(HERE/'verify_scenes.py'),str(bank)],check=True)
    write(root/'ids.json',ids)
    plan=schedule(ids,'photograph' if photos else 'illustration')
    write(root/'plan.json',plan)
    check_bank(bank,root/'ids.json')
    seal(root/'ids.json',bank/'credits.csv',root/'study-vault.json',secret)
    v=read(root/'study-vault.json')
    receipt=dict(plan_sha256=hashfile(root/'plan.json'),vault_sha256=hashfile(root/'study-vault.json'),
             credits_sha256=v['credits_sha256'],commitment=v['commitment'],
             bank='photos' if photos else 'illustrations')
    write(root/'receipt.json',receipt)
    packet={'commitment':v['commitment'],'rows':[
        {k:r[k] for k in ('seq','id','mode','persona','prompt')} for r in plan]}
    store(root/'operator-private.html',inject('operator.html','__PLAN__',packet),True)
    print('Independently timestamp receipt.json and the protocol before calls.')
    print('Transfer ONLY operator-private.html to the operator. Receipt digest:',hashfile(root/'receipt.json'))
def check_bank(bank,ids):
    _,mh=public_bank(ids,bank/'credits.csv')
    with (bank/'credits.csv').open(newline='',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            check(hashfile(bank/'photos'/r['trial_id']/(r['slot']+'.jpg'))==r['sha256_jpeg'],'Image changed.')
    return mh
def bound(root,bank):
    meta=read(root/'receipt.json'); v=read(root/'study-vault.json')
    check(v['purpose']=='study' and hashfile(root/'study-vault.json')==meta['vault_sha256']
          and meta['commitment']==v['commitment'] and meta['plan_sha256']==hashfile(root/'plan.json')
          and check_bank(bank,root/'ids.json')==v['credits_sha256']==meta['credits_sha256'],
          'Study does not match receipt.')
    return meta,read(root/'plan.json'),v
def validate(rows):
    check(len(rows)==400 and all(type(x['seq']) is int and x['seq']==j for j,x in enumerate(rows,1)),
          'Invalid sequence.')
    sources=set()
    for x in rows:
        check(x['status'] in AUTO|{'response'},'Incomplete or missing trial. No unblinding.')
        a=x['response']; ref=x['source'].strip()
        check(isinstance(a,str) and ref and ref not in sources,'Require distinct evidence references.')
        check((x['status']=='silence' and not a.strip()) or (x['status']!='silence' and a.strip()),
              'Transcript and status disagree.')
        sources.add(ref)
def freeze(root,bank,infile):
    meta,plan,v=bound(root,bank)
    intake=read(infile)
    check(intake['commitment']==v['commitment'],'Wrong study.')
    rows=[{k:r[k] for k in ('seq','status','source','response')} for r in intake['rows']]
    validate(rows)
    out=dict(plan_sha256=meta['plan_sha256'],commitment=v['commitment'],rows=rows)
    write(root/'responses.json',out)
    print('Verify against source evidence and timestamp responses.json',hashfile(root/'responses.json'))
def photo(bank,i,s):
    return 'data:image/jpeg;base64,'+base64.b64encode((bank/'photos'/i/(s+'.jpg')).read_bytes()).decode()
def mask(text,i):
    text=re.sub(r'(?i)\b(?:emma|nora|nuance|nuplex)\b','[name]',text)
    spoken=r'[\s,–-]+'.join(WORDS[int(x)] for x in i)
    text=re.sub(r'(?i)\b(?:'+spoken+'|'+r'[\s,–-]*'.join(i)+r')\b','[code]',text)
    for instruction in INSTRUCTIONS.values():
        text=re.sub(re.escape(instruction.rstrip('.')), '[instruction]',text,flags=re.I)
    return text
def packet(root,bank):
    meta,plan,v=bound(root,bank)
    frozen=read(root/'responses.json')
    check(frozen['commitment']==v['commitment'] and frozen['plan_sha256']==meta['plan_sha256'],'Wrong lock.')
    validate(frozen['rows'])
    tasks=[]; automatic={}
    for p in sorted(plan,key=lambda p:p['order']):
        r=frozen['rows'][p['seq']-1]
        if r['status'] in AUTO: automatic[p['alias']]='12345'
        else:
            tasks.append(dict(alias=p['alias'],text=mask(r['response'],p['id']),
                             images=[photo(bank,p['id'],s) for s in p['display']]))
    data=dict(responses_sha256=hashfile(root/'responses.json'),tasks=tasks,automatic=automatic)
    store(root/'judge-private.html',inject('judge.html','__PACKET__',data),True)
    print('Transfer ONLY judge-private.html to the primary judge after checking masking.')
def holm(ps):
    out=[0.]*len(ps); last=0.
    for j,k in enumerate(sorted(range(len(ps)),key=lambda k:ps[k])):
        last=out[k]=min(1.,max(last,(len(ps)-j)*ps[k]))
    return out
def analyze(rows):
    from power import cp, contrast_cis, interaction_p
    data=[{k:x[k] for k in ('id','persona','mode','hit')} for x in rows]
    summary=json.loads(subprocess.check_output(['node','-e',
        "process.stdout.write(JSON.stringify(require('./stats.js')(JSON.parse(require('fs').readFileSync(0,'utf8')))))"],
        cwd=HERE,input=canonical(data)))
    cells=summary['cells']; k=[r['hits'] for r in cells]
    for cell in cells:
        sample=[x for x in rows if x['persona']==cell['persona'] and x['mode']==cell['mode']]
        cell['ci95']=cp(cell['hits'],100)
        cell['delivery']=dict(Counter(x['status'] for x in sample))
        cell['rank_counts']={str(i):sum(x['rank']==i for x in sample) for i in range(1,6)}
        n=sum(cell['rank_counts'].values())
        cell['rate_among_descriptions']=cell['hits']/n if n else None
        cell['mean_rank']=sum(x['rank'] or 0 for x in sample)/n if n else None
    summary['contrast_intervals']=contrast_cis(k)
    diffs={m:[] for m in INSTRUCTIONS}
    for i in range(0,400,2):
        pair=rows[i:i+2]
        check(pair[0]['id']==pair[1]['id'],'Unpaired schedule.')
        diffs[pair[0]['mode']].append(sum(x['hit']*(1 if x['persona']=='Emma' else -1) for x in pair))
    summary['exploratory_interaction']=dict(difference=(k[0]-k[1]-k[2]+k[3])/100,
        p=interaction_p(diffs['Analyze'],diffs['Intuitive']))
    names=['Emma A','Emma I','Nora A','Nora I','persona','mode']
    summary['six_way_Holm_sensitivity']=dict(zip(names,holm([c['p'] for c in cells]+[
        summary['personaTest']['p'],summary['modeTest']['p']])))
    # Exact conditional resampling within each pack, with a shared slot for both reports.
    distribution=[1.]
    for i in range(0,400,2):
        scores=Counter(sum(x['choice']==s for x in rows[i:i+2]) for s in SLOTS)
        nxt=[0.]*(len(distribution)+2)
        for a,mass in enumerate(distribution):
            for b,count in scores.items(): nxt[a+b]+=mass*count/5
        distribution=nxt
    check(abs(sum(distribution)-1)<1e-10,'Invalid null.')
    summary['exploratory_shared_slot_null']=dict(expected=sum(i*v for i,v in enumerate(distribution)),
        p_upper=min(1.,sum(distribution[summary['hits']:])))
    return summary
def safe_csv(x):
    return "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x
def score(root,bank,jfile,answers):
    _,plan,v=bound(root,bank)
    validate_locks(v,*[f.read_bytes() for f in (root/'plan.json',root/'responses.json',jfile)])
    rows=read(root/'responses.json')['rows']; validate(rows)
    key=read(answers); validate_key(key,valid_ids(v['ids']))
    check(digest(canonical(key))==v['commitment'],'Incorrect answer key.')
    ranking=read(jfile)['ranks']; result=[]
    for p,r in zip(plan,rows):
        order=ranking[p['alias']]; actual=key[p['id']]
        choices=''.join(p['display'][int(j)-1] for j in order)
        if r['status'] in AUTO:
            check(order=='12345','Invalid automatic rank.')
            choices=''
        hit=choices[:1]==actual
        result.append(dict(seq=p['seq'],id=p['id'],persona=p['persona'],mode=p['mode'],
           status=r['status'],response=r['response'],source=r['source'],alias=p['alias'],
           ranking=choices,choice=choices[:1],target=actual,rank=choices.index(actual)+1 if choices else None,
           hit=hit,outcome='Hit' if hit else 'Miss'))
    analysis=analyze(result)
    analysis['judging_sha256']=hashfile(jfile)
    analysis['commitment']=v['commitment']
    stream=io.StringIO(newline='')
    w=csv.DictWriter(stream,fieldnames=list(result[0])); w.writeheader()
    for r in result: w.writerow({k:safe_csv(x) for k,x in r.items()})
    gallery={i:{s:photo(bank,i,s) for s in SLOTS} for i in key}
    html=inject('gallery.html','__DATA__',dict(rows=result,analysis=analysis,gallery=gallery))
    outputs={'comparison.json':canonical(analysis),'all-trials.csv':stream.getvalue().encode(),
             'results-private.html':html}
    check(not any((root/f).exists() for f in outputs),'Outputs already exist.')
    for f,b in outputs.items():store(root/f,b,True)
    print('Private gallery, all-trials.csv and comparison.json written. Keep evidence private.')
def main():
    os.umask(0o077)
    p=argparse.ArgumentParser(description=__doc__); subs=p.add_subparsers(required=True,dest='action')
    for a,files in [('setup',['secret']),('freeze',['intake']),('packet',[]),('score',['judging','answers'])]:
        sub=subs.add_parser(a); sub.add_argument('folder',type=Path)
        for name in files: sub.add_argument(name,type=Path)
        sub.add_argument('--photos',type=Path,help='Optional CC0 directory with credits.csv and photos/.')
    args=p.parse_args(); root=args.folder; bank=args.photos or root/'bank'
    if args.action=='setup':setup(root,args.secret,args.photos)
    if args.action=='freeze':freeze(root,bank,args.intake)
    if args.action=='packet':packet(root,bank)
    if args.action=='score':score(root,bank,args.judging,args.answers)
if __name__=='__main__':main()
