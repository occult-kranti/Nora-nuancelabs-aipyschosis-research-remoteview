"""Build a portable report from the finished outcomes CSV. No model or network access."""
import argparse
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENES = ('desert dunes', 'glacier valley', 'erupting volcano', 'city at night', 'forest waterfall')
FAMILIES = ('flan', 'smol')
CONDITIONS = ('blind', 'informative', 'misleading')


def read_rows(path):
    # Allow-list the displayed fields. Never pass unknown input columns to the page.
    trials, keys, control_cues = {}, {}, {}
    with path.open(encoding='utf-8-sig', newline='') as source:
        for line, r in enumerate(csv.DictReader(source), 2):
            family, code, mode, condition, cue = (r[k] for k in
                                                  ('family', 'code', 'mode', 'condition', 'cue'))
            target, trained, native = (SCENES.index(r[k]) for k in ('target', 'trained', 'native'))
            hint = -1 if not r['cue_scene'] else SCENES.index(r['cue_scene'])
            key = (code, family, condition)
            if (family not in FAMILIES or condition not in CONDITIONS or
                    mode not in ('Analytical', 'Intuitive') or not re.fullmatch('[1-9][0-9]{5}', code) or
                    key in trials or keys.setdefault(code, (mode, target)) != (mode, target) or
                    control_cues.setdefault((code, condition), (cue, hint)) != (cue, hint) or
                    (condition == 'blind') != (hint == -1) or (hint == -1) != (cue == 'none') or
                    (condition == 'informative') != (hint == target) or not cue.strip() or
                    any(r[k + '_result'] != ('Hit' if target == v else 'Miss')
                        for k, v in [('trained', trained), ('native', native)])):
                raise ValueError(f'Invalid or inconsistent outcome at line {line}')
            trials[key] = dict(code=code, family=family, condition=condition, mode=mode,
                               cue=cue, hint=hint, target=target, trained=trained, native=native)
    if len(trials) != 1200 or len(keys) != 200 or sum(m == 'Analytical' for m, _ in keys.values()) != 100:
        raise ValueError('Expected 200 complete six-row sets with 100 codes per instruction')
    return [trials[c, f, s] for c in keys for f in FAMILIES for s in CONDITIONS]


PAGE = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Five hidden scenes · Blind Image Lab</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5ee;color:#193c40;font:15px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1170px;margin:auto;padding:27px 30px 60px}
header,.row,nav,.choice,.key{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header{border-bottom:1px solid #bcc9bf;padding-bottom:17px}
strong,.tag,th,label{font-weight:700}.tag,th,label,.badge{font-size:11px;letter-spacing:.09em;text-transform:uppercase}
h1,h2,h3,p,figure{margin:0}h1,h2{font:normal 54px/1.06 Georgia,serif;letter-spacing:-.035em}
h1{margin:25px 0 10px}h2{font-size:32px}h3{font-size:17px}p{color:#496163}
.badge{background:#18474b;color:white;border-radius:3px;padding:5px 9px;font-weight:650}
.gallery{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin:20px 0 24px}
figure svg{width:100%;height:auto;display:block;border-radius:7px}
figcaption{margin:6px 0 0;font-size:13px;font-weight:600}figcaption b{color:#92512f;margin-right:5px}
button,input,select{font:inherit;font-size:14px;color:inherit;border:1px solid #b2c3bc;border-radius:6px;background:#fffef9;padding:9px 12px;min-height:41px}
button,select{cursor:pointer}input,select{width:100%;margin-top:4px}
button:hover:not(:disabled){background:#e3eee9}button:disabled{opacity:.45;cursor:default}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #ad531f;outline-offset:3px}
.choice{padding:3px;background:#e0e6de;gap:3px;border-radius:9px}.choice button{border:0;background:transparent;font-weight:600}
.choice button[aria-pressed=true],.choice button[aria-pressed=true]:hover{background:#18474b;color:white}
#method{margin-top:9px;font-size:14px}
.comparison{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0 9px}
.panel{padding:17px 20px 18px;background:#fffef9;border-radius:10px;border:1px solid #d8ded6}
.key{font-size:12px;color:#506868;margin:0}
.bar{display:grid;grid-template-columns:92px 1fr 100px;align-items:center;margin:11px 0;font-size:13px;gap:8px}
.track{height:17px;border-radius:3px;background:#eeeee5;position:relative}
.track i{display:block;border-radius:3px;background:#31618d;height:100%}
.track:after{position:absolute;content:"";left:20%;top:-3px;bottom:-3px;border-left:2px dotted #193c40}
.bar.tr .track i{background:#238377}.bar.mi .track i{background:#cf6944}
.metric{text-align:right;display:flex;gap:6px;align-items:baseline;justify-content:flex-end;font-size:15px}
small,.small{font-size:12px;color:#4d6466}
.note{margin-top:13px;padding-top:12px;border-top:1px solid #e6e8df;font-size:13px}
#register{margin:28px 0 14px;border-top:1px solid #bcc9bf;padding-top:22px}
.filters{display:grid;grid-template-columns:1.1fr 1fr 1fr .74fr .83fr auto;gap:9px;align-items:end;margin:13px 0 15px}
.filters>*{min-width:0}label{color:#455d60}select,input{letter-spacing:normal}
#count{font-weight:650}nav{margin:12px 0;font-size:13px}nav button{min-height:36px;padding:6px 12px}
.table{background:#fffef9;border:1px solid #d6dfd6;border-radius:9px;overflow:hidden}
table{border-collapse:collapse;width:100%;font-size:13px;text-align:left}td,th{padding:10px 9px;border-bottom:1px solid #e1e5dc}
th{color:white;background:#22494d}tbody tr:nth-child(even){background:#f5f6ef}tbody tr:hover{background:#edf1e7}
td button{color:#245667;font:600 14px ui-monospace,monospace;padding:2px 0;border:none;border-bottom:1px dotted currentColor;background:transparent;border-radius:0;min-height:27px}
.hit,.miss{font-weight:700;padding:3px 8px;border-radius:4px}.hit{color:#155345;background:#d8efe5}.miss{color:#843e2c;background:#f8e4d8}
#empty{padding:20px}footer{margin-top:24px;font-size:13px;color:#4d6466}
@media(max-width:910px){
.comparison{grid-template-columns:1fr}.filters{grid-template-columns:repeat(3,1fr)}
main{padding:18px 16px 36px}h1{font-size:44px}
td,th{padding:8px 5px}.gallery{gap:6px}figcaption{font-size:12px}
}
@media(max-width:760px){
.gallery{grid-template-columns:repeat(6,1fr);gap:8px}figure{grid-column:span 2}figure:nth-child(4){grid-column:2/span 2}
figure svg{border-radius:4px}figcaption{font-size:11px;text-align:center;line-height:1.3}
.tag{font-size:10px}h1{font-size:39px}h2{font-size:27px}
.filters{grid-template-columns:1fr 1fr}.panel{padding:13px}
.bar{grid-template-columns:76px 1fr 87px;gap:5px;font-size:12px}.metric{font-size:13px;gap:4px}.metric small{font-size:11px}
table,tbody,tr,td{display:block}thead{position:absolute;clip-path:inset(50%);height:1px;overflow:hidden}
tr{padding:11px;display:grid;grid-template-columns:1fr 1fr;gap:5px 10px;border-bottom:1px solid #bfccc3}
td{padding:1px;border:none}td:before{display:block;font-size:10px;line-height:1.45;text-transform:uppercase;letter-spacing:.06em;color:#526762;content:attr(data-label);margin-bottom:3px}
td button{min-height:22px}td:nth-child(2){align-self:center}select{padding-left:7px}
}
</style></head>
<body><main>
<header><strong class="tag">Blind Image Lab &nbsp; / &nbsp; Local experiment</strong><span class="badge">Synthetic tasks · Offline</span></header>
<h1>Five hidden scenes</h1>
<p>Two local text models chose a letter for each of 200 hidden targets. They saw the names below, never the pictures. These illustrations show the five possible answers. No Nuance model, Emma or Nora session contributed data.</p>
<div class="gallery" id="gallery"></div>
<section aria-labelledby="compare">
<div class="row"><h2 id="compare">What changes with a clue?</h2>
<div class="choice" role="group" aria-label="Decision method">
<button id="trained" aria-pressed="true">Fitted classifier</button><button id="native" aria-pressed="false">Native choice</button></div></div>
<p id="method"></p>
<div class="comparison" id="chart" aria-live="polite"></div>
<p class="small">Each bar shows correct choices for 200 codes across both instructions. The dotted line marks the 20% reference for blind guesses. Truthful clues describe the target. Misleading clues describe one of the four wrong scenes.</p>
</section>
<section id="register" aria-labelledby="rowsTitle">
<h2 id="rowsTitle">Explore the decisions</h2>
<p style="margin-top:6px">Select a code to compare its six decisions. The table starts with blind trials. Filters apply only to this table. The 1,200 rows reuse the same 200 targets.</p>
<div class="filters">
<label>Model<select id="family"><option value="">Both models</option><option value="flan">FLAN-T5-small</option><option value="smol">SmolLM2-135M</option></select></label>
<label>Instruction<select id="mode"><option value="">Both instructions</option><option>Analytical</option><option>Intuitive</option></select></label>
<label>Condition<select id="condition"><option value="">All conditions</option><option value="blind" selected>Blind</option><option value="informative">Truthful</option><option value="misleading">Misleading</option></select></label>
<label>Result<select id="result"><option value="">All results</option><option>Hit</option><option>Miss</option></select></label>
<label>Code<input id="code" type="search" placeholder="Search ID" maxlength="6" inputmode="numeric" autocomplete="off"></label>
<button id="reset">Reset filters</button></div>
<div class="row"><div id="count" role="status"></div><nav aria-label="Table pages"><button id="prev">Previous</button><span id="range"></span><button id="next">Next</button></nav></div>
<div class="table"><table aria-label="Model decisions"><thead><tr id="cols"></tr></thead><tbody id="body"></tbody></table>
<p id="empty" hidden>No matching rows. Clear the code or reset the filters.</p></div>
</section>
<footer>Both models were scored against the same hidden target and received the same clue in each condition. The two decision methods read the same model state. Treat model choices as paired observations. A high score with a truthful clue demonstrates use of supplied information. It cannot establish perception without a signal.</footer>
</main>
<script>
__ART__
const data=__ROWS__;
const $=id=>document.getElementById(id);
const names={flan:'FLAN-T5-small',smol:'SmolLM2-135M-Instruct'};
const conditionName={blind:'Blind',informative:'Truthful',misleading:'Misleading'};
const labels=artNames.scene, fieldIds=['family','mode','condition','result','code'];
const headings=['Code','Model','Instruction','Condition','Sensory clue','Target','Choice','Result'];
let method='trained',page=0;
const step=24, pct=(k,n)=>(100*k/n).toFixed(1).replace(/\.0$/,'')+'%';
$('gallery').innerHTML=labels.map((label,i)=>'<figure><div aria-hidden="true">'+renderCard({category:'scene',variant:i,seed:0})+'</div><figcaption><b>'+('ABCDE'[i])+'</b>'+label+'</figcaption></figure>').join('');
$('cols').innerHTML=headings.map(s=>'<th scope="col">'+s+'</th>').join('');
const hit=r=>r[method]===r.target;
function compare(){
  $('method').textContent=method==='trained'?'Primary analysis · A classifier learned the five labels from 250 synthetic examples. The underlying models stayed fixed.':'Descriptive comparison · Each original model chose its highest-scoring letter from A to E without the fitted classifier.';
  for(const k of ['trained','native']) $(k).setAttribute('aria-pressed',String(k===method));
  $('chart').innerHTML=Object.entries(names).map(([f,name])=>{
    const group=data.filter(r=>r.family===f);
    let html='<div class="panel"><h3>'+name+'</h3><div class="bar small"><span>Condition</span><div class="key"><span>0%</span><span>100%</span></div><span style="text-align:right">Correct</span></div>';
    for(const [key,word] of Object.entries(conditionName)){
      const sub=group.filter(r=>r.condition===key), k=sub.filter(hit).length, rate=pct(k,sub.length);
      html+='<div class="bar '+(key==='blind'?'bl':key==='informative'?'tr':'mi')+'"><span>'+word+'</span><div class="track" aria-hidden="true"><i style="width:'+rate+'"></i></div><div class="metric"><small>'+k+'/'+sub.length+'</small><strong>'+rate+'</strong></div></div>';
    }
    const wrong=group.filter(r=>r.condition==='misleading');
    html+='<div class="note"><strong>Blind results by instruction</strong>';
    for(const mode of ['Analytical','Intuitive']){
      const sub=group.filter(r=>r.condition==='blind'&&r.mode===mode),k=sub.filter(hit).length;
      html+='<div class="row" style="margin-top:6px"><span>'+mode+'</span><span><b>'+k+'</b> hits · '+(sub.length-k)+' misses</span></div>';
    }
    html+='</div>';
    return html+'<p class="note">Chose the misleading scene in <strong>'+wrong.filter(r=>r[method]===r.hint).length+' of '+wrong.length+'</strong> misleading trials.</p></div>';
  }).join('');
}
function clear(){for(const id of fieldIds) $(id).value=''}
function show(p=0){
  const rows=data.filter(r=>['family','mode','condition'].every(k=>!$(k).value||r[k]===$(k).value)
    &&(!$('result').value||$('result').value===(hit(r)?'Hit':'Miss'))&&r.code.includes($('code').value.trim()));
  page=Math.max(0,Math.min(p,Math.ceil(rows.length/step)-1));
  const start=page*step,end=Math.min(rows.length,start+step), hits=rows.filter(hit).length;
  $('count').textContent=rows.length.toLocaleString('en-US')+' rows · '+hits+' hits · '+(rows.length-hits)+' misses';
  $('range').textContent=rows.length?(start+1)+'–'+end+' of '+rows.length:'0 rows';
  $('prev').disabled=page===0;$('next').disabled=end===rows.length;
  $('empty').hidden=!!rows.length;
  const body=$('body');body.replaceChildren();
  for(const r of rows.slice(start,end)){
    const tr=body.insertRow(),ok=hit(r);
    [r.code,r.family==='flan'?names.flan:'SmolLM2-135M',r.mode,conditionName[r.condition],r.hint<0?'None':r.cue,labels[r.target],labels[r[method]],ok?'Hit':'Miss'].forEach((value,i)=>{
      const td=tr.insertCell();td.dataset.label=headings[i];
      if(i===0){
        const btn=document.createElement('button');btn.textContent=value;btn.setAttribute('aria-label','Show all decisions for '+value);
        btn.onclick=()=>{clear();$('code').value=value;show();$('code').focus()};td.append(btn);
      } else if(i===7){const span=document.createElement('span');span.className=ok?'hit':'miss';span.textContent=value;td.append(span)}
      else td.textContent=value;
    });
  }
}
for(const k of ['trained','native']) $(k).onclick=()=>{method=k;compare();show()};
for(const k of fieldIds) $(k).addEventListener(k==='code'?'input':'change',()=>show());
$('reset').onclick=()=>{clear();show()};
$('prev').onclick=()=>show(page-1);$('next').onclick=()=>show(page+1);
compare();show();
</script></body></html>'''


def build(directory, output):
    rows = read_rows(directory / 'outcomes.csv')
    art = (HERE.parent / 'lab' / 'art.js').read_text(encoding='utf-8')
    data = json.dumps(rows, separators=(',', ':')).replace('<', r'\u003c')
    output.write_text(PAGE.replace('__ART__', art).replace('__ROWS__', data), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.directory, args.output)
