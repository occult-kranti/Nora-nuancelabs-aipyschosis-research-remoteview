"""Rebuild Qwen scores offline. Use --full to refit the cached language classifiers."""
import argparse,csv,hashlib,json,math,os,subprocess,sys,shutil,tempfile
from collections import Counter
from pathlib import Path
from blind_score import score as score_blind, check, SCENES
from challenge_score import score as score_challenge
from layout import check_scores
import sensitivity,format_score

HERE=Path(__file__).resolve().parent
R=HERE/'run'
V=HERE.parent/'models'/'run'
def raw(f):return json.loads(f.read_text(encoding='utf8'))
def table(f):
    with f.open(encoding='utf8',newline='') as stream:return list(csv.DictReader(stream))
def same(a,b):check(a.read_bytes()==b.read_bytes(),'Bytes differ for '+str(a))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_controls():
    # Recount decisions, without claiming to rerun the encoders.
    st=table(R/'stress.csv');ss=raw(R/'stress.json')
    check(len(st)==40 and len({r['id'] for r in st})==40,'Stress cases')
    check(Counter((r['target'],r['decoy']) for r in st)==Counter({(a,b):2 for a in SCENES for b in SCENES if a!=b}),'Stress pairs')
    for k,a,b in [('clean_hits','clean','target'),('exclusion_hits','exclusion','target'),('excluded_named','exclusion','decoy'),('affirmed_named','affirmative','decoy')]:
        check(ss[k]==sum(r[a]==r[b] for r in st),'Stress '+k)
    repair=table(R/'repair.csv');rs=raw(R/'repair.json')
    check(len(repair)==40 and rs['fresh_digest']==digest(HERE/'independent.json'),'Repair set')
    for k in list(repair[0])[5:]:
        check(rs[k]['hits']==sum(r[k]==r['target'] for r in repair) and rs[k]['decoy']==sum(r[k]==r['decoy'] for r in repair),'Repair '+k)
    gallery=table(R/'projection-results.csv');s=raw(R/'projection-summary.json')
    check(len(gallery)==250 and digest(HERE/'gallery.json')==s['gallery_digest'] and digest(R/'augmented-train.csv')==s['train_digest'],'Projection inputs')
    clean=gallery[::5];ext=[r for r in gallery if r['excluded']]
    check([r['text'] for r in clean]==sum(raw(HERE/'gallery.json'),[]),'Gallery order')
    for j,r in enumerate(clean):
        group=gallery[j*5:j*5+5]
        check({a['excluded'] for a in group}==({'',*SCENES}-{r['target']}) and r['excluded']==''
            and all(a['target']==SCENES[j//10] and a['group']==str(j+1) for a in group),'Group structure')
    for k in ['plain','augmented','projected']:
        check(s[k]['clean_hits']==sum(r[k]==r['target'] for r in clean)
            and s[k]['extension_hits']==sum(r[k]==r['target'] for r in ext)
            and s[k]['decoy_selected']==sum(r[k]==r['excluded'] for r in ext)
            and s[k]['all_four']==sum(all(r[k]==r['target'] for r in ext[i:i+4]) for i in range(0,200,4)),'Projection '+k)
    print('Stress, augmentation and projection trial counts agree.')

def full(base,d,blind):
    os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
    import numpy as np
    from scipy.stats import binomtest
    import transfer,cache
    for kind,n in [('old',40),('new',20),('dev',4),('test',8)]:
        check([y for tag,y,_ in transfer.ROWS if tag==kind]==[y for y in range(5) for _ in range(n)],'Class order '+kind)
    for seed in [9317,*range(100,132)]:
        check(list(np.bincount(transfer.Y[transfer.choose(seed)]))==[20]*5,'Unbalanced draw')
    vocab={w for s in transfer.STR[:300]+list(SCENES) for w in transfer.tokens(s)}
    check(not any(vocab.intersection(transfer.tokens(s)) for s in transfer.STR[320:]),'Unexpected full-word overlap')
    features=base/'features'
    cache.run('restore',features)
    transfer.main(features,d)
    transfer.combine(d)
    for f in ['transfer-results.csv','language.json','transfer.json']:same(d/f,R/f)
    for name in ['BGE','Smol','FLAN']:
        fn=name+'-centroids.npz'
        with np.load(d/fn,allow_pickle=False) as a,np.load(R/fn,allow_pickle=False) as b:
            check(all(np.allclose(a[k],b[k],rtol=0,atol=1e-12) for k in ['mean','centroids']),'Centroids '+name)
    cv=raw(d/'transfer.json')
    p=binomtest(blind['hits'],200,.2,alternative='greater').pvalue
    ci=binomtest(blind['hits'],200).proportion_ci(.95,method='exact')
    n=cv['old_only']+cv['new_only']
    q=binomtest(cv['new_only'],n,.5).pvalue if n else 1.
    check(math.isclose(p,cv['blind_p']) and math.isclose(q,cv['training_p'])
          and np.allclose(ci,blind['interval95'],rtol=0,atol=1e-9),'SciPy verification')
    print('Refit from cached features and all 960 language decisions agree. SciPy confirms both exact tests and the interval.')

def run(all_steps):
    check(__debug__,'Run without Python optimization')
    with tempfile.TemporaryDirectory() as folder:
        base=Path(folder);d=base/'replay';d.mkdir()
        for f in ['commitment.json','protocol.md','clues.json','stopwords.txt','blind-lock.json','challenge-lock.json']:same(HERE/f,R/f)
        for f in [*raw(R/'commitment.json'),'commitment.json','qwen.jsonl','blind-lock.json','challenge.jsonl','challenge-lock.json','layout.json','layout.jsonl','format.jsonl','format-lock.json']:
            check(Path(f).name==f and '/' not in f and '\\' not in f,'Invalid filename')
            shutil.copyfile(R/f,d/f)
        old={str(r['code']) for n in ['training','blind'] for r in raw(V/(n+'.json'))}
        blind_ids={r['code'] for r in raw(d/'blind.json')}
        cue_ids={r['code'] for r in raw(d/'challenge.json')}
        check(not old.intersection(blind_ids|cue_ids) and not blind_ids.intersection(cue_ids),'Code reuse')
        blind=score_blind(d);score_challenge(d);check_scores(d);sensitivity.run(d);format_score.run(d)
        for f in ['blind-summary.json','blind-results.csv','challenge-summary.json','challenge-results.csv','layout-summary.json','layout-results.csv','sensitivity.json','format-results.csv','format-summary.json']:same(d/f,R/f)
        check_controls()
        v1=json.loads(subprocess.check_output([sys.executable,'-B',str(HERE/'audit_v1.py')]))
        check(v1==raw(HERE/'v1-audit.json'),'V1 audit mismatch')
        print('Replayed V1 audit and all 450 Qwen decisions. Confirmed schedules and digests.')
        # Change one byte in a temporary copy, verify a rejection, then restore the copy.
        for f,scorer,outputs in [('labels.json',score_blind,'blind'),('challenge.jsonl',score_challenge,'challenge')]:
            path=d/f;clean=path.read_bytes()
            path.write_bytes(clean+b' ')
            for suff in ['-results.csv','-summary.json']:(d/(outputs+suff)).unlink()
            try:scorer(d)
            except ValueError as e:check('Changed input' in str(e),'Unexpected rejection')
            else:raise RuntimeError('Accepted modified '+f)
            path.write_bytes(clean);scorer(d)
        print('Both scorers rejected modified files.')
        if all_steps:full(base,d,blind)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--full',action='store_true')
    run(p.parse_args().full)
