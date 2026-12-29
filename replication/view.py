"""Compile the scored replication into a single offline HTML file.

    python replication/view.py RUN OUTPUT.html

Uses scored CSVs and summaries. Run the scorers first to verify the underlying
receipts. This viewer never opens a key, prediction log, or model checkpoint.
"""
import argparse
import csv
import json
from pathlib import Path

SCENES = ["desert dunes", "glacier valley", "erupting volcano", "city at night", "forest waterfall"]
LETTERS = "ABCDE"


def rows(path, challenge=False):
    out = []
    with path.open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            view = r["view"] if challenge else "blind"
            neutral = view.startswith("neutral")
            menu = r["order"]
            if sorted(menu) != list("01234") or r["chosen"] != SCENES[int(menu[LETTERS.index(r["letter"])])]:
                raise ValueError("Invalid menu or choice")
            if neutral:
                if r["target"] or r["result"]:
                    raise ValueError("Neutral row unexpectedly scored")
            elif (r["target"] != SCENES[int(menu[LETTERS.index(r["target_letter"])])]
                  or r["result"] != ("Hit" if r["target"] == r["chosen"] else "Miss")):
                raise ValueError("Check target and hit flags")
            probs = [float(r["p_"+letter]) for letter in LETTERS]
            if abs(sum(probs)-1) > .00001 or min(probs) < 0:
                raise ValueError("Expected normalized A–E probabilities")
            raw = r["greedy"]
            out.append(dict(code=r["code"], mode=r.get("mode", ""), view=view,
                            cue=r.get("cue", ""), menu=menu, pick=r["letter"],
                            target=r["target_letter"], prob=probs,
                            token=raw[1:] if raw.startswith("'") else raw))
    if len(out) != (120 if challenge else 200) or len({(r["code"], r["view"]) for r in out}) != len(out):
        raise ValueError("Missing or duplicate decisions")
    return out


def build(run, output):
    def read(name):
        return json.loads((run / name).read_text(encoding="utf-8"))

    blind = read("blind-summary.json")
    challenge = read("challenge-summary.json")
    transfer = read("transfer.json")
    decisions = rows(run / "blind-results.csv") + rows(run / "challenge-results.csv", True)
    for key, report in [("blind", blind), ("original", challenge["original"]), ("rotated", challenge["rotated"])]:
        subset = [r for r in decisions if r["view"] == key]
        if len(subset) != report["n"] or sum(r["pick"] == r["target"] for r in subset) != report["hits"]:
            raise ValueError("CSV disagrees with summary for " + key)
    data = dict(scenes=SCENES, rows=decisions,
                blind={k: blind[k] for k in ("hits", "n", "rate", "p", "interval95",
                       "modes", "greedy", "brier", "log_loss", "mean_max_prob", "targets",
                       "choices", "letters")},
                transfer={k: transfer[k] for k in ("scores", "training_p", "old_only",
                          "new_only", "both", "neither", "lookup_expected_hits",
                          "blind_holm", "training_holm")},
                paired=challenge["paired"], neutral=challenge["neutral"]["mean_max_prob"],
                original=challenge["original"]["hits"], rotated=challenge["rotated"]["hits"])
    if (run / "stress.json").exists() or (run / "stress.csv").exists():
        with (run / "stress.csv").open(encoding="utf-8", newline="") as stream:
            cases = list(csv.DictReader(stream))
        stress = read("stress.json")
        if (len(cases) != stress["n"] or len(cases) != 40
                or sum(c["exclusion"] == c["decoy"] for c in cases) != stress["excluded_named"]):
            raise ValueError("Check stress-test rows and report")
        data.update(cases=cases, stress=stress)
    if (run / "repair.json").exists() or (run / "repair.csv").exists():
        with (run / "repair.csv").open(encoding="utf-8", newline="") as stream:
            examples = list(csv.DictReader(stream))
        methods = ("plain_clean", "augmented_clean", "plain_exclusion",
                   "augmented_exclusion", "structured", "bad_metadata")
        report = read("repair.json")
        if (len(examples) != 40 or len({r["item"] for r in examples}) != 40
                or any(r["target"] == r["decoy"] for r in examples)):
            raise ValueError("Expected 40 distinct repair items with false alternatives")
        for method in methods:
            if (sum(r[method] == r["target"] for r in examples) != report[method]["hits"]
                    or sum(r[method] == r["decoy"] for r in examples) != report[method]["decoy"]):
                raise ValueError("Repair outcomes disagree with summary for " + method)
        data.update(repair={k: report[k] for k in (*methods, "word_overlap_count")},
                    examples=examples)
    if (run/'layout-summary.json').exists():
        data['layout']=read('layout-summary.json')
    if (run/'projection-summary.json').exists():
        data['proj']=read('projection-summary.json')
        with (run/'projection-results.csv').open(encoding='utf-8',newline='') as f:
            projection=list(csv.DictReader(f))
        if len(projection)!=250:
            raise ValueError('Expected 50 groups of five captions')
        data['panels']=[]
        for i in range(0,250,5):
            g=projection[i:i+5]
            if len(set(r['target'] for r in g))!=1 or len(set(r['excluded'] for r in g))!=5:
                raise ValueError('Projection group mismatch')
            data['panels'].append(dict(text=g[0]['text'],target=g[0]['target'],
                cells=[[SCENES.index(r[k]) if r[k] else -1 for k in ('excluded','plain','augmented','projected')] for r in g]))
    data['token_ok']=sum(r['token'].strip() in list(LETTERS) for r in decisions[200:])
    if (run/'format-summary.json').exists():
        result=read('format-summary.json')
        with (run/'format-results.csv').open(encoding='utf8',newline='') as f:
            added=list(csv.DictReader(f))
        index={(r["code"],r["view"]):r for r in added}
        for row in decisions[200:]:
            if row['target']:
                info=index[row['code'],row['view']]
                if info['order']!=row['menu'] or info['target_letter']!=row['target']:
                    raise ValueError('Bad format pairing')
                row['prefill']=[info['letter'],info['greedy']]
        if len(index)!=80 or len(added)!=80:
            raise ValueError('Expected 80 formatting checks')
        data['fmt']=result
    bundle = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    art = (Path(__file__).resolve().parents[1] / "lab/art.js").read_text(encoding="utf-8")
    html = PAGE.replace("/* ART */", art).replace("/* RESULTS */", bundle.replace("<", r"\u003c"))
    if len(html.encode("utf-8")) >= 350000:
        raise ValueError("Viewer exceeds size limit")
    output.write_text(html, encoding="utf-8", newline="\n")


PAGE = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Five scenes, two tests · Local model replication</title>
<style>
:root{--ink:#152f33;--soft:#496063;--line:#d7dfd9;--teal:#086957;--blue:#386494;--rust:#963f21;--cream:#f4f4ed;--white:#fffefa;--pale:#e0eee7}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;font-variant-numeric:tabular-nums;background:var(--cream)}
header,main,footer{max-width:1164px;margin:auto;padding:0 clamp(16px,4vw,48px)}
header{padding-top:28px}
button,input,select{font:inherit;color:inherit;min-height:44px;border:1px solid #8ea5a1;border-radius:7px;padding:7px 12px;background:var(--white);max-width:100%}
button,select,summary{cursor:pointer}
button:hover,summary:hover,select:hover{background:var(--pale)}
button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #14669e;outline-offset:3px}
button{font-weight:650}
p{margin:0 0 12px}
h1,h2,h3{font-family:Georgia,"Times New Roman",serif;font-weight:normal;line-height:1.08;letter-spacing:-.025em;margin:0 0 12px}
h1{font-size:clamp(39px,6vw,67px);margin:21px 0 9px}
h2{font-size:clamp(27px,3vw,35px)}
h3{font-size:24px}
small,.note,.meta{font-size:14px;color:var(--soft)}
.meta,.eyebrow{font-weight:750;text-transform:uppercase;letter-spacing:.12em;font-size:12px}
.eyebrow{color:var(--teal);margin-bottom:11px}
.flex,.between,.brand{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
.between{justify-content:space-between}
.brand{gap:10px}
.lead{color:var(--soft);max-width:800px;font-size:17px}
nav{margin:23px 0 20px;display:flex;gap:6px;border-bottom:1px solid #aabcb6}
nav button{border:0;border-radius:0;border-bottom:3px solid transparent;background:none;color:var(--soft);padding:10px 17px}
nav button[aria-pressed=true]{color:var(--teal);border-color:var(--teal);background:#e3ede5}
main{min-height:65vh}
.grid,.gallery{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-bottom:16px}
.card,.group{background:var(--white);padding:clamp(17px,2.35vw,28px);border:1px solid var(--line);border-radius:14px;min-width:0}
.group{margin-bottom:16px}
.card{display:flex;flex-direction:column}
.card p:last-child,.group p:last-child{margin-bottom:0}
.dark{background:var(--ink);color:var(--white);border-color:var(--ink)}
.dark .eyebrow{color:#a5e6c9}
.dark .note,.dark small{color:#cfdfdb}
.big{font-size:clamp(45px,5vw,60px);line-height:1;font-weight:580;letter-spacing:-.05em}
.metric{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:10px 0}
.matrix{display:grid;grid-template-columns:repeat(25,minmax(0,1fr));gap:3px;margin:15px 0}
.matrix i{display:block;height:10px;background:#456164;border-radius:2px}
.matrix .on{background:#9ce9bc}
.verdict{border-top:1px solid #b4c5c06b;padding-top:14px;margin-top:auto}
.action{display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:15px;margin-top:12px;background:transparent;border-color:currentColor;width:100%}
.dark button:hover{background:#305051}
.rule{height:10px;border-radius:2px;background:#e4eae6;overflow:hidden;margin:6px 0 12px}
.rule span{display:block;background:var(--teal);height:100%}
.rule .old{background:var(--blue)}
.gallery{grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin-top:16px}
.gallery figure{margin:0}
.gallery svg{width:100%;height:auto;display:block;border-radius:6px}
figcaption{font-size:14px;font-weight:700;margin-top:7px}
.line{display:flex;align-items:center;gap:11px;font-size:14px}
.line .rule{flex:1;margin:6px 0}
.line strong{min-width:26px;text-align:right}
table{width:100%;border-collapse:collapse;font-size:15px}
th,td{text-align:right;padding:10px 5px;border-bottom:1px solid var(--line);vertical-align:middle;font-weight:500}
th:first-child,td:first-child{text-align:left}
th{font-size:13px;color:var(--soft);font-weight:650}
tr:last-child td{border-bottom:0}
td:first-child{font-weight:650}
.pairs{display:grid;grid-template-columns:repeat(4,1fr);background:var(--pale);padding:12px;gap:10px;border-radius:8px;margin:8px 0 18px}
.pairs strong{font-size:25px;display:block;font-weight:600}
.pairs div{line-height:1.3;color:var(--teal);font-size:14px}
.symbol{display:inline-block;background:var(--teal);width:10px;height:10px;border-radius:2px;margin-right:5px}
.symbol.old{background:var(--blue)}
.neutral{display:grid;grid-template-columns:1.7fr 1fr 68px;align-items:center;gap:14px;border-bottom:1px solid var(--line);padding:13px 0;font-size:15px}
.neutral :last-child{text-align:right}
.neutral .flex{gap:6px}
.tile{width:28px;display:inline-block;text-align:center;border-radius:4px;font-weight:700;background:var(--pale);color:var(--teal)}
.filters{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}
label{font-size:13px;font-weight:700;color:var(--soft);min-width:0}
label select,label input{display:block;width:100%;margin-top:5px;color:var(--ink);font-size:16px;font-weight:450}
.double{grid-column:span 2}
#counts{font-weight:650;margin:0}
.records{margin:15px 0}
.records details{border-top:1px solid var(--line)}
summary{list-style:none}
summary::-webkit-details-marker{display:none}
.row{display:grid;grid-template-columns:80px 1.35fr 1fr 1fr 63px 69px 18px;gap:12px;align-items:center;padding:12px 5px;font-size:14px}
.row::after{content:"+";font-size:20px}
.col::after{content:""}
.col{color:var(--soft);font-size:13px;font-weight:650}
details[open] .row{background:var(--pale)}
details[open] .row::after{content:"−"}
.tag{font-weight:650;background:var(--pale);color:var(--teal);padding:4px 8px;border-radius:6px;text-align:center;font-size:13px}
.Miss{color:var(--rust);background:#fceade}
.Open{background:#eeeee6;color:var(--soft)}
code{font:600 15px ui-monospace,monospace;overflow-wrap:anywhere}
.detail{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:16px;border-left:3px solid var(--teal)}
.detail .line span:first-child{min-width:142px}
footer{padding-top:12px;padding-bottom:40px;font-size:14px;color:var(--soft)}
[hidden]{display:none!important}
@media(max-width:920px){
 .row{grid-template-columns:70px 1fr 1fr 1fr 55px 60px 16px;gap:7px}
 .neutral{grid-template-columns:1fr 1fr 64px}
 .detail{grid-template-columns:1fr}
}
@media(max-width:760px){
 .grid{grid-template-columns:1fr}
 nav{display:grid;grid-template-columns:1fr 1fr;gap:2px}
 nav button{font-size:15px;padding:8px 5px}
 .gallery{grid-template-columns:repeat(2,1fr)}
 .filters,.pairs{grid-template-columns:1fr 1fr}
 .neutral{grid-template-columns:1fr auto;gap:6px}
 .neutral :first-child{grid-column:1/-1}
 .row{grid-template-columns:1fr auto auto 15px;gap:7px 10px;padding:12px 0}
 .row code{grid-area:1/1}
 .row .tag{grid-area:1/2}
 .row .pr{grid-area:1/3}
 .row::after{grid-area:1/4}
 .row .clue,.row .pick,.row .truth{grid-column:1/-1}
 .pick::before{content:"Choice · ";color:var(--soft)}
 .truth::before{content:"Target · ";color:var(--soft)}
 .col{display:none}
 .detail{padding:10px 3px 10px 9px}
 .detail .line span:first-child{min-width:0;flex:1.8}
 .detail .line{gap:6px}
 table{font-size:14px}
 .lead{font-size:16px}
 header{padding-top:19px}
 .brand{width:100%}
}
@media(max-width:430px){.gallery{gap:15px 10px}.neutral .flex{gap:3px}.tile{width:23px}.filters{gap:10px 6px}label select{padding:7px 4px;font-size:15px}.pairs{gap:12px}.card,.group{padding:15px}th,td{padding:9px 2px}.action{font-size:14px}th{font-size:12px}.matrix{gap:2px}}
.repair-table{table-layout:fixed;margin-bottom:14px}
.repair-table th:first-child{width:35%}
.repair-table th:nth-child(2){width:23%}
.repair-table tr.divider td{border-top:2px solid #b3c3bb}
.repair-table{table-layout:fixed;overflow-wrap:anywhere}.repair-table .rule{height:6px;margin:4px 0 1px}
.repair-table .tag{display:inline-block}
#repair-text{border-left:3px solid var(--teal);padding:9px 14px;margin:14px 0;background:#f2f6f1}
@media(max-width:440px){.repair-table .tag{font-size:12px;padding:3px 5px}.repair-table td{font-size:13px}}
@media(max-width:580px){
 #prefix table{table-layout:fixed;overflow-wrap:anywhere} #prefix table th{font-size:11px} #prefix table th:first-child{width:24%} #prefix table td{font-size:13px} #prefix table th{padding:6px 1px;letter-spacing:-.03em}
 #project-focus .repair-table thead{position:absolute;width:1px;height:1px;clip-path:inset(50%)}
 #project-focus .repair-table,#project-focus .repair-table tbody,#project-focus .repair-table tr{display:block;width:100%}
 #project-focus .repair-table tr{margin:12px 0 20px}
 #project-focus .repair-table td{display:flex;align-items:center;justify-content:space-between;gap:9px;padding:7px 2px}
 #project-focus .repair-table td:first-child{background:#e7ece6;padding:8px}
 #project-focus .repair-table td:before{content:attr(data-caption);flex-shrink:0;font-weight:650;text-align:left}
 #project-focus .repair-table td .tag{font-size:13px}
}
</style>
</head><body>
<header>
<div class="between meta"><div class="brand">
<svg aria-hidden="true" width="38" height="27" viewBox="0 0 38 27"><rect width="38" height="27" rx="5" fill="#152f33"/><path d="M3 23L14 7L21 16L27 11L35 23Z" fill="#a5e6c9"/><circle cx="28" cy="6" r="3" fill="#ffd491"/></svg>
Local model study · 02</div><span>29 December 2026</span></div>
<h1>Five scenes, two tests</h1>
<p class="lead">Can a model match a hidden scene from a code alone? When it gets a written clue, does changing the training examples improve its choices?</p>
<nav aria-label="Study sections">
<button data-panel="overview" aria-pressed="true">Overview</button>
<button data-panel="training" aria-pressed="false">Training</button>
<button data-panel="shifts" aria-pressed="false">Menu shifts</button>
<button data-panel="explore" aria-pressed="false">Trial explorer</button>
</nav>
</header>
<main>
<noscript>Enable JavaScript in a local browser to inspect the bundled results. No network access is needed.</noscript>
<section id="overview" aria-label="Overview"></section>
<section id="training" aria-label="Training" hidden></section>
<section id="shifts" aria-label="Menu shifts" hidden></section>
<section id="explore" aria-label="Trial explorer" hidden></section>
</main>
<footer>Local inference on synthetic text. No Nuance product, person or live remote-viewing session was tested. The blind inference program received no target key or images. The study used a local commitment under one operator. This does not establish independent custody.</footer>
<script>
/* ART */
const D=/* RESULTS */, B=D.blind, T=D.transfer, P=D.paired, N=T.scores.BGE, S=D.scenes, L='ABCDE';
const $=id=>document.getElementById(id), esc=x=>String(x).replace(/[&<>"']/g,s=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
const pct=x=>(100*x).toFixed(1)+'%', num=x=>Number(x).toFixed(3);
const pv=x=>x===0?'= 0':x<.001?'&lt; 0.001':'= '+Number(x).toFixed(4);
const words=x=>x.charAt(0).toUpperCase()+x.slice(1);
const change=x=>x>0?'+'+x:String(x).replace('-','−');
const chosen=(r,l=r.pick)=>l?S[+r.menu[L.indexOf(l)]]:'';
const outcome=r=>!r.target?'Open':r.pick===r.target?'Hit':'Miss';
const conf=r=>Math.max(...r.prob);
const bar=(p,cls='')=>`<div class="rule" aria-hidden="true"><span class="${cls}" style="width:${100*p}%"></span></div>`;
const flow=(name,x,n,cls='')=>`<div class="line"><span>${name}</span>${bar(x/n,cls)}<strong>${x}</strong></div>`;
const action=(panel,text,group='')=>`<button class="action" data-go="${panel}" data-group="${group}">${text}<span aria-hidden="true">→</span></button>`;
const pairs=values=>`<div class="pairs">${Object.entries(values).map(([name,n])=>`<div><strong>${n}</strong>${name}</div>`).join('')}</div>`;
const comp=(label,n,cls='')=>`<div class="between"><span>${label}</span><strong>${n}/40 · ${pct(n/40)}</strong></div>${bar(n/40,cls)}`;
const diff=N.new100-N.old100;
const blindText=T.blind_holm<=.05?'Blind accuracy exceeded 20% after adjustment. This result needs independent replication and checks for information leakage.':'The test did not establish above-chance accuracy. Small effects remain possible.';
const trainText=T.training_holm<=.05?'The two training sets differed after adjustment on this sample.':'The paired test did not establish a difference after adjustment.';

$('overview').innerHTML=`
<div class="grid">
 <article class="card dark">
  <div class="eyebrow">01 &nbsp; Qwen3.5-2B · Code only</div>
  <h2>Blind accuracy</h2>
  <div class="metric"><strong class="big">${pct(B.rate)}</strong><div>${B.hits} hits · ${B.n-B.hits} misses<br><small>20% expected by chance</small></div></div>
  <div class="matrix" aria-hidden="true">${D.rows.slice(0,200).map(r=>`<i class="${outcome(r)==='Hit'?'on':''}"></i>`).join('')}</div>
  <p class="note">One square per trial. Light squares mark hits.<br>Exact 95% interval · ${B.interval95.map(pct).join(' to ')}</p>
  <div class="verdict">${blindText}<br><small>Holm-adjusted p ${pv(T.blind_holm)}</small></div>
  ${action('explore','Inspect all 200 trials','blind')}
 </article>
 <article class="card">
  <div class="eyebrow">02 &nbsp; BGE · Supplied clues</div>
  <h2>Changing the training text</h2>
  <div class="metric"><strong class="big">${change(diff)}</strong><div>change in correct matches<br><small>Same 40 test descriptions</small></div></div>
  ${comp('100 short phrases',N.old100,'old')}${comp('100 sentences',N.new100)}
  <div class="verdict">${trainText}<br><small>Holm-adjusted p ${pv(T.training_holm)}</small></div>
  ${action('training','Compare four methods')}
 </article>
</div>
<p class="note">These tests use different inputs. Qwen received an independent six-digit code and five names. BGE classified written clues. Neither model saw a hidden answer or picture. No Nuance system was involved.</p>
<article class="group">
 <h2>Which scenes did Qwen choose?</h2>
 <p class="note">Blind trials only. Each name appeared 40 times in every letter position. The illustrations are a guide for readers.</p>
 <div class="flex note"><span><i class="symbol"></i>Chosen</span> <span><i class="symbol old"></i>Hidden target</span></div>
 <div class="gallery">${S.map((s,i)=>`<figure><div aria-hidden="true">${renderCard({category:'scene',variant:i,seed:0})}</div><figcaption>${words(s)}</figcaption>${flow('Pick',B.choices[s],Math.max(...Object.values(B.choices),...Object.values(B.targets)))}${flow('True',B.targets[s],Math.max(...Object.values(B.choices),...Object.values(B.targets)),'old')}</figure>`).join('')}</div>
</article>
<div class="grid">
 <article class="card">
 <h3>Letter preferences</h3>${[...L].map(l=>flow(l,B.letters[l],200)).join('')}
 <p>The fixed rule “always A” would have scored <strong>${D.rows.filter(r=>r.view==='blind'&&r.target==='A').length}/200</strong> on this draw. This comparison was added after scoring.</p>
 <p class="note">The highest score among A–E determined each choice. The unrestricted first token was a valid letter on ${B.greedy.valid}/200 trials. ${B.greedy.agreed} of those agreed with the restricted choice. A single token is only the start of an answer.</p>
 ${action('shifts','See what happens when names move')}
 </article>
 <article class="card">
 <h3>Accuracy and confidence</h3>
 <p class="note">Analytical wording produced ${B.modes.Analytical.hits}/100 hits. First-impression wording produced ${B.modes.Intuitive.hits}/100. This comparison is descriptive.</p>
 <table aria-label="Blind probability scores"><thead><tr><th>Measure</th><th>Qwen</th><th>Uniform</th></tr></thead>
 <tbody><tr><td>Mean top probability</td><td>${pct(B.mean_max_prob)}</td><td>20%</td></tr>
 <tr><td>Brier score</td><td>${num(B.brier)}</td><td>0.800</td></tr>
 <tr><td>Log loss</td><td>${num(B.log_loss)}</td><td>1.609</td></tr></tbody></table>
 <p class="note">Probabilities are conditional on the five letters. Lower losses are better. Brier sums squared errors across five classes. Log loss uses natural logarithms.</p>
 </article>
</div>
<article class="group"><h3>How to read the two tests</h3>
<p>An exact one-sided binomial test compared Qwen’s total with the 20% chance rate (raw p ${pv(B.p)}). Its two-sided 95% interval is unadjusted. BGE’s exact two-sided McNemar test compared which clues changed from correct to incorrect and vice versa (raw p ${pv(T.training_p)}).</p>
<p class="note">Holm adjustment controls the chance of any false positive at 5% across these two planned tests. All other comparisons and filtered subsets are descriptive. The 40 synthetic sentences share an author and five concepts, limiting generalization.</p></article>`;
const names={BGE:'BGE-base-en-v1.5',FLAN:'FLAN-T5-small',Smol:'SmolLM2-135M-Instruct',TFIDF:'TF-IDF · words and characters'};
$('training').innerHTML=`
<article class="group"><div class="eyebrow">Primary comparison · BGE</div><h2>Which descriptions changed the result?</h2>
<p>The same frozen encoder and classifier rule saw 100 labeled examples per training set. Both classifiers then read the same 40 new descriptions, eight per scene.</p>
${pairs({'Both correct':T.both,'Phrases only':T.old_only,'Sentences only':T.new_only,'Both wrong':T.neither})}
<p>${trainText} <strong>Holm-adjusted p ${pv(T.training_holm)}</strong></p>
<p class="note">Only the ${T.new_only+T.old_only} pairs with different correctness contribute to the exact test. Wording, length and detail changed together. Any difference measured here applies to these particular training sets.</p></article>
<h2>Four ways to represent the clues</h2>
<p class="note">Each method selected the class whose average training vector was most similar to the test vector after centering and normalization. The mixed set combines the first two rows in each panel. All bars use 40 test examples.</p>
<div class="grid">${Object.keys(names).map(k=>{
const m=T.scores[k];
return `<article class="card"><h3>${names[k]}</h3>
${comp('100 phrases',m.old100,'old')}${comp('100 sentences',m.new100)}
${comp('200 phrases',m.old200,'old')}${comp('200 mixed',m.mixed200)}
<p class="note">${change(m.new100-m.old100)} correct decisions after replacing 100 phrases with sentences.</p></article>`}).join('')}</div>
<article class="group"><h3>A simple vocabulary check</h3>
<p>Matching the first four letters of content words against training clues and scene names yields <strong>${Number(T.lookup_expected_hits.toFixed(2))} expected hits out of 40</strong> with ties shared equally. When no word matches, every scene gets one fifth of the credit.</p>
<p class="note">TF-IDF can still match shorter character patterns. New phrasing alone cannot demonstrate transfer to unfamiliar scene categories. These scores measure interpretation of supplied information.</p>
${action('shifts','Compare Qwen on the same 40 clues')}</article>`;
if(D.stress){
 const X=D.stress;
 $('training').querySelector('article').insertAdjacentHTML('afterend',`
 <article class="group" id="negation"><div class="eyebrow">Exploratory · BGE trained on 100 sentences</div>
 <h2>What changes when we add “not”?</h2>
 <p>A second sentence named an incorrect scene. In one version it contradicted the clue. In the other, it correctly ruled out that scene. The classifier had to choose one scene each time.</p>
 ${pairs({'Chose the named scene when affirmed':X.affirmed_named,'Chose it when excluded':X.excluded_named,'Changed choice across versions':X.polarity_changed_choice,'Lost a correct match after exclusion':X.exclusion_lost_clean_hit})}
 <p class="note">All counts use the same 40 clues. The classifier correctly matched ${X.clean_hits} original clues. After exclusion it correctly matched ${X.exclusion_hits}. The conflicting version has no unique correct reading.</p>
 <div class="between">
 <label>Explore a clue<select id="case">${D.cases.map((c,i)=>`<option value="${i}">${esc(c.id)} · ${esc(words(c.target))}</option>`).join('')}</select></label>
 <div class="flex"><button id="back">Previous</button><button id="next">Next</button></div></div>
 <div id="comparison" aria-live="polite" style="margin-top:16px"></div>
 <p class="note">The original sentence stays fixed. Only one word separates the two additions. This checks how one similarity classifier reacts to that word, with no inference about general language comprehension.</p></article>`);
 function inspect(step=0){
  const i=(+$('case').value+step+X.n)%X.n, c=D.cases[i];$('case').value=String(i);
  $('comparison').innerHTML=`<p><strong>Original clue</strong> · ${esc(c.clean_text)}<br><small>Target · ${esc(words(c.target))} &nbsp; / &nbsp; Original choice · ${esc(words(c.clean))}</small></p>
   <div class="grid">${['affirmative','exclusion'].map(k=>`<div class="card" style="background:var(--cream)">
   <div class="eyebrow">${k==='affirmative'?'Conflicting addition':'Truthful exclusion'}</div>
   <p>${esc(c[k+'_text'].slice(c.clean_text.length)).replace(' not ',' <strong style="color:var(--rust)">not</strong> ')}</p>
   <div style="margin-top:auto">Choice · <strong>${esc(words(c[k]))}</strong><br><small>${c[k]===c.decoy?'Selected the named scene':c[k]===c.target?'Selected the target':'Selected another scene'}</small></div>
   </div>`).join('')}</div>`;
 }
 $('case').onchange=()=>inspect();$('back').onclick=()=>inspect(-1);$('next').onclick=()=>inspect(1);inspect();
}
if(D.repair){
 const R=D.repair, cases=D.examples;
 const conditions={plain_clean:'Clue only',augmented_clean:'Clue only',plain_exclusion:'Exclusion in text',augmented_exclusion:'Exclusion in text',structured:'Trusted field',bad_metadata:'False field'};
 const changed=cases.filter(c=>c.plain_exclusion!==c.augmented_exclusion);
 const first=changed[0]||cases[0];
 ($('negation')||$('training').querySelector('article')).insertAdjacentHTML('afterend',`
 <article class="group" id="repair">
 <div class="eyebrow">Exploratory follow-up · 40 new BGE cases</div>
 <h2>Did training on exclusions help?</h2>
 <p>Adding 100 examples with exclusions to the original 100 reduced selections of the ruled-out scene from <strong>${R.plain_exclusion.decoy} to ${R.augmented_exclusion.decoy}</strong>. Both classifiers matched <strong>${R.plain_exclusion.hits}/40</strong> clues with a written exclusion. On clues alone, matches fell from ${R.plain_clean.hits} to ${R.augmented_clean.hits}.</p>
 <p class="note">All ${R.word_overlap_count} new clues shared content words with training material. These cases test familiar vocabulary. The picker starts at the first of ${changed.length} changed answers with written exclusions, cases ${changed.map(c=>esc(c.item)).join(' and ')}. Both changes replaced one error with another.</p>
 <div class="between"><label>Compare the same clue across methods<select id="repair-case">${cases.map((c,i)=>`<option value="${i}" ${c===first?'selected':''}>${esc(c.item)} · ${esc(words(c.target))}</option>`).join('')}</select></label>
 <div class="flex"><button id="repair-back">Previous</button><button id="repair-next">Next</button></div></div>
 <div id="repair-focus" aria-live="polite"></div>
 <p class="note"><strong>The trusted field gives privileged information.</strong> An operator removes a known wrong option from the original clue’s choices. Random guessing among the remaining four gives 25%. The field bypasses language interpretation. When it removes the true answer instead, every choice must be wrong.</p>
 </article>`);
 function selectRepair(step=0){
  const i=(+$('repair-case').value+step+cases.length)%cases.length,c=cases[i];$('repair-case').value=String(i);
  $('repair-focus').innerHTML=`<div id="repair-text">${esc(c.description)} <strong>${esc(c.extended.slice(c.description.length))}</strong><br><small>Target · ${esc(words(c.target))} &nbsp; / &nbsp; Ruled out · ${esc(words(c.decoy))}</small></div>
   <table class="repair-table" aria-label="Overall hits and selected case predictions"><thead><tr><th>Input and training</th><th>Hits / 40</th><th>Choice on case ${esc(c.item)}</th></tr></thead>
   <tbody>${Object.entries(conditions).map(([k,name],j)=>`<tr class="${j===2||j===4?'divider':''}"><td>${name}<br><small>${k.startsWith('augmented')?'Augmented':'Plain'}</small></td><td>${R[k].hits}/40${bar(R[k].hits/40,j%2?'':'old')}</td><td><span class="tag ${c[k]===c.target?'Hit':'Miss'}">${esc(words(c[k]))} · ${c[k]===c.target?'Hit':'Miss'}</span></td></tr>`).join('')}</tbody></table>`;
 }
 $('repair-case').onchange=()=>selectRepair();$('repair-back').onclick=()=>selectRepair(-1);$('repair-next').onclick=()=>selectRepair(1);selectRepair();
}
if(D.proj){
 const G=D.proj,methods=['plain','augmented','projected'],labels=['Original','Added exclusions','Projection'];
 $('repair').insertAdjacentHTML('afterend',`
 <article class="group" id="projection"><div class="eyebrow">Second follow-up · 50 new descriptions</div>
 <h2>Can paired examples reduce distraction?</h2>
 <p>We learned how adding an exclusion moved the training examples in BGE’s representation. The projection removes the five strongest directions of that change. It takes only text as input.</p>
 <p class="note">Each new description appears alone and with four different valid exclusions. Count these as 50 groups. ${G.shared_word} of the 50 share words with training. The last column counts selections of the very scene the text rules out.</p>
 <table><thead><tr><th>Training</th><th>Clean<br>/ 50</th><th>Excluded in text<br>/ 200</th><th>Chose excluded<br>/ 200</th></tr></thead>
 <tbody>${methods.map((m,j)=>`<tr><td>${labels[j]}</td><td>${G[m].clean_hits}</td><td>${G[m].extension_hits}</td><td>${G[m].decoy_selected}</td></tr>`).join('')}</tbody></table>
 <p>On the extended descriptions the projection recovered ${G.projected.recovered} correct choices and lost ${G.projected.lost}. The estimated change was ${(G.projected.difference*100).toFixed(1)} percentage points. The 95% bootstrap interval was ${G.projected.bootstrap95.map(x=>(100*x).toFixed(1)).join(' to ')} points.</p>
 <label>Compare all four exclusions<select id="project-case">${D.panels.map((g,j)=>`<option value="${j}">${j+1} · ${esc(words(g.target))}</option>`).join('')}</select></label>
 <div id="project-focus" aria-live="polite"></div></article>`);
 function panel(){
 const g=D.panels[+$('project-case').value];
 $('project-focus').innerHTML=`<p>${esc(g.text)}<br><small>Intended scene · ${esc(words(g.target))}</small></p>
 <table class="repair-table"><thead><tr><th>Ruled out</th><th>Original</th><th>Added exclusions</th><th>Projection</th></tr></thead>
 <tbody>${g.cells.map(row=>`<tr>${row.map((v,k)=>`<td data-caption="${['Ruled out','Original','Added exclusions','Projection'][k]}">${k?`<span class="tag ${S[v]===g.target?'Hit':'Miss'}">${esc(S[v])} · ${S[v]===g.target?'Hit':'Miss'}</span>`:esc(v<0?'None':S[v])}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
 }
 $('project-case').onchange=panel;panel();
}
const neutral=new Map();
for(const r of D.rows.filter(r=>r.view.startsWith('neutral'))){
 if(!neutral.has(r.code))neutral.set(r.code,[]);
 neutral.get(r.code).push(r)
}
$('shifts').innerHTML=`
<article class="group"><div class="eyebrow">Qwen3.5-2B · Descriptive control</div>
<h2>Does the choice follow the scene or the letter?</h2>
<p>Each of 40 descriptions appeared twice. The second menu shifted every scene to a different letter. Treat the two responses as a single pair.</p>
<p class="verdict"><strong>How to read these choices</strong><br>Qwen began with a single valid letter on ${D.token_ok}/120 prompts with descriptions, including the neutral controls. The scores below force a choice among A–E using their relative probabilities. They do not describe complete answers.</p>
${comp('Original menu',D.original,'old')}${comp('Shifted menu',D.rotated)}
${pairs({'Correct twice':P.both,'Original only':P.original_only,'Shifted only':P.rotated_only,'Wrong twice':P.neither})}
<div class="grid"><div><div class="metric"><strong class="big">${pct(P.same_scene/40)}</strong></div><strong>${P.same_scene}/40 kept the same scene</strong></div>
<div><div class="metric"><strong class="big">${pct(P.same_letter/40)}</strong></div><strong>${P.same_letter}/40 kept the same letter</strong></div></div>
<p class="note">A consistent scene can still be wrong. A repeated letter here always selects a different scene. Letter and display position remain linked.</p>
${action('explore','Inspect the 40 pairs','paired')}</article>
<article class="group"><div class="eyebrow">Eight descriptions · Five rotations each</div>
<h2>When there is no correct answer</h2>
<p>Mean top probability was <strong>${pct(D.neutral)}</strong> across these 40 neutral prompts. The model still had to choose a letter. These rows contribute no hits or misses.</p>
<p class="note">Letters run from the starting menu through four shifts. The last column counts distinct scenes selected across the five views.</p>
${[...neutral.values()].map(g=>`<div class="neutral"><div>${esc(g[0].cue)}</div><div class="flex">${g.sort((a,b)=>a.view.localeCompare(b.view)).map(r=>`<span class="tile">${r.pick}</span>`).join('')}</div><strong>${new Set(g.map(r=>chosen(r))).size} / 5</strong></div>`).join('')}
${action('explore','Inspect neutral prompts','neutral')}</article>`;
if(D.fmt){
 const F=D.fmt;
 const groups=[...new Set(D.rows.filter(r=>r.view==='original').map(r=>r.code))];
 $('shifts').querySelector('article').insertAdjacentHTML('afterend',`
 <article class="group" id="prefix"><div class="eyebrow">Exploratory · Same 40 descriptions</div>
 <h2>What if we start the answer?</h2>
 <p>We supplied <code>The answer is **</code> at the start of the reply. This follow-up was chosen after seeing the first-token issue. Only the answer opening changed.</p>
 <table><thead><tr><th>Menu</th><th>Before</th><th>After</th><th>Valid letters</th><th>Strict hits</th></tr></thead>
 <tbody>${['original','rotated'].map((name,i)=>`<tr><td>${i?'Shifted':'First'}</td><td>${i?D.rotated:D.original}</td><td>${F[name].hits}</td><td>${F[name].greedy.valid}</td><td>${F[name].strict_hits}</td></tr>`).join('')}</tbody></table>
 <p class="note">Each row has 40 descriptions. Before and after show hits using the highest-scoring letter. Strict scoring accepts only a correct unrestricted first token. The prefilled answers kept the same scene for ${F.same_scene}/40 pairs.</p>
 <label>Compare both menus<select id="format-case">${groups.map(c=>`<option value="${c}">${c} · ${esc(words(chosen(D.rows.find(r=>r.code===c),D.rows.find(r=>r.code===c).target)))}</option>`).join('')}</select></label>
 <div id="format-focus" aria-live="polite"></div></article>`);
 function pair(){
  const chosenRows=['original','rotated'].map(v=>D.rows.find(r=>r.code===$('format-case').value&&r.view===v));
  $('format-focus').innerHTML=`<p>${esc(chosenRows[0].cue)}</p><div class="grid">${chosenRows.map((r,i)=>`<div class="card"><h3>${i?'Shifted':'Original'} menu</h3>
  <p class="note">Earlier first token · <strong>${esc(JSON.stringify(r.token))}</strong><br>Prefilled first token · <strong>${esc(JSON.stringify(r.prefill[1]))}</strong></p>
  <p>Earlier choice · ${r.pick} · ${esc(chosen(r))}<br>Prefilled · ${r.prefill[0]} · ${esc(chosen(r,r.prefill[0]))}</p>
  <strong>Target · ${r.target} · ${esc(chosen(r,r.target))}</strong></div>`).join('')}</div>`;
 }
 $('format-case').onchange=pair;pair();
}
if(D.layout){
 const a=D.layout.Analytical,b=D.layout.Intuitive;
 $('shifts').insertAdjacentHTML('beforeend',`
 <article class="group"><div class="eyebrow">Exploratory · One code, no target</div>
 <h2>What happens when A moves off the first line?</h2>
 <p>We rotated the printed letters and scene names independently. Each combination appeared once in each position. Both instructions used the same 25 menus. The bars count choices across the 50 presentations.</p>
 <div class="grid"><div><h3>Printed letter</h3>${[...L].map(l=>flow(l,a.letter[l]+b.letter[l],50)).join('')}</div>
 <div><h3>Line on the menu</h3>${[1,2,3,4,5].map(i=>flow(i,a.line[i]+b.line[i],50,'old')).join('')}</div></div>
 <p class="note">The two instructions picked the same scene in ${D.layout.agree.scene}/25 layouts. These responses concern a single code, and an unusual menu can change how a prompt is read. No correct answer was assigned.</p></article>`);
}
const choices=(id,label,options,cls='')=>`<label class="${cls}">${label}<select id="${id}">${options.map(([value,name])=>`<option value="${value}">${name}</option>`).join('')}</select></label>`;
const bins=[['blind','Blind · 200'],['paired','Both menus · 80'],['original','Original · 40'],['rotated','Shifted · 40'],['neutral','Neutral · 40'],['all','All rows · 320']];
$('explore').innerHTML=`<div class="group">
<div class="eyebrow">Qwen3.5-2B · Individual decisions</div>
<h2>Trial explorer</h2>
<p class="note">Open a row for the menu and five probabilities. Codes identify matched prompts. Only blind prompts included the code in the model input. Neutral rows are unscored.</p>
<form class="filters" id="filters">
${choices('dataset','Trials',bins)}
${choices('result','Outcome',[['','Any'],['Hit','Hit'],['Miss','Miss'],['Open','Unscored']])}
${choices('mode','Blind wording',[['','Any'],['Analytical','Analytical'],['Intuitive','First impression']])}
${choices('letter','Selected letter',[['','Any'],...[...L].map(l=>[l,l])])}
${choices('target','Hidden target',[['','Any scene'],...S.map(s=>[s,words(s)])],'double')}
<label class="double">Find a code or clue<input id="find" type="search" placeholder="Type to filter" autocomplete="off"></label>
</form>
<div class="between"><p role="status" id="counts"></p><button id="clear">Reset filters</button></div>
<div class="records"><div class="row col"><span>Code</span><span>Prompt</span><span>Choice</span><span>Target</span><span>Top P</span><span>Result</span></div><div id="decisions"></div></div></div>`;
const promptLabel=r=>r.view==='blind'?(r.mode==='Intuitive'?'First impression':'Analytical'):r.view==='original'?'Original':r.view==='rotated'?'Shifted':'Neutral '+(+r.view.slice(-1)+1);
function detail(r){
 return `<div><p>${r.view==='blind'?'Hidden scene '+r.code+'. '+(r.mode==='Intuitive'?'Use first impressions without analysis.':'Compare alternatives analytically.'):esc(r.cue)}</p>
 <p class="note">First unrestricted token <code>${esc(JSON.stringify(r.token))}</code><br>Probabilities are normalized over A–E only.</p></div>
 <div>${[...L].map((l,j)=>`<div class="line"><span>${l} · ${words(chosen(r,l))}</span>${bar(r.prob[j],l===r.pick?'':'old')}<strong>${pct(r.prob[j])}</strong></div>`).join('')}</div>`
}
function render(){
 const g=$('dataset').value,any=g==='all',blind=g==='blind',none=g==='neutral',q=$('find').value.trim().toLowerCase();
 for(const [id,off] of [['mode',!any&&!blind],['target',none],['result',none]]){
  $(id).disabled=off;if(off)$(id).value=''
 }
 const ok=(key,x)=>!$(key).value||$(key).value===x;
 let hits=0,misses=0;
 const rows=D.rows.filter(r=>(any||g===r.view||g==='paired'&&['original','rotated'].includes(r.view)||none&&r.view.startsWith('neutral'))
  &&ok('result',outcome(r))&&ok('letter',r.pick)&&ok('target',chosen(r,r.target))&&ok('mode',r.mode)&&(r.code.includes(q)||r.cue.toLowerCase().includes(q)));
 rows.sort((a,b)=>a.code.localeCompare(b.code)||a.view.localeCompare(b.view));
 $('decisions').innerHTML=rows.map((r,i)=>{
  const tag=outcome(r);hits+=tag==='Hit';misses+=tag==='Miss';
  return `<details><summary class="row"><code>${esc(r.code)}</code>
   <span class="clue">${promptLabel(r)}${r.cue?'<br><small>'+esc(r.cue)+'</small>':''}</span>
   <span class="pick">${r.pick} · ${words(chosen(r))}</span>
   <span class="truth">${r.target?r.target+' · '+words(chosen(r,r.target)):'None'}</span>
   <span class="pr">${pct(conf(r))}</span><span class="tag ${tag}">${tag==='Open'?'N/A':tag}</span></summary>
   <div class="detail" id="d${i}"></div></details>`
 }).join('')||'<p>No matching trials. Clear a filter to see more.</p>';
 $('counts').textContent=`${rows.length} rows · ${hits} hits · ${misses} misses`+(rows.length-hits-misses?` · ${rows.length-hits-misses} unscored`:'');
 document.querySelectorAll('#decisions details').forEach((d,i)=>d.ontoggle=()=>{if(d.open)d.lastElementChild.innerHTML=detail(rows[i])});
}
function reset(g='blind'){$('filters').reset();$('dataset').value=g;render()}
$('filters').oninput=render;
$('filters').onsubmit=e=>e.preventDefault();
$('clear').onclick=()=>reset('all');
function show(id,go=false){
 document.querySelectorAll('main section').forEach(s=>s.hidden=s.id!==id);
 document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.panel===id)));
 if(go){const b=document.querySelector('button[data-panel="'+id+'"]');b.focus({preventScroll:true});b.closest('nav').scrollIntoView({block:'start'})}
}
document.querySelectorAll('[data-panel]').forEach(b=>b.onclick=()=>show(b.dataset.panel));
document.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>{if(b.dataset.group)reset(b.dataset.group);show(b.dataset.go,true)});
render();
</script></body></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.run, args.output)
