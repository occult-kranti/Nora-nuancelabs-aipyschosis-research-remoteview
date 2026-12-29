"""Reconstruct the paired prefix diagnostic, retaining incomplete first tokens."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv, json, argparse, math
from challenge_score import verified, parse, check, validate, trial, describe, FIELDS, csv_safe, SCENES, LETTERS

def run(d):
    d=d.resolve()
    inputs,labels,clues,old,_=verified(d)
    targets=validate(inputs,labels,clues,old)
    matched=[(r,p) for r,p in zip(inputs,old) if r['view'] in ('original','rotated')]
    raw=(d/'format.jsonl').read_bytes()
    expected=parse((d/'format-lock.json').read_bytes())
    check(expected=={'format.jsonl':sha256(raw).hexdigest()},'Format digest changed')
    new=[parse(t) for t in raw.splitlines()]
    check(len(matched)==len(new)==80,'Need 80 paired prompts')
    table=[];guesses={}
    for (r,prev),pred in zip(matched,new):
        name=r['code']; menu='\n'.join(f'{l}. {SCENES[j]}' for l,j in zip(LETTERS,r['order']))
        text=('<|im_start|>user\nScene: '+r['cue']+' One letter only.\n'+menu+
              '<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\nThe answer is **')
        check(pred['code']==name and pred['view']==r['view'] and pred['promptHash']==sha256(text.encode()).hexdigest(),
              'Format prompt mismatch')
        check(len(pred['logits'])==5 and all(math.isfinite(x) for x in pred['logits']),'Bad scores')
        a=trial(r,prev,targets[name]);b=trial(r,pred,targets[name])
        b.update(previous_choice=a['chosen'],previous_result=a['result'],previous_token=a['greedy'],
                 strict_hit=int(b['greedy_letter']==b['target_letter']))
        guesses.setdefault(name,{})[r['view']]=b
        table.append(b)
    summary={}
    for view in ['original','rotated']:
        records=[r for r in table if r['view']==view]
        stats=describe(records,True)
        stats['changes']=sum(r['chosen']!=r['previous_choice'] for r in records)
        stats['won']=sum(r['result']=='Hit' and r['previous_result']=='Miss' for r in records)
        stats['lost']=sum(r['result']=='Miss' and r['previous_result']=='Hit' for r in records)
        stats['strict_hits']=sum(r['strict_hit'] for r in records)
        summary[view]=stats
    summary['same_scene']=sum(v['original']['chosen']==v['rotated']['chosen'] for v in guesses.values())
    summary['same_letter']=sum(v['original']['letter']==v['rotated']['letter'] for v in guesses.values())
    summary['first_tokens']=dict(Counter(r['greedy'] for r in table))
    with (d/'format-results.csv').open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,FIELDS+('previous_choice','previous_result','previous_token','strict_hit'),lineterminator='\n')
        w.writeheader()
        for r in table:
            w.writerow({k:csv_safe(v) if k in ('cue','greedy','previous_token') else v for k,v in r.items()})
    with (d/'format-summary.json').open('x',encoding='utf8',newline='') as f:json.dump(summary,f,indent=2,allow_nan=False);f.write('\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run',type=Path);p.add_argument('--lock',action='store_true')
    args=p.parse_args()
    if args.lock:
        rows=(args.run/'format.jsonl').read_bytes()
        check(len(rows.splitlines())==80,'Incomplete prefix run')
        with (args.run/'format-lock.json').open('x',newline='') as f:
            json.dump({'format.jsonl':sha256(rows).hexdigest()},f);f.write('\n')
    else:run(args.run)
