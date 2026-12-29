"""Descriptive changes between conditions on the same code. No additional p-values."""
import csv,json,sys
from collections import Counter,defaultdict
from pathlib import Path
from design import FAMILIES, read
def compare(folder):
    with (folder/'outcomes.csv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f))
    report=read(folder/'summary.json')
    assert len(rows)==1200
    out={}
    for model in FAMILIES:
        grouped=defaultdict(dict)
        for r in rows:
            if r['family']==model:
                grouped[r['code']][r['condition']]=r
        assert len(grouped)==200
        counts=Counter()
        examples={}
        for code,items in grouped.items():
            base,real,sham=(items[k] for k in ('blind','informative','misleading'))
            y=base['target']
            assert real['target']==sham['target']==y==real['cue_scene']!=sham['cue_scene']
            assert base['mode']==real['mode']==sham['mode']
            b,t,m=(r['trained'] for r in (base,real,sham))
            for tag,prior,now in [('training',base['native'],b),('true_cue',b,t),('false_cue',b,m)]:
                counts[tag+'_won']+=int(prior!=y and now==y)
                counts[tag+'_lost']+=int(prior==y and now!=y)
                counts[tag+'_kept_hit']+=int(prior==now==y)
                counts[tag+'_stayed_miss']+=int(prior!=y and now!=y)
            counts['both_cues_followed']+=int(t==y and m==sham['cue_scene'])
            counts['no_choice_change']+=int(b==t==m)
            counts['already_chose_decoy']+=int(b==sham['cue_scene'])
            counts['moved_to_decoy']+=int(b!=sham['cue_scene'] and m==sham['cue_scene'])
            counts['moved_off_decoy']+=int(b==sham['cue_scene'] and m!=sham['cue_scene'])
            counts['misled_from_hit']+=int(b==y and m==sham['cue_scene'])
            for tag,qualifies in [('followed_both',t==y and m==sham['cue_scene']),
                                   ('missed_true_cue',t!=y),('unchanged',b==t==m)]:
                if qualifies and tag not in examples:
                    examples[tag]=dict(code=code,mode=base['mode'],target=y,blind=b,truthful=real['cue'],
                                       with_truth=t,misleading=sham['cue'],with_misdirection=m)
        summary=report['families'][model]
        h=summary['blind']['trained']['hits']
        assert h-summary['blind']['native']['hits']==counts['training_won']-counts['training_lost']
        for tag,cond in [('true_cue','informative'),('false_cue','misleading')]:
            assert summary[cond]['trained']['hits']-h==counts[tag+'_won']-counts[tag+'_lost']
        assert summary['misleading']['trained']['cue_followed']==counts['already_chose_decoy']+counts['moved_to_decoy']-counts['moved_off_decoy']
        out[model]=dict(counts=dict(counts),examples=examples)
    return out
if __name__=='__main__':print(json.dumps(compare(Path(sys.argv[1])),indent=2))
