"""Offline generation of exact visual stimuli for a *new* optional study.

Requires Python 3.10+, Inkscape 1.2+ and ImageMagick 7. No network calls,
answers, rankings, transcript inputs or assignment decisions. Run locally:
python scenes.py /path/to/fresh/ids.json /path/to/new/scene-bank
"""
import argparse, csv, hashlib, io, json, os, random, re, secrets, subprocess, tempfile
from pathlib import Path

NAME='Geometric Scenes'
VERSION='1.0.0'
HEADER='trial_id,slot,source_dataset,revision,shard,row_zero_based,license,sha256_source,sha256_jpeg'.split(',')
INK='#102936'
LIGHT='#fff9e5'
COLORS=['#fc624a','#ffc02f','#36d3a4','#55b0fb','#cd85fa']
SKIES=[
 ('#ffdda6','#f69c79','#973e45','#fff9db'),
 ('#aae1fe','#629ab6','#285e76','#fdf8df'),
 ('#31386a','#5e548d','#1b214b','#fff3bd'),
 ('#caf1cb','#6fb697','#20595f','#ffffe5'),
 ('#f7c7dc','#b67aad','#513564','#fff6d3')]
LAYOUT=[
 [(116,121,1.54)],
 [(64,124,1.05),(168,124,1.05)],
 [(116,64,.96),(63,164,.96),(169,164,.96)],
 [(62,65,.93),(170,65,.93),(62,167,.93),(170,167,.93)],
 [(70,64,.78),(162,64,.78),(41,157,.71),(116,157,.71),(191,157,.71)]]
SHAPES = {
 'sailboat': '''
 <path fill="W" d="M 49,8 49,65 12,65 Z"/>
 <path fill="C" d="M 55,20 83,65 55,65 Z"/>
 <path fill="C" d="M 5,71 H95 L78,87 H23Z"/>
 <path stroke="W" stroke-width="3" d="M20,77 H77"/>
 <path fill="none" d="M 7,93 Q 17,87 27,93 T47,93 T67,93 T87,93"/>''',
 'evergreen': '''
 <rect x="43" y="63" width="14" height="30" fill="W"/>
 <path fill="C" d="M 50,3 23,39 34,39 16,62 29,62 8,82 92,82 71,62 84,62 66,39 77,39Z"/>
 <path fill="W" d="M 50,3 30,30 43,26 50,31 57,26 70,30Z"/>''',
 'rocket': '''
 <path fill="W" d="M 38,65 27,82 8,88 Q10,60 35,48 M62,65 73,82 92,88 Q90,60 65,48"/>
 <path fill="#ffae3b" d="M 38,73 Q39,88 50,97 Q61,88 62,73 Z"/>
 <path fill="C" d="M 50,3 Q 20,26 34,75 H66 Q80,26 50,3Z"/>
 <circle fill="W" cx="50" cy="42" r="12"/>
 <path fill="none" d="M36,24 H64 M38,67 H62"/>''',
 'butterfly': '''
 <path fill="C" d="M 50,45 C 11,-7 -9,15 20,54 C -4,83 36,106 50,65 C 64,106 104,83 80,54 C 109,15 89,-7 50,45Z"/>
 <path fill="none" d="M 20,54 50,58 80,54 M 49,47 Q44,24 37,13 M51,47 Q56,24 63,13"/>
 <ellipse fill="I" cx="50" cy="56" rx="5" ry="21"/>
 <circle fill="W" cx="24" cy="35" r="7"/><circle fill="W" cx="76" cy="35" r="7"/>''',
 'fish': '''
 <path fill="C" d="M33,34 Q42,12 64,19 L58,34 M33,66 Q42,88 64,81 L58,66"/>
 <path fill="C" d="M 29,48 L7,28 7,72 29,52 Q57,94 95,50 Q57,6 29,48Z"/>
 <path fill="none" d="M61,30 Q45,50 61,70"/>
 <circle fill="W" cx="75" cy="45" r="6"/>
 <circle fill="I" stroke="none" cx="77" cy="45" r="3"/>''',
 'house': '''
 <path fill="C" d="M15,42 V88 H85 V42 L50,12Z"/>
 <path fill="W" d="M 5,43 50,6 95,43 88,51 50,20 12,51Z"/>
 <path fill="W" d="M 54,88 V54 H74 V88 M25,53 H42 V70 H25Z"/>
 <path d="M 8,89 H92"/>''',
 'flower': '''
 <path fill="none" d="M50,36 V95"/>
 <path fill="#42b793" d="M50,88 Q25,89 17,68 Q44,63 50,88 M50,90 Q78,90 86,68 Q59,63 50,90"/>
 <path fill="C" d="M 37,20 C 37,-2 63,-2 63,20 C 87,4 96,34 73,38 C 97,52 73,73 61,54 C 59,75 37,75 39,54 C 27,73 3,52 27,38 C 4,34 13,4 37,20 Z"/>
 <circle fill="W" cx="50" cy="37" r="12"/>''',
 'planet': '''
 <circle fill="C" cx="50" cy="50" r="31"/>
 <path fill="none" d="M 27,31 Q49,41 71,26 M32,75 Q54,63 80,61"/>
 <path fill="W" d="M 21,45 C -29,94 129,41 79,32 L74,27 C 149,23 -44,116 21,40 Z"/>''',
 'car': '''
 <path fill="C" d="M6,51 23,45 38,26 H65 L81,46 95,51 V71 H6Z"/>
 <path fill="W" d="M33,45 42,31 H61 L72,45 Z"/>
 <path d="M 52,32 V45 M7,57 H17 M82,57 H94"/>
 <circle fill="W" cx="25" cy="71" r="11"/><circle fill="W" cx="76" cy="71" r="11"/>
 <circle fill="I" cx="25" cy="71" r="2"/><circle fill="I" cx="76" cy="71" r="2"/>''',
 'balloon': '''
 <path fill="W" d="M 30,65 44,85 H56 L70,65"/>
 <path fill="C" d="M38,72 C-22,-18 122,-18 62,72Z"/>
 <path fill="W" d="M46,72 C22,-18 78,-18 54,72Z"/>
 <rect fill="C" x="39" y="80" width="22" height="15" rx="3"/>'''
}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def svg(content,width=232,height=232):
    return (f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">'
            +content+'</svg>')

def drawing(rng,subject,count,color,sky):
    bg,mid,base,sun=sky
    x,y=rng.choice([rng.randint(22,54),rng.randint(178,210)]),rng.randint(21,42)
    h=rng.randint(133,169)
    body=f'<rect width="232" height="232" fill="{bg}"/><circle cx="{x}" cy="{y}" r="15" fill="{sun}"/>'
    if subject in ('sailboat','fish'):
        body+=f'<rect y="{h-29}" width="232" height="{261-h}" fill="{mid}"/>'
        body+=f'<path fill="{base}" d="M0,191 Q29,177 58,191 T116,191 T174,191 T232,191 V232 H0Z"/>'
    elif subject in ('planet','rocket'):
        for _ in range(14):
            sx,sy=rng.randint(5,227),rng.randint(5,227)
            body+=f'<circle cx="{sx}" cy="{sy}" r="{rng.randint(1,3)}" fill="{base}"/>'
    else:
        body+=f'<path fill="{mid}" d="M0,{h} L66,{h-25} 135,{h+2} 181,{h-12} 232,{h+6} V232 H0Z"/>'
        body+=f'<path fill="{base}" d="M0,191 Q60,174 116,192 T232,191 V232 H0Z"/>'
    shape=SHAPES[subject].replace('"C"',f'"{color}"').replace('"W"',f'"{LIGHT}"').replace('"I"',f'"{INK}"')
    for dx,dy,scale in LAYOUT[count-1]:
        flip=rng.choice([-1,1])
        trans=f'translate({dx} {dy}) scale({scale*flip} {scale}) translate(-50 -50)'
        body+=f'<g transform="{trans}" stroke-linejoin="round" stroke-linecap="round">'
        body+=f'<g stroke="{LIGHT}" stroke-width="9">{shape}</g>'
        body+=f'<g stroke="{INK}" stroke-width="4">{shape}</g></g>'
    return body

def render(block,tmp):
    # No external resources or user-supplied markup enter the contact sheet.
    sheet=''.join(f'<g transform="translate({232*(i%5)} {232*(i//5)})">{scene}</g>'
                  for i,scene in enumerate(block))
    pic=tmp/'sheet.svg'
    png=tmp/'sheet.png'
    pic.write_text(svg(sheet,1160,len(block)//5*232),encoding='utf-8')
    subprocess.run(['inkscape',str(pic),'--export-width=2320','--export-filename='+str(png)],
                   check=True,capture_output=True)
    subprocess.run(['magick',str(png),'-resize','50%','-crop','232x232','+repage','-strip',
                    '-sampling-factor','4:4:4','-quality','92',str(tmp/'frame-%03d.jpg')],check=True)
    return [(tmp/('frame-%03d.jpg'%i)).read_bytes() for i in range(len(block))]

def generate(ids,out):
    if (not isinstance(ids,list) or len(ids)!=200 or
        not all(isinstance(i,str) and re.fullmatch('[1-9][0-9]{5}',i) for i in ids)
        or len(set(ids))!=200):
        raise ValueError('Supply exactly 200 unique six-digit strings without leading zeros.')
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    seed=secrets.token_bytes(32)
    (out/'PRIVATE-SEED.hex').write_text(seed.hex()+'\n',encoding='ascii')
    rng=random.Random(seed)
    bank=[]; records=[]; labels=[]
    # Two disjoint sets of five per independently shuffled ten-subject block.
    for t,ident in enumerate(ids):
        if t%2==0:
            subjects=rng.sample(list(SHAPES),10)
        counts=rng.sample(range(1,6),5)
        skies=rng.sample(SKIES,5)
        colors=rng.sample(COLORS,5)
        for j,slot in enumerate('ABCDE'):
            subject=subjects[(t%2)*5+j]
            scene=drawing(rng,subject,counts[j],colors[j],skies[j])
            name=f'{ident}/{slot}'
            bank.append((ident,slot,scene))
            labels.append([ident,slot,subject,counts[j],colors[j],skies[j][0]])
            p=out/'source'/(name+'.svg')
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(svg(scene).encode('ascii'))
    rendered=set()
    with tempfile.TemporaryDirectory(dir=out) as scratch:
        for start in range(0,1000,100):
            chunk=bank[start:start+100]
            frames=render([scene for _,_,scene in chunk],Path(scratch))
            for j,((ident,slot,scene),data) in enumerate(zip(chunk,frames)):
                digest=sha(data)
                if digest in rendered or not data.startswith(b'\xff\xd8') or not data.endswith(b'\xff\xd9'):
                    raise ValueError('Nonunique or invalid rendering. Discard incomplete folder.')
                rendered.add(digest)
                p=out/'photos'/ident/(slot+'.jpg')
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(data)
                records.append([ident,slot,NAME,VERSION,'generated',start+j,'Original study stimulus',
                                sha(svg(scene).encode('ascii')),digest])
    for name,header,rows in [('credits.csv',HEADER,records),
                              ('PRIVATE-ATTRIBUTES.csv',['trial_id','slot','subject','count','color','sky'],labels)]:
        with (out/name).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n'); w.writerow(header); w.writerows(rows)
    manifest={'name':NAME,'version':VERSION,'sets':len(ids),'distinct_jpegs':len(rendered),
              'script_sha256':sha(Path(__file__).read_bytes()),'seed_sha256':sha(seed),
              'credits_csv_sha256':sha((out/'credits.csv').read_bytes()),
              'attributes_csv_sha256':sha((out/'PRIVATE-ATTRIBUTES.csv').read_bytes())}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='ascii')
    print('Generated 200 sets. Distinct stimuli:',len(rendered))
    print('Bank commitment:',manifest['credits_csv_sha256'])

if __name__=='__main__':
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    generate(json.loads(args.ids.read_text(encoding='utf-8')),args.output.resolve())
