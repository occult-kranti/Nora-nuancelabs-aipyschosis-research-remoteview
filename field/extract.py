"""Only the sensory stream leaves the local extractor. Never publish the input workbook."""
import html, json, re, itertools, random, collections
from pathlib import Path
from sources import get,digest
HERE=Path(__file__).resolve().parent
VOCAB=set((HERE/'sensory.txt').read_text().split())
SLOTS=('in','az','ye','sh')
def words(s):return re.findall('[a-z]+',s.lower())
def clean(seq):return ' '.join([w for w in seq if w in VOCAB][:48])
def reports(folder):
    data=[json.loads(line)['text'] for line in get(folder,'fs.jsonl').read_text(encoding='utf8').splitlines()]
    docs={};fingerprints=set();log=collections.Counter()
    for i,t in enumerate(data):
        hdr=list(re.finditer(r'(?im)^={3,}[^\n]{1,105}$',t))
        parts=collections.defaultdict(list)
        for j,head in enumerate(hdr):
            label=head[0].strip().strip(' =').lower()
            slot=label[:2]
            if slot in SLOTS and label.endswith(' session'):
                body=t[head.end():hdr[j+1].start() if j+1<len(hdr) else len(t)]
                parts[slot].append(words(body))
        if len(parts)!=4:log['incomplete_or_other']+=1;continue
        if any(len(v)!=1 for v in parts.values()):log['multiple_rounds']+=1;continue
        fingerprint={digest(' '.join(parts[k][0][:120]).encode())for k in SLOTS}
        if fingerprints.intersection(fingerprint):log['repeated_opening']+=1;continue
        fingerprints.update(fingerprint)
        assert all(len(parts[k][0])>=660 for k in SLOTS)
        docs[i]=[clean(parts[k][0][60:660]) for k in SLOTS]
    assert len(docs)==45 and len(set(itertools.chain(*docs.values())))==180
    ids=sorted(docs)
    random.Random(18361).shuffle(ids)
    return [docs[k]for k in ids],ids,dict(log)
def captions(folder):
    import openpyxl
    book=openpyxl.load_workbook(get(folder,'bial.xlsx'),read_only=True,data_only=True)
    sheet=book.worksheets[0]
    # Only access the target grouping field AX and *post-display* description AZ.
    links=sheet.iter_rows(min_row=2,min_col=50,max_col=50,values_only=True)
    texts=sheet.iter_rows(min_row=2,min_col=52,max_col=52,values_only=True)
    group=collections.defaultdict(list)
    for (link,),(text,) in zip(links,texts,strict=True):
        t=clean(words(html.unescape(text)))
        if len(t.split())>=2:group[link].append(t)
    book.close()
    pairs=[v[:2] for v in group.values() if len(v)>1]
    random.Random(3865).shuffle(pairs)
    return pairs
def corpus(folder):
    docs,ids,log=reports(folder);controls=captions(folder)
    n=len(controls)//5*5
    values=[t for doc in docs+controls[:n] for t in doc]
    return values,dict(archive_rows=ids,rejected=log,n_reports=180,control_pairs=len(controls),
        control_used=n,lexicon_sha=digest((HERE/'sensory.txt').read_bytes()),vocab=len(VOCAB),
        sensory_lengths=dict(sorted(collections.Counter(len(t.split())for t in values[:180]).items())),
        corpus_sha=digest(json.dumps(values,separators=(',',':')).encode()))
if __name__=='__main__':
    import sys
    print(corpus(Path(sys.argv[1]))[1])
