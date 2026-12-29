"""Post-score blind diagnostics. Does not replace the fixed primary analysis."""
from collections import Counter
from pathlib import Path
import csv,json,argparse
from audit_v1 import conditional_tail,SCENES

def run(folder):
    with (folder/'blind-results.csv').open(newline='',encoding='utf8') as f:rows=list(csv.DictReader(f))
    assert len(rows)==200
    def describe(rows):
        guesses=Counter(r['letter'] for r in rows)
        targets=Counter(r['target_letter'] for r in rows)
        both=sum(r['letter']==r['target_letter']=='A' for r in rows)
        k=sum(r['letter']==r['target_letter'] for r in rows)
        return dict(n=len(rows),hits=k,always_A=targets['A'],both=both,
                    model_only=k-both,A_only=targets['A']-both,
                    by_letter={l:dict(chosen=guesses[l],target=targets[l],
                    hits=sum(r['letter']==r['target_letter']==l for r in rows)) for l in 'ABCDE'})
    report={m:describe([r for r in rows if m==r['mode']]) for m in ['Analytical','Intuitive']}
    report['all']=describe(rows)
    # Map A..E to the same five arbitrary labels expected by the exact counting function.
    idx=dict(zip('ABCDE',SCENES))
    g=Counter(idx[r['letter']] for r in rows);t=Counter(idx[r['target_letter']] for r in rows)
    report['fixed_letter_expectation']=sum(g[i]*t[i] for i in SCENES)/200
    report['fixed_letter_tail']=conditional_tail(g,t,report['all']['hits'])
    report['score_bins']=[]
    for i in range(1,5):
        band=[r for r in rows if i/5-1e-12<=float(r['max_prob'])<(i+1)/5-1e-12 or i==4 and float(r['max_prob'])>=1-1e-12]
        report['score_bins'].append(dict(lower=i/5,n=len(band),
             hits=sum(r['result']=='Hit' for r in band),
             mean_top=sum(float(r['max_prob']) for r in band)/len(band) if band else None))
    assert sum(r['n'] for r in report['score_bins'])==len(rows)
    with (folder/'sensitivity.json').open('x') as f:json.dump(report,f,indent=2);f.write('\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('folder',type=Path)
    run(a.parse_args().folder)
