"""Orthogonal printed letter × position × scene diagnostic. No answer key."""
import random, json, argparse, csv, hashlib, math
from collections import Counter
from pathlib import Path
from blind_score import MODES, SCENES, LETTERS, check
HERE=Path(__file__).resolve().parent
def design(folder):
    used={str(r['code']) for root,name in [(HERE.parent/'models'/'run','training'),(HERE.parent/'models'/'run','blind'),
                                           (folder,'blind'),(folder,'challenge')]
          for r in json.loads((root/(name+'.json')).read_text())}
    code=next(str(x) for x in range(381472,999999) if str(x) not in used)
    rows=[]
    for mode in MODES:
        for a in range(5):
            for b in range(5):
                rows.append(dict(code=code,mode=mode,view=mode+str(a)+str(b),
                    order=[(i+a)%5 for i in range(5)],letters=LETTERS[b:]+LETTERS[:b]))
    random.Random(19083).shuffle(rows)
    return rows
def check_scores(folder):
    ins=json.loads((folder/'layout.json').read_text())
    pred=[json.loads(t) for t in (folder/'layout.jsonl').read_text().splitlines()]
    check(ins==design(folder) and len(pred)==50,'Layout schedule changed')
    paired={m:{} for m in MODES}
    lines=[]
    for r,g in zip(ins,pred):
        m=r['mode']
        word='Compare alternatives analytically.' if m==MODES[0] else 'Use first impressions without analysis.'
        menu='\n'.join(f"{letter}. {SCENES[s]}" for letter,s in zip(r['letters'],r['order']))
        prompt=f"<|im_start|>user\nHidden scene {r['code']}. {word} One letter only.\n{menu}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
        check(g['promptHash']==hashlib.sha256(prompt.encode()).hexdigest() and g['code']==r['code'] and g['view']==r['view'],'Mismatched prediction')
        z=g['logits']
        check(len(z)==5 and all(map(math.isfinite,z)), 'Invalid logits')
        letter=LETTERS[z.index(max(z))]
        line=r['letters'].index(letter)
        choice=dict(letter=letter,line=line+1,scene=SCENES[r['order'][line]])
        paired[m][r['view'][-2:]]=choice
        lines.append([r['code'],m,r['letters'],''.join(map(str,r['order'])),*choice.values()])
    categories=dict(letter=LETTERS,line=range(1,6),scene=SCENES)
    counts={m:{key:{v:sum(t[key]==v for t in group.values()) for v in vals}
               for key,vals in categories.items()} for m,group in paired.items()}
    a,b=paired.values()
    counts['agree']={key:sum(a[s][key]==b[s][key] for s in a) for key in categories}
    with (folder/'layout-results.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['code','mode','display_letters','display_scenes','chosen_letter','chosen_line','chosen_scene'])
        w.writerows(lines)
    with (folder/'layout-summary.json').open('x') as f:json.dump(counts,f,indent=2);f.write('\n')
    print(counts)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['make','score'])
    p.add_argument('folder',type=Path)
    a=p.parse_args()
    if a.task=='make':
        with (a.folder/'layout.json').open('x') as f:json.dump(design(a.folder),f);f.write('\n')
    else:check_scores(a.folder)
