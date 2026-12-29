"""Offline integrity check for a non-primary geometric stimulus bank."""
import csv
from collections import Counter,defaultdict
import json
import sys
from pathlib import Path
from scenes import HEADER,SHAPES,sha
from PIL import Image


def check(root):
    manifest=json.loads((root/'manifest.json').read_text())
    assert manifest['sets']==200 and manifest['distinct_jpegs']==1000
    assert manifest['script_sha256']==sha(Path(__file__).with_name('scenes.py').read_bytes())
    assert manifest['seed_sha256']==sha(bytes.fromhex((root/'PRIVATE-SEED.hex').read_text()))
    assert manifest['credits_csv_sha256']==sha((root/'credits.csv').read_bytes())
    assert manifest['attributes_csv_sha256']==sha((root/'PRIVATE-ATTRIBUTES.csv').read_bytes())
    with (root/'credits.csv').open(encoding='utf-8') as src:
        reader=csv.DictReader(src)
        assert reader.fieldnames == HEADER
        rows=list(reader)
    with (root/'PRIVATE-ATTRIBUTES.csv').open(encoding='utf-8') as src:
        attrs=list(csv.DictReader(src))
    assert len(rows)==len(attrs)==1000
    assert len(list((root/'photos').glob('*/*.jpg')))==1000
    assert len(list((root/'source').glob('*/*.svg')))==1000
    ids=defaultdict(list)
    counts=Counter()
    raw=set()
    decoded=set()
    for r,meta in zip(rows,attrs):
        num,slot=r['trial_id'],r['slot']
        assert len(num)==6 and num.isdecimal() and not num.startswith('0')
        assert slot in set('ABCDE') and (num,slot)==(meta['trial_id'],meta['slot'])
        ids[num].append(meta)
        counts[meta['subject']]+=1
        jpg=root/'photos'/num/(slot+'.jpg')
        svg=root/'source'/num/(slot+'.svg')
        assert sha(jpg.read_bytes())==r['sha256_jpeg']
        assert sha(svg.read_bytes())==r['sha256_source']
        raw.add(r['sha256_jpeg'])
        with Image.open(jpg) as pic:
            assert pic.format=='JPEG' and pic.size==(232,232) and pic.mode=='RGB'
            decoded.add(sha(pic.tobytes()))
    assert len(ids)==200 and len(raw)==len(decoded)==1000
    assert counts == Counter({x:100 for x in SHAPES})
    for items in ids.values():
        assert len(items)==5
        assert {x['count'] for x in items}==set('12345')
        assert all(len({x[key] for x in items})==5
                   for key in ('slot','subject','color','sky'))
    print('PASS: 200 sets of 5. All 1000 source and JPEG hashes verified.')
    print('All decoded RGB images unique and 232x232. Attribute balance verified.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run Python without -O to keep checks enabled.')
    check(Path(sys.argv[1]))
