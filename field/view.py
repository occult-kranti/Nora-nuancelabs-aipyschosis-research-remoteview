"""Build a self-contained report. Usage: python view.py INPUT_DIR OUTPUT.html"""
import argparse
import csv
import json
import math
from pathlib import Path

METHODS = ["TFIDF", "BGE", "BGE-fit", "BGE-shuffle", "Smol", "Smol-fit", "Smol-shuffle"]
TASKS = {"archive": 240, "control": 100}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def matches(path):
    # Store each query only once. Keep the original candidate order for ties.
    groups = {task: {} for task in TASKS}
    for r in rows(path):
        task, ident = r["task"], int(r["item"])
        options = r["options"].split("|")
        scores = list(map(float, r["scores"].split("|")))
        rank = int(r["rank"])
        if (len(set(options)) != 5 or len(options) != 5 or len(scores) != 5
                or not all(map(math.isfinite, scores)) or not 1 <= rank <= 5
                or r["truth"] not in options or r["choice"] not in options
                or (rank == 1) != (r["truth"] == r["choice"])
                or r["result"] != ("Hit" if rank == 1 else "Miss")):
            raise ValueError(f"Invalid choice or ranking at {task} item {ident}")
        context = [int(r["panel"]), r["source"], r["reference"], r["truth"], sorted(options)]
        rec = groups[task].setdefault(ident, context + [[None] * len(METHODS)])
        m = METHODS.index(r["method"])
        if rec[:-1] != context or rec[-1][m] is not None:
            raise ValueError(f"Mismatched or duplicate decision at {task} item {ident}")
        order = "".join(str(rec[4].index(c)) for c in options)
        rec[-1][m] = [options.index(r["choice"]), rank, order, scores]
    for task, n in TASKS.items():
        g = groups[task]
        if set(g) != set(range(1, n+1)) or any(None in v[-1] for v in g.values()):
            raise ValueError(f"Expected {n} matched {task} queries per method")
        groups[task] = [g[i] for i in range(1, n+1)]
    return groups


def build(source, output):
    cal = json.loads((source/"calibration-summary.json").read_text(encoding="utf-8"))
    trials = [[int(r["id"]), int(r["session_id"]), int(r["outcome"] == "Hit"),
               float(r["confidence"]), float(r["probability"]), int(r["prediction"] == "Hit")]
              for r in rows(source/"calibration-results.csv")]
    if (len(trials) != cal["test_n"] or sum(t[2] for t in trials) != cal["test_hits"]
            or sum(t[2] == t[5] for t in trials) != cal["threshold_correct"]):
        raise ValueError("Calibration ledger disagrees with summary")
    data = dict(groups=matches(source/"scores.csv"), methods=METHODS, trials=trials, cal=cal)
    data["lexical"]=json.loads((source/"lexical.json").read_text())
    data["ablation"]=json.loads((source/"ablation.json").read_text())
    data["vocabulary"]=(Path(__file__).parent/"sensory.txt").read_text().split()
    data["transfer"]=json.loads((source/"transfer.json").read_text())
    data["newrows"]=[[r['method'],int(r['item']),r['truth'],r['source'],r['reference'],r['choice'],int(r['rank']),r['options'],r['scores']] for r in rows(source/"transfer.csv")]
    if len(data['newrows'])!=400:raise ValueError('Expected 400 follow-up records')
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    page = HTML.replace("/* DATA */", payload)
    if len(page.encode("utf-8")) >= 400000:
        raise ValueError("Unexpected report size")
    output.write_text(page, encoding="utf-8", newline="\n")


HTML = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Matching the archive · Remote-viewing records</title>
<style>
*{box-sizing:border-box}
:root{--ink:#142e38;--teal:#006856;--gray:#465e6a;--paper:#f2f4ef;--line:#d9e1dc;--green:#d7eee3;--blue:#486893;--rust:#8b321c}
body{margin:0;font:16px/1.5 system-ui,sans-serif;color:var(--ink);background:var(--paper);font-variant-numeric:tabular-nums}
header,main,footer{max-width:1150px;padding:0 clamp(14px,4vw,46px);margin:auto}
header{padding-top:29px}
footer{padding-bottom:36px;color:var(--gray);font-size:14px}
h1,h2,h3{font:normal clamp(26px,3vw,34px)/1.13 Georgia,serif;letter-spacing:-.025em;margin:0 0 12px}
h1{font-size:clamp(38px,6vw,69px);margin:18px 0 10px}
h3{font-size:24px}
p{margin:0 0 14px}p:last-child{margin-bottom:0}
a{color:#185681;text-underline-offset:3px}
.flex,.between,nav{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
.between{justify-content:space-between}
.eyebrow{font-size:12px;letter-spacing:.12em;font-weight:750;text-transform:uppercase;color:var(--teal);margin-bottom:12px}
header .eyebrow{margin:0}
.lead,.note,small{color:var(--gray)}
.lead{font-size:17px;max-width:790px}
.note,small{font-size:14px}
button,select,input{border:1px solid #809894;color:var(--ink);border-radius:7px;background:white;padding:8px 12px;font:inherit;min-height:44px}
button{font-weight:650;font-size:15px}
button,summary,select{cursor:pointer}
button:hover,summary:hover{background:var(--green)}
button:disabled{cursor:default;opacity:.55}
:focus-visible{outline:3px solid #2863b2;outline-offset:3px}
nav{margin:22px 0 18px;gap:4px;border-bottom:1px solid #acbeba}
nav button{background:none;padding:11px 17px;border:none;border-radius:0;border-bottom:3px solid transparent;color:var(--gray)}
nav [aria-pressed=true]{border-bottom-color:var(--teal);color:var(--teal);background:#dfede6}
.grid{display:grid;gap:15px;grid-template-columns:repeat(2,minmax(0,1fr))}
article,.paper{background:#fffefa;border:1px solid var(--line);padding:clamp(16px,2.5vw,28px);border-radius:14px;min-width:0;margin-bottom:16px}
.dark{background:var(--ink);color:white;border-color:var(--ink)}
.dark .eyebrow{color:#9fe6cd}
.dark .note,.dark small{color:#c8dce0}
.big{font-size:clamp(40px,5vw,54px);font-weight:640;letter-spacing:-.05em;line-height:1.1}
.metric{display:flex;align-items:center;gap:16px;margin:18px 0;flex-wrap:wrap}
.rule{border-radius:2px;height:10px;background:#e3e9eb;position:relative;margin:7px 0 13px}
.rule i{display:block;height:100%;background:var(--teal);border-radius:2px}
.rule.rel:after{content:none}.rule .base{background:var(--blue)}
.dark .rule{background:#3a505d}
.dark .rule i{background:#92e7c4}
.dark .rule .base{background:#acbfe4}
.rule:after{content:"";height:16px;border-right:2px solid currentColor;position:absolute;top:-3px;left:20%}
.num{font-weight:650}
.ruletext{font-size:15px}
table{border-collapse:collapse;width:100%;font-size:15px}
td,th{padding:10px 6px;text-align:right;border-bottom:1px solid var(--line)}
td:first-child,th:first-child{text-align:left}
th{color:var(--gray);font-size:13px}
td:first-child{font-weight:630}
tbody tr:last-child td{border:0}
td .rule{margin:6px 0 1px;height:6px}
td .rule:after{height:12px}
.fit{background:#e6f2e9}
.call{background:#e7eee9;border-radius:9px;padding:16px;margin:13px 0}
.ledger{display:grid;gap:10px;grid-template-columns:repeat(5,minmax(0,1fr));margin:16px 0}
label{font-size:13px;font-weight:650;color:var(--gray);min-width:0}
label select,label input{font-weight:450;display:block;font-size:16px;margin-top:4px;width:100%;padding:7px 8px}
#calFilters{grid-template-columns:repeat(3,minmax(0,1fr))}
.pager{margin-top:12px}
.pager input{width:80px}
.pager label{display:flex;gap:7px;align-items:center}
details{border-top:1px solid var(--line)}
summary{list-style:none}
summary::-webkit-details-marker{display:none}
.row{display:grid;grid-template-columns:70px 70px 1.3fr 1fr 1fr 66px 22px;align-items:center;gap:9px;padding:12px 6px;font-size:15px}
.row::after{content:"+";font-weight:650}
details[open] .row{background:var(--green)}
details[open] .row:after{content:"−"}
.head,.head:after{font-size:13px;font-weight:650;color:var(--gray);content:""}
.explain{border-left:3px solid var(--teal);padding:16px}
.badge{font-weight:650;font-size:13px;display:inline-block;background:#d9eee7;color:var(--teal);text-align:center;padding:3px 7px;border-radius:5px}
.miss{color:var(--rust);background:#f8e6da}
code{font-family:ui-monospace,monospace}
.chart td{width:27%}
.notice{white-space:pre-line;overflow-wrap:anywhere}
[hidden]{display:none!important}
@media(max-width:840px){
 .grid{grid-template-columns:1fr;gap:0}
 .ledger,#calFilters{grid-template-columns:1fr 1fr}
 .ledger label:last-child{grid-column:1/-1}
 .row{grid-template-columns:55px 47px 1.4fr 1fr 1fr 58px 16px;padding:10px 2px}
 nav{display:grid;grid-template-columns:1fr 1fr}
 nav button{padding:10px 3px}
}
@media(max-width:630px){
 .row{grid-template-columns:1fr 1fr auto 14px;gap:7px}
 .row:after{grid-area:1/4}
 .row .badge{grid-area:1/3}
 .row .q{grid-column:1/3}
 .row .choice{grid-column:3/-1}
 .row .rank{grid-column:1/-1}
 .row .choice:before{content:"Pick "}
 .row .rank:before{content:"Partner rank "}
 .row .item:before{content:"Item "}
 .row .panel:before{content:"Panel "}
 .head{display:none}
 td,th{padding:10px 3px;font-size:13px}
 .explain{padding:10px 4px 10px 8px}
 .explain td,.explain th{font-size:12px}
 .explain .badge{font-size:12px;padding:3px}
 nav button{font-size:14px}
 .cal-table td,.cal-table th{font-size:12px;padding:10px 1px}
 .cal-table .badge{padding:3px;font-size:12px}
 article{padding:14px}
 .ledger select{padding:7px 3px;font-size:15px}
 .pager label{order:3;width:100%;justify-content:center}
 .wide{overflow-x:auto}
}
textarea{width:100%;display:block;resize:vertical;background:#fff;color:var(--ink);padding:10px;font:16px/1.4 system-ui,sans-serif;border:1px solid #8da09c;border-radius:8px;margin:5px 0 16px}
.btn{background:var(--teal);color:white;border-color:var(--teal)}
.btn:hover{background:#005748}
select{max-width:100%}
#hold select{margin-bottom:8px}
#hold .pair{display:flex;flex-wrap:wrap;gap:10px}
#hold .pair label{display:flex;flex-direction:column}
#hold td,#hold th{overflow-wrap:anywhere}
@media(max-width:400px){#hold table td,#hold table th{font-size:12px;padding:8px 2px}}
</style></head><body>
<header><div class="between eyebrow"><div class="flex">
<svg width="37" height="26" viewBox="0 0 37 26" aria-hidden="true"><rect width="37" height="26" rx="5" fill="#142e38"/><path fill="none" stroke="#9fe6cd" stroke-width="3" d="M7 7h21M7 13h14M7 19h18"/></svg>Archive study · 03</div><span>29 December 2026</span></div>
<h1>Matching the archive</h1>
<p class="lead">Can a model use sensory words to pair two reports from the same project? A separate analysis asks how well a person’s recorded confidence predicts a hit.</p>
<nav aria-label="Report sections">
<button data-id="compare" aria-pressed="true">Model results</button>
<button data-id="query" aria-pressed="false">Match explorer</button>
<button data-id="hold" aria-pressed="false">New speakers</button>
<button data-id="calibrate" aria-pressed="false">Confidence</button>
<button data-id="ledger" aria-pressed="false">Trial ledger</button>
<button data-id="try" aria-pressed="false">Try a match</button></nav></header>
<main>
<noscript>Open in a browser with JavaScript enabled. All data are included in this file.</noscript>
<section id="compare"></section><section id="query" hidden></section>
<section id="calibrate" hidden></section><section id="ledger" hidden></section>
<section id="hold" hidden></section><section id="try" hidden></section></main>
<footer><details><summary style="padding:12px 0;font-weight:700">Sources, licenses and data changes</summary>
<p>The <a href="https://huggingface.co/datasets/courtnoski/Farsight-SRV-Transcripts">Farsight collection</a> is credited to Courtney Brown and The Farsight Institute. The training and matching data use filtered sensory terms. Project and slot labels are synthetic.</p>
<p>The caption control derives from <a href="https://doi.org/10.6084/m9.figshare.20103365">Julia Mossbridge’s 2022 dataset</a>, funded by the Bial Foundation, under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> per DataCite. Captions were grouped by target link and filtered to sensory words. The <a href="https://doi.org/10.31156/jaex.24743">published study</a> distinguishes these post-display descriptions from earlier handwritten responses.</p>
<p id="notice" class="notice"></p></details>
<p>Local secondary analysis of public records. No source endorses these findings by implication. No Nuance product was tested. This report does not establish remote perception.</p></footer>
<script>
const D=/* DATA */, C=D.cal, M=D.methods, $=id=>document.getElementById(id);
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pct=x=>(x*100).toFixed(1)+'%', f=x=>x.toFixed(5), signed=(x,n=0)=>(x>0?'+':'')+x.toFixed(n).replace('-','−');
const hit=(q,m)=>q[5][m][1]===1, badge=(yes,a='Hit',b='Miss')=>`<span class="badge ${yes?'':'miss'}">${yes?a:b}</span>`;
const Q=D.groups, titles=['TF-IDF','BGE','BGE-fit','BGE-shuffle','Smol','Smol-fit','Smol-shuffle'];
$('notice').innerHTML=esc(C.attribution).replace(/https:\/\/[^\s]+/g,url=>`<a href="${url}">${url}</a>`);
function compare(rows,m=2){
 const n=rows.length, count=rows.filter(q=>hit(q,m)).length;
 const rr=rows.reduce((a,q)=>a+1/q[5][m][1],0)/n;
 return {count,n,rate:count/n,rr};
}
function paired(rows){
 const gain=rows.filter(q=>hit(q,2)&&!hit(q,1)).length,loss=rows.filter(q=>!hit(q,2)&&hit(q,1)).length;
 return {gain,loss,change:gain-loss};
}
function bar(p,cls=''){return `<div class="rule" aria-hidden="true"><i class="${cls}" style="width:${100*p}%"></i></div>`}
const button=(id,text,task='')=>`<button data-go="${id}" data-task="${task}">${text} →</button>`;
const stats=task=>{
 const a=Q[task],d=paired(a),archive=task==='archive';
 return `<article class="${archive?'dark':''}"><div class="eyebrow">${archive?'Published sessions · 20 projects':'Positive control · 50 image links'}</div>
 <h2>${archive?'Reports filed together':'After seeing the image'}</h2>
 <div class="metric"><strong class="big">${signed(100*d.change/a.length,1)}</strong><div>percentage points<br><small>Fitted BGE minus frozen BGE</small></div></div>
 ${[1,2].map(m=>{const x=compare(a,m);return `<div class="between ruletext"><span>${m===1?'Frozen':'Fitted'} BGE</span><strong>${x.count}/${x.n} · ${pct(x.rate)}</strong></div>${bar(x.rate,m===1?'base':'')}`}).join('')}
 <p class="note">${d.gain} misses became hits. ${d.loss} hits became misses.</p>
 ${button('query','Inspect '+a.length+' choices',task)}</article>`
};
const methodTable=task=>`<article><h3>${task==='archive'?'Published reports':'Post-display captions'}</h3>
<table class="chart"><thead><tr><th>Method</th><th>Hits</th><th>Rate</th><th>MRR</th></tr></thead><tbody>
${M.map((m,i)=>{const a=compare(Q[task],i);return `<tr class="${i===2?'fit':''}"><td>${titles[i]}</td><td>${a.count}/${a.n}</td><td>${pct(a.rate)}${bar(a.rate,i===1?'base':'')}</td><td>${a.rr.toFixed(3)}</td></tr>`}).join('')}</tbody></table></article>`;
$('compare').innerHTML=`<div class="grid">${stats('archive')}${stats('control')}</div>
<p class="note">Every query has five choices. The tick on each bar marks 20%, the uniform guessing rate. A hit pairs two texts under the same project or image link. Repeated comparisons reuse the same material. Results are descriptive.</p>
<div class="grid">${methodTable('archive')}${methodTable('control')}</div>
<p class="note">Mean reciprocal rank (MRR) averages 1 divided by the correct partner’s rank. Higher is better. A rank of 1 earns 1, a rank of 5 earns 0.2.</p>
<div class="grid"><article><h3>Where did BGE change?</h3>
<p class="note">Each archive panel contains five projects and 12 ordered pairs of speaker slots.</p>
<table><thead><tr><th>Panel</th><th>Frozen</th><th>Fitted</th><th>Net hits</th></tr></thead><tbody>
${[1,2,3,4].map(i=>{const a=Q.archive.filter(q=>q[0]===i);return `<tr><td>${i}</td><td>${compare(a,1).count}/${a.length}</td><td>${compare(a,2).count}/${a.length}</td><td>${signed(paired(a).change)}</td></tr>`}).join('')}</tbody></table>
</article><article><h3>What was learned?</h3>
<p>TF-IDF compares words. BGE and Smol use frozen language models. The fitted versions learned a projection from 100 reports across 25 training projects. Shuffled versions used scrambled training labels.</p>
<p class="note">Shared subject matter, prompts or editing could explain a match. The control uses two captions written after seeing an image. Its text and sampling differ. Neither task verifies a report against a hidden physical location.</p></article></div>`;

const select=(id,name,opts)=>`<label>${name}<select id="${id}">${opts.map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select></label>`;
const search=(id,name,tip)=>`<label>${name}<input id="${id}" type="search" autocomplete="off" placeholder="${tip}"></label>`;
const mainTools=(id)=>`<div class="between"><strong id="${id}info" role="status"></strong><button id="${id}clear">Reset filters</button></div>
 <div id="${id}list" style="margin-top:12px"></div>
 <div class="between pager" id="${id}pager"><button id="${id}back">Previous</button><label>Page <input id="${id}page" type="number" min="1" step="1" value="1"><span id="${id}total"></span></label><button id="${id}next">Next</button></div>`;
const results=[['','Any'],['Hit','Hit'],['Miss','Miss']];
$('query').innerHTML=`<article><div class="eyebrow">Five candidates per query</div><h2>Inspect a match</h2>
<p class="note">Open a row to see all five candidate scores. The query gives a group and source slot. Its true partner has the same group label in another slot. A–D represent speakers in the archive. A–B represent caption positions in the control.</p>
<div id="queryFilters" class="ledger">
${select('task','Source',[['archive','Reports'],['control','Captions']])}
${select('method','Method',M.map((k,i)=>[k,titles[i]]))}
${select('panel','Panel',[])}${select('result','Outcome',results)}
${search('find','Item or label','e.g. 42 or P26')}</div>${mainTools('q')}</article>`;
const bands=['Below 1','1 to <1.5','1.5 to <2','2 to <2.5','2.5 or above'];
const perf=C.performance, change=C.brier_model_minus_baseline.training_rate;
$('calibrate').innerHTML=`
<div class="grid"><article class="dark">
<div class="eyebrow">Separate archive · ${C.test_year} holdout</div><h2>Can confidence predict a hit?</h2>
<div class="metric"><strong class="big">${pct(C.test_rate)}</strong><div>recorded hit rate<br><small>${C.test_hits} hits · ${C.test_misses} misses</small></div></div>
<p>One logistic model used the recorded confidence score from ${C.train_n.toLocaleString('en-US')} earlier trials to estimate the probability of a hit. It predicted ${pct(perf.confidence.mean_probability)} on average in the final year.</p>
<p class="note">${C.test_n.toLocaleString('en-US')} trials came from ${C.test_sessions} sessions. The archive cannot establish when confidence was recorded relative to feedback.</p>
${button('ledger','Inspect the trial ledger')}</article>
<article><div class="eyebrow">Probability estimates · Lower loss is better</div><h2>Compared with constant forecasts</h2>
<table><thead><tr><th>Forecast</th><th>Brier</th><th>Log loss</th></tr></thead><tbody>
${[['confidence','Confidence'],['training_rate','Training rate'],['half','Fixed 50%']].map(([k,name])=>`<tr><td>${name}</td><td>${f(perf[k].brier)}</td><td>${f(perf[k].log_loss)}</td></tr>`).join('')}</tbody></table>
<p class="call">Brier difference from training rate <strong>${signed(change.difference,5)}</strong>. The 95% interval runs from ${signed(change.cluster95[0],5)} to ${signed(change.cluster95[1],5)}. ${change.cluster95[0]<=0&&change.cluster95[1]>=0?'It includes zero. The comparison shows no clear advantage.':''}</p>
<p class="note">Brier loss averages squared probability errors. Negative differences favor the confidence model. The interval resamples ${C.components} groups linked by session or feedback day.</p></article></div>
<article><h2>Expected and recorded hits</h2>
<p class="note">Each band uses the original confidence scale. The two bars show percentages from 0 to 100. Small groups permit larger fluctuations.</p>
<table><thead><tr><th>Score</th><th>Hits</th><th>Expected</th><th>Recorded</th></tr></thead><tbody>
${C.reliability.map((r,i)=>`<tr><td>${esc(bands[i])}</td><td>${r.hits}/${r.n}</td><td>${pct(r.predicted)}<div class="rule rel"><i class="base" style="width:${r.predicted*100}%"></i></div></td><td>${pct(r.observed)}<div class="rule rel"><i style="width:${r.observed*100}%"></i></div></td></tr>`).join('')}
</tbody></table>
<p class="note">Greg Kolodziejzyk’s historical record and Adrian Ryan’s session transformation describe the same trials. The analysis concerns recorded correctness. It does not verify original events or establish a mechanism.</p></article>`;
$('ledger').innerHTML=`<article><div class="eyebrow">Associative remote viewing · ${C.test_year}</div>
<h2>Confidence trial ledger</h2>
<p>A recorded hit means the archive lists the original trial as successful. The model predicts a hit at 50% probability or higher. It correctly classified ${C.threshold_correct} of ${C.test_n.toLocaleString('en-US')} outcomes under this threshold.</p>
<p class="note">Probability loss is the main measure. The threshold is an additional diagnostic. IDs give the order in the held-out file.</p>
<div id="calFilters" class="ledger">${select('outcome','Recorded outcome',results)}${select('correct','Model judgment',[['','Any'],['1','Correct'],['0','Incorrect']])}${search('lookup','Exact trial or session ID','e.g. 702')}</div>
${mainTools('c')}</article>`;
function queryRows(){
 const m=M.indexOf($('method').value), task=$('task').value;
 const query=$('find').value.trim().toUpperCase();
 return Q[task].map(([panel,a,b,truth,keys,scores],idx)=>{
 const [pick,rank,order,values]=scores[m],labels=[...order].map(v=>keys[+v]);
 return {panel,a,b,id:idx+1,truth,pick,choice:labels[pick],labels,values,rank,yes:rank===1}
 }).filter(r=>(!$('panel').value||+$('panel').value===r.panel)
 &&(!query||query===String(r.id)||r.truth.includes(query)||r.choice.includes(query))
 &&(!$('result').value||r.yes===($('result').value==='Hit')))
}
function showQuery(r){
 const slots=r.labels.map((key,i)=>({key,i,score:r.values[i]})).sort((a,b)=>b.score-a.score||a.i-b.i);
 // CSV similarities are rounded. Preserve the recorded winning and true ranks.
 const at=(key,index)=>slots.splice(index,0,slots.splice(slots.findIndex(c=>c.key===key),1)[0]);
 at(r.choice,0);at(r.truth,r.rank-1);
 return `<details><summary class="row"><span class="item">${r.id}</span><span class="panel">${r.panel}</span>
 <span class="q"><code>${esc(r.truth)}·${esc(r.a)}</code> → ${esc(r.b)}</span>
 <code class="choice">${esc(r.choice)}</code><span class="rank">${r.rank}/5</span>${badge(r.yes)}</summary>
 <div class="explain"><div class="between"><strong>${esc($('method').value)} · Item ${r.id}</strong><small>True partner ${esc(r.truth)}·${esc(r.b)}</small></div>
 <table><thead><tr><th>Rank</th><th>Candidate</th><th>Similarity</th><th>Status</th></tr></thead><tbody>
 ${slots.map((x,i)=>`<tr class="${x.key===r.truth?'fit':''}"><td>${i+1}</td><td><code>${esc(x.key)}·${esc(r.b)}</code></td><td>${x.score.toFixed(6)}</td><td>${x.key===r.truth?(r.yes?'Picked ✓':'Partner'):i===0?'Picked':'—'}</td></tr>`).join('')}</tbody></table>
 <p class="note">Higher similarity ranks first. Scores can be negative and are rounded here. The first candidate in the original order wins ties.</p></div></details>`;
}
function calRows(){
 const k=$('lookup').value.trim(),a=$('outcome').value,b=$('correct').value;
 return D.trials.filter(([id,s,y,x,p,z])=>(!k||String(id)===k||String(s)===k)&&(!a||(a==='Hit')===!!y)&&(!b||(b==='1')===(y===z)))
}
function list(id,page=1){
 const q=id==='q',rows=q?queryRows():calRows(),n=rows.length, size=q?12:20;
 const pages=Math.max(1,Math.ceil(n/size));
 page=Math.min(pages,Math.max(1,Math.floor(page)||1));
 const offset=(page-1)*size, part=rows.slice(offset,offset+size);
 const hits=rows.filter(r=>q?r.yes:r[2]).length;
 $(id+'info').textContent=`${n} rows · ${hits} ${q?'':'recorded '}hits · ${n-hits} misses`;
 $(id+'page').value=page;$(id+'page').max=pages;
 $(id+'total').textContent=`of ${pages}`;
 $(id+'next').disabled=page===pages;$(id+'back').disabled=page===1;
 $(id+'pager').hidden=!n;
 $(id+'list').innerHTML=!n?'<p>No matches. Try resetting the filters.</p>':q?
 `<div class="row head"><span>Item</span><span>Panel</span><span>Query → slot</span><span>Picked</span><span>Partner rank</span><span>Result</span></div>`+part.map(showQuery).join(''):
 `<div class="wide"><table class="cal-table"><thead><tr><th>Trial</th><th>Session</th><th>Score</th><th>Hit prob.</th><th>Record</th><th>Model</th></tr></thead>
 <tbody>${part.map(([i,s,y,x,p,z])=>`<tr><td>${i}</td><td>${s}</td><td>${x}</td><td>${pct(p)}</td><td>${y?'Hit':'Miss'}</td><td>${badge(y===z,z?'Hit ✓':'Miss ✓',z?'Hit ✗':'Miss ✗')}</td></tr>`).join('')}</tbody></table></div>
 <p class="note">✓ Correct model judgment &nbsp; ✗ Incorrect judgment</p>`;
}
function panels(){
 const n=$('task').value==='archive'?4:10;
 $('panel').innerHTML='<option value="">All</option>'+Array.from({length:n},(_,i)=>`<option>${i+1}</option>`).join('')
}
function reset(id,task='archive'){
 if(id==='q'){$('task').value=task;$('method').value='BGE-fit';$('result').value=$('find').value='';panels()}
 else $('lookup').value=$('outcome').value=$('correct').value='';
 list(id);
}
for(const [id,form] of [['q','queryFilters'],['c','calFilters']]){
 $(form).oninput=e=>{if(e.target.id==='task')panels();list(id)};
 $(id+'clear').onclick=()=>reset(id);
 const go=p=>{list(id,p);$(id+'info').scrollIntoView({block:'start'})};
 $(id+'back').onclick=()=>go(+$(id+'page').value-1);
 $(id+'next').onclick=()=>go(+$(id+'page').value+1);
 $(id+'page').onchange=e=>go(+e.target.value);
 reset(id);
}

const names = {TFIDF:'Word match',BGE:'BGE','BGE-fit':'BGE fitted',Smol:'Smol','Smol-fit':'Smol fitted',uniform:'Equal blend',plain:'Learned blend',augmented:'Cropped blend'};
const T=D.transfer;
$('hold').innerHTML=`
<article><div class="eyebrow">Exploratory follow-up · 25 additional projects</div>
<h2>Do the models transfer to other speakers?</h2>
<p>We tested two more pairs of speaker labels from the same archive. Each project has two reports, and each can be the query. The first three panels use E and F. The other two use G and H.</p>
<p class="note">A larger model learned even scrambled training labels. We therefore tried a smaller one with only two free weights. It blends word overlap, BGE similarity and Smol similarity. One version trains on whole excerpts. Another also compares the first and second halves in all combinations.</p>
<table><thead><tr><th>Method</th><th>E/F<br>/ 30</th><th>G/H<br>/ 20</th><th>Hits<br>/ 50</th><th>Rate</th></tr></thead>
<tbody>${Object.entries(names).map(([k,name])=>`<tr class="${k==='augmented'?'fit':''}"><td>${name}</td><td>${T[k].panels.slice(0,3).reduce((a,b)=>a+b)}</td><td>${T[k].panels.slice(3).reduce((a,b)=>a+b)}</td><td>${T[k].hits}</td><td>${pct(T[k].hits/50)}</td></tr>`).join('')}</tbody></table>
<p class="call">Compared with the equal blend, the cropped version gained ${T.paired.gains} matches and lost ${T.paired.losses}. Both matched ${T.paired.both} queries. Both missed ${T.paired.neither}.</p>
<p class="note">One project has a shorter recording window. After omitting its entire panel, the cropped version matched ${T.augmented.omit_partial}/40, compared with ${T.uniform.omit_partial}/40 for equal weights. This comparison was planned after the earlier result. Shared monitoring and editing can affect the outcome.</p></article>
<article><h3>Inspect a follow-up decision</h3>
<div class="pair">${select('variant','Method',Object.entries(names))}${select('record','Item',D.newrows.slice(0,50).map(r=>[r[1],r[1]+' · '+r[2]+' · '+r[3]+' → '+r[4]]))}</div>
<div id="inspect"></div></article>`;
function transfer(){
 const r=D.newrows.find(row=>row[0]===$('variant').value&&row[1]===Number($('record').value));
 const scores=r[8].split('|').map(Number);
 $('inspect').innerHTML=`<div class="call">${badge(r[2]===r[5])} &nbsp; Selected ${esc(r[5])}. Partner ${esc(r[2])} ranks ${r[6]} of five.</div>`+
 r[7].split('|').map((x,j)=>[x,scores[j]]).sort((a,b)=>b[1]-a[1]).map(([x,y])=>`<div class="between"><strong>${esc(x)}</strong> ${y.toFixed(4)}</div>`).join('');
}
$('variant').value='augmented';$('variant').onchange=transfer;$('record').onchange=transfer;transfer();
const demo=['A wide stretch of rough ground. Water flowing near rocks and green trees.','A red moving light above a long road. Metal and glass.','An orange glow above a black mountain, smoke rising upward.','A wide river flowing near rocks. Green trees and water.','Dark sky above tall buildings and bright lights.','Heavy white snow covering rocky hills and ice.'];
const filters={original:'First 48 words',mask:'First 48 · mask negation',full:'All sensory words',full_mask:'All · mask negation'};
$('try').innerHTML=`
<article><div class="eyebrow">Offline practice · Lexical baseline</div>
<h2>Match one report to five alternatives</h2>
<p>Try the word matcher trained on 100 archived reports. Enter descriptions only. Omit names, IDs and the answer key. Your text stays in this tab. The model gives more weight to less common sensory words. Compare the original filter with three experimental alternatives.</p>
${select('filtermethod','Training and scoring filter',Object.entries(filters))}
<p class="note">Masking drops a term immediately after “no”, “not”, “without” or “never”. This simple rule can miss the meaning of a sentence.</p>
<label>Query report<textarea id="report0" rows="3" maxlength="12000"></textarea></label>
<div class="grid">${[1,2,3,4,5].map(i=>`<label>Candidate ${i}<textarea id="report${i}" rows="3" maxlength="12000"></textarea></label>`).join('')}</div>
<div class="flex"><button class="btn" id="score">Rank descriptions</button><button id="example">Load example</button><button id="wipe">Clear</button></div>
<div id="live-score" aria-live="polite"></div>
<p class="note">This uses TF-IDF on English words from the archive, without the neural models. A high score reflects shared vocabulary. Similarity can be misleading for negation or synonyms. No target is inferred from an identifier alone.</p></article>
<article><h3>Does the filter change the outcome?</h3>
<p>We refit word weights for each filter on the same 100 reports. Each row shows correct matches on the same two sets of questions. These experiments followed inspection of both sets.</p>
<table><thead><tr><th>Filter</th><th>Original<br>/ 240</th><th>Other speakers<br>/ 50</th></tr></thead><tbody>
${Object.entries(filters).map(([key,label])=>`<tr><td>${label}</td><td>${D.ablation[key].archive.hits}</td><td>${D.ablation[key].transfer.hits}</td></tr>`).join('')}</tbody></table>
<p class="note">All words means every dictionary match within the sampled window. Longer excerpts helped in both comparisons. Confirm that finding on new projects before choosing a filter.</p></article>`;
const vocab=new Set(D.vocabulary);
function vector(text){
 const count=new Map();
 const mode=$('filtermethod').value, weights=D.lexical[mode], tokens=text.toLowerCase().match(/[a-z]+/g)||[];
 let matches=0;
 for(let j=0;j<tokens.length;j++){
  const w=tokens[j];if(!vocab.has(w))continue;
  if(++matches>48&&!mode.includes('full'))break;
  if(mode.includes('mask')&&['no','not','never','without'].includes(tokens[j-1]))continue;
  count.set(w,(count.get(w)||0)+1);
 }
 const v=weights.terms.map((w,j)=>count.has(w)?weights.idf[j]*(1+Math.log(count.get(w))):0);
 const n=Math.hypot(...v);return n?v.map(y=>y/n):null;
}
function rank(){
 const v=demo.map((_,j)=>vector($('report'+j).value));
 const empty=v.findIndex(z=>!z);
 if(empty>=0){$('live-score').innerHTML='<p class="call">Add at least one recognized descriptive word to '+(empty?'candidate '+empty:'the query')+'.</p>';return}
 const s=v.slice(1).map((r,i)=>[i+1,r.reduce((a,b,j)=>a+b*v[0][j],0)]).sort((a,b)=>b[1]-a[1]);
 const top=s[0][1];
 $('live-score').innerHTML=`<p class="call">${!top?'No shared terms.':Math.abs(top-s[1][1])<1e-10?'Tied top choices.':'Highest similarity · Candidate '+s[0][0]}</p>`+
 s.map(([i,y])=>`<div class="between">Candidate ${i}<strong>${y.toFixed(3)}</strong></div><div class="rule rel"><i style="width:${100*y}%"></i></div>`).join('');
}
$('example').onclick=()=>{demo.forEach((t,i)=>$('report'+i).value=t);rank()};
$('wipe').onclick=()=>{demo.forEach((_,i)=>$('report'+i).value='');$('live-score').textContent=''};
$('try').oninput=()=>$('live-score').textContent='';
$('filtermethod').onchange=()=>{if($('report0').value)rank()};
$('score').onclick=rank;
document.querySelectorAll('[data-id],[data-go]').forEach(b=>b.onclick=()=>{
 const id=b.dataset.id||b.dataset.go;
 if(b.dataset.task)reset('q',b.dataset.task);
 document.querySelectorAll('main section').forEach(s=>s.hidden=s.id!==id);
 document.querySelectorAll('[data-id]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.id===id)));
 if(b.dataset.go){const nav=document.querySelector('[data-id="'+id+'"]');nav.focus({preventScroll:true});nav.closest('nav').scrollIntoView()}
});
</script></body></html>"""


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    build(args.source, args.destination)
