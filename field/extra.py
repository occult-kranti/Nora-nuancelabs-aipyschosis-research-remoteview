"""Separate archive cohorts and training views for the fixed follow-up."""
from pathlib import Path
import argparse,random,re,json
from extract import HERE,SLOTS,words,clean,reports
from sources import get,digest

def segments(t):
    heads=list(re.finditer(r'(?im)^={3,}[^\n]{1,105}$',t))
    result={}
    for i,m in enumerate(heads):
        key=m[0].strip().strip(' =').lower()
        if key.endswith(' session') and key[:2] not in result:
            end=heads[i+1].start() if i+1<len(heads) else len(t)
            result[key[:2]]=words(t[m.end():end])
    return result

def extra_data(inputs):
    docs,original_ids,_=reports(inputs)
    full=[segments(json.loads(line)['text']) for line in get(inputs,'fs.jsonl').read_text(encoding='utf8').splitlines()]
    observed=set()
    for doc,idx in zip(docs,original_ids):
        assert [clean(full[idx][k][60:660]) for k in SLOTS]==doc
        observed.update(tuple(full[idx][k][:120]) for k in SLOTS)
    early=[];late=[]
    for idx in original_ids[:25]:
        for k in SLOTS:
            early.append(clean(full[idx][k][60:360]));late.append(clean(full[idx][k][360:660]))
    assert all(early+late)
    text=early+late;ids=[];log={}
    rng=random.Random(9284)
    for slots in [('ka','tr'),('da','di')]:
        included=[]
        for i,body in enumerate(full):
            if not all(s in body for s in slots):continue
            fp={tuple(body[s][:120])for s in slots}
            if fp&observed:log[i]='opening';continue
            observed.update(fp)
            if i in (98,111,219):log[i]='installment';continue
            if i==205:log[i]='shared theme';continue
            if i==250:log[i]='partial window';continue
            assert i not in original_ids
            assert min(len(body[s]) for s in slots)>=660 or i==271
            included.append(i)
        rng.shuffle(included);ids.extend(included)
        text.extend(clean(full[i][s][60:660]) for i in included for s in slots)
        assert len(included)==(15 if slots[0]=='ka' else 10)
    assert len(set(text[200:]))==50 and min(len(t.split()) for t in text[200:])>=20
    assert not set(text[200:])&set(sum(docs,[]))
    return text,dict(heldout=ids,excluded=log,partial_panel=1+ids.index(271)//5,
                     content_sha=digest(json.dumps(text,separators=(',',':')).encode()))
if __name__=='__main__':
    from embed import encode
    p=argparse.ArgumentParser();p.add_argument('name',choices=['Smol','BGE']);p.add_argument('inputs',type=Path)
    p.add_argument('weights',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    encode(a.name,a.inputs,a.weights,a.output,extra_data)
