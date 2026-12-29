const by=id=>document.getElementById(id), main=by('main'), keys=Object.keys(types);
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const opt=(x,t=x)=>'<option value="'+esc(x)+'">'+esc(t)+'</option>';
const typeOptions=()=>opt('all','All 10 categories')+keys.map(k=>opt(k,types[k])).join('');
let playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,changed=false;
const message=t=>{by('msg').textContent=t;if(t)by('msg').scrollIntoView({block:'nearest'})};
function guard(fn){return async e=>{message('');try{await fn(e)}catch(err){message(err.message||String(err))}}}
function act(id,fn){by(id).onclick=guard(fn)}
const lead=(title,sub,extra='')=>'<div class="lead"><div><h1>'+title+'</h1><p>'+sub+'</p></div>'+extra+'</div>';
function save(name,obj){
 const isBlob=obj instanceof Blob;
 const url=URL.createObjectURL(isBlob?obj:new Blob([JSON.stringify(obj)],{type:'application/json'}));
 const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000)
}
function svg(item,t=0){
 const {category:c,variant:v}=item;
 if(Object.hasOwn(artNames,c))return renderCard(item,t);
 let body='';
 if(c==='grid'){
  for(let i=0;i<5;i++){
   body+='<text x="'+(108+36*i)+'" y="21">'+('ABCDE'[i])+'</text><text x="70" y="'+(57+36*i)+'">'+(i+1)+'</text>';
   for(let j=0;j<5;j++)body+='<rect x="'+(92+36*j)+'" y="'+(35+36*i)+'" rx="4" width="32" height="32" fill="'+(i*5+j===v?'#c64921':'#c8ddd6')+'"/>'
  }
 }else if(c!=='color'){
  const text=describe(item);
  body='<text x="180" y="124" dominant-baseline="middle" font-family="Georgia" font-size="'+Math.min(94,410/text.length)+'">'+esc(text)+'</text>'
 }
 return '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="240" viewBox="0 0 360 240" fill="#143737" font-family="sans-serif" font-weight="bold" text-anchor="middle"><rect width="360" height="240" fill="'+(c==='color'?palette[v][1]:'#f4ecde')+'"/>'+body+'</svg>'
}
function source(item,t=0){return 'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg(item,t))}
function card(item,no,label=''){
 check(typeof item.category==='string'&&Object.hasOwn(types,item.category)&&Number.isInteger(item.seed)&&Number.isInteger(item.variant),'Invalid item.');
 const motion=item.category==='motion'?' data-motion="'+item.variant+'-'+item.seed+'"':'';
 const coord=label?'<span class="coord">'+esc(label.slice(0,3))+' · '+esc(label.slice(3))+'</span>':'';
 return '<figure><img alt="Candidate '+(no+1)+'" class="art" src="'+source(item)+'"'+motion+'>'+coord+'</figure>'
}
setInterval(()=>{
 if(!playing||document.hidden)return;
 document.querySelectorAll('img[data-motion]').forEach(img=>{const [variant,seed]=img.dataset.motion.split('-').map(Number);
  img.src=source({category:'motion',variant,seed},(Math.floor(performance.now()/100)%24)/24)})
},100);
function toggleMotion(btn){playing=!playing;btn.textContent=playing?'Pause motion':'Play motion'}
const motionButton=()=>'<button id="move">'+(playing?'Pause motion':'Play motion')+'</button>';
function lab(){
 main.innerHTML=lead('Blind image trials','Explore concealed targets and test the scoring rules with two scripted guessers.','<span class="tag">Simulation only</span>')+
 '<div class="two"><section><h2>Run a simulation</h2><label>Target set<select id="cats">'+typeOptions()+'</select></label><label>Test condition<select id="control">'+opt('null','Independent guesses')+opt('fixed','Always pick the first slot')+opt('leak','Inject clues for A · Analyze')+opt('perfect','Reveal all answers to scripts')+'</select></label><p class="help" id="explain"></p>'+
 '<div class="flex"><label style="flex:1">Random seed<input type="number" id="seed" min="0" max="4294967295" value="20261229"></label><button style="align-self:end" id="randomize">New seed</button></div><button class="primary fill" id="run">Run 200 paired trials →</button><p class="help">400 scripted answers · 5 options · 20% chance<br>Emma and Nora are never contacted.</p></section>'+
 '<section><div class="flex between"><h2>Target studio</h2><button id="fresh">Shuffle examples ↻</button></div><div class="picks" id="picks">'+keys.map(k=>'<button data-pick="'+k+'">'+types[k]+'</button>').join('')+'</div><div id="pictures" class="examples"></div>'+
 '<div class="flex between"><span class="tag" id="kind"></span><div class="flex"><label class="flex"><input style="width:auto;margin:0;min-height:1rem;accent-color:#07564e" type="checkbox" checked id="coords"> Show code</label><span id="animation"></span></div></div><p id="tip" class="help"></p></section></div>'+
 '<div id="result"></div><details><summary>How do I collect actual answers?</summary><p>Use Custody on a separate device to make a sealed study, then transfer only its operator file. Never show sample images during a real call. Open Protocol for roles and scoring rules.</p></details>';
 const explain=()=>{by('explain').textContent=({null:'Each script chooses independently, without access to the answer.',fixed:'Both scripts pick the first slot every time. Uniform targets should still yield about 20%.',leak:'On 30% of A’s analytical trials, supply the true slot. Its expected accuracy rises to 44%.',perfect:'This control supplies every correct slot. A working scorer should return 400 hits.'})[by('control').value]};
 explain();by('control').onchange=explain;
 let category='scene',items,id;
 const display=()=>{
  by('pictures').innerHTML=items.map((it,i)=>card(it,i,by('coords').checked?id:'')).join('');
  document.querySelectorAll('[data-pick]').forEach(b=>{b.classList.toggle('active',b.dataset.pick===category);b.setAttribute('aria-pressed',String(b.dataset.pick===category))});
  by('kind').textContent=types[category]+' · Practice';
  by('tip').textContent=({symbol:'Repeating triples from 111 to 999 form a separate pool, sometimes called divine or angel numbers. No special property is assumed.',grid:'Locate the red square on a five-by-five grid. The small corner label is a separate random code shared by all five alternatives.',motion:'Each loop lasts 2.4 seconds. Download the first practice animation as a GIF or silent video.',number:'Each option is a distinct three-digit integer from 100 through 999. Repeating digits are allowed by chance.'})[category]||'The corner code is unrelated to the pictures. It is identical across the five alternatives. A real study makes a fresh draw.';
  by('animation').innerHTML=category==='motion'?motionButton()+' <button id="gif">GIF</button> <button id="video">Video</button>':'';
  if(category==='motion'){
    act('move',e=>toggleMotion(e.target));
    for(const key of ['gif','video'])act(key,async e=>{const btn=e.target;btn.disabled=true;btn.textContent='Rendering…';
      try{const blob=await (key==='gif'?cardGif:cardVideo)(items[0]);save('Practice.'+(key==='gif'?'gif':'webm'),blob)}
      finally{btn.disabled=false;btn.textContent=key==='gif'?'GIF':'Video'}})
  }
 };
 function preview(){items=examples(category,random);id=String(100000+random(900000));display()}
 by('picks').onclick=e=>{if(e.target.dataset.pick){category=e.target.dataset.pick;preview()}};
 by('coords').onchange=display;act('fresh',preview);preview();
 by('cats').onchange=e=>{if(e.target.value!=='all'){category=e.target.value;preview()}};
 act('randomize',()=>by('seed').value=random(4294967296));
 act('run',()=>{
   const seed=by('seed').valueAsNumber;check(Number.isInteger(seed)&&seed>=0&&seed<4294967296,'Choose a whole seed between 0 and 4294967295.');
   const selected=by('cats').value==='all'?keys:[by('cats').value],control=by('control').value;
   report(simulation(seed,selected,control),{sim:true,seed,control,categories:selected});
   by('result').scrollIntoView()
 })
}
function pct(x){return (100*x).toFixed(1)+'%'}
function prob(p){return p<.0001?'<0.0001':p.toFixed(4)}
function signed(v){return(v>0?'+':'')+(v*100).toFixed(1)+' pp'}
function csvCell(x){
 let s=String(x??'');if(/^\s*[+=@-]/.test(s))s="'"+s;
 return '"'+s.replaceAll('"','""')+'"'
}
function report(rows,settings){
 const {sim}=settings, names=sim?['A','B']:['Emma','Nora'],a=results(rows);
 const title=sim?'Simulation · '+settings.control+' · seed '+settings.seed:'Recorded run · '+esc(settings.id);
 const out=by('result');
 out.innerHTML='<section><div class="flex between"><div><small>'+title+'</small><h2>'+a.hits+' hits · '+a.misses+' misses</h2></div><div class="flex"><button id="csv">All trials · CSV</button><button id="json">Full JSON</button></div></div><div class="tiles">'+a.cells.map((c,i)=>'<div class="tile"><small>'+names[Math.floor(i/2)]+' / '+c.mode+'</small><strong>'+c.hits+'%</strong><div>'+c.hits+' of 100 · '+c.misses+' misses</div><div class="bar"><i style="width:'+c.hits+'%"></i></div><p class="help">95% CI '+c.interval95.map(v=>Math.round(v*100)+'%').join('–')+'<br>Adjusted p '+esc(prob(c.pHolm))+'</p></div>').join('')+'</div>'+
 '<p class="help">Orange marks 20% chance. Each cell has 100 assignments. The exact 95% intervals are unadjusted. '+(sim?'These are scripted checks only.':'Refusals and confirmed silence count as misses.')+'</p>'+
 '<div class="cols"><div><h3>'+names[0]+' minus '+names[1]+'</h3><p>'+signed(a.personaTest.difference)+' · adjusted p '+esc(prob(a.personaTest.pHolm))+'</p></div><div><h3>Analytical minus first impression</h3><p>'+signed(a.modeTest.difference)+' · adjusted p '+esc(prob(a.modeTest.pHolm))+'</p></div></div>'+
 '<details><summary>Breakdown by type and test assumptions</summary><div class="scroll"><table><thead><tr><th>Target</th><th>Hits / replies</th><th>'+names[0]+' analytical</th><th>'+names[0]+' first</th><th>'+names[1]+' analytical</th><th>'+names[1]+' first</th></tr></thead><tbody>'+
 keys.filter(k=>rows.some(r=>r.category===k)).map(k=>{const subset=rows.filter(r=>r.category===k),t=x=>x.filter(r=>r.hit).length+' / '+x.length;
 return '<tr><td>'+types[k]+'</td><td>'+t(subset)+'</td>'+a.cells.map((c,j)=>'<td>'+t(subset.filter(x=>x.persona===names[Math.floor(j/2)]&&x.mode===c.mode))+'</td>').join('')+'</tr>'}).join('')+'</tbody></table></div><p>Differences use percentage points. The paired persona comparison uses exact McNemar. Mode labels are permuted among pairs inside each category. Holm adjustments cover two comparisons and four separate one-sided cell screens in distinct families. Type rows are descriptive.</p></details></section>'+
 '<section><div class="flex between"><h2>Trial ledger</h2><span class="tag" id="matches"></span></div><div class="flex"><select aria-label="Filter result" id="outcome">'+opt('','Hits and misses')+opt('Hit')+opt('Miss')+'</select><select id="who" aria-label="Filter persona">'+opt('','Both')+names.map(n=>opt(n)).join('')+'</select><select id="how" aria-label="Filter instruction">'+opt('','Both instructions')+opt('Analyze')+opt('Intuitive')+'</select><select id="which" aria-label="Filter category">'+typeOptions()+'</select><input aria-label="Search code or words" id="query" placeholder="Search code or words"></div>'+
 '<div class="scroll"><table><thead><tr><th>Code</th><th>Source</th><th>Type</th><th>Answer</th><th>Target</th><th>Outcome</th><th>View</th></tr></thead><tbody id="ledger"></tbody></table></div><div class="flex between"><button id="prev">← Previous</button><span id="range"></span><button id="next">Next →</button></div></section>';
 const info=sim?{...a,personas:a.personas.map((p,i)=>({...p,persona:names[i]})),cells:a.cells.map((c,i)=>({...c,persona:names[Math.floor(i/2)]}))}:a;
 if(sim){const t=info.personaTest;info.personaTest={AOnly:t.emmaOnly,BOnly:t.noraOnly,difference:t.difference,p:t.p,pHolm:t.pHolm}}
 const file=sim?'SIMULATION-'+settings.control+'-'+settings.seed:'Recorded-'+settings.id;
 act('json',()=>save(file+'.json',{settings,summary:info,rows}));
 act('csv',()=>{
  const records=[['origin','control','seed','seq','id','persona','mode','category','status','response','target_label','target_slot','chosen_slot','rank','result','source'],
   ...rows.map((r,i)=>[sim?'SIMULATION':'recorded',settings.control,settings.seed,i+1,r.id,r.persona,r.mode,r.category,r.status,r.response,describe(r.group.items[r.target]),r.target+1,r.choice==null?'':r.choice+1,r.rank,r.hit?'Hit':'Miss',r.source])];
  save(file+'.csv',new Blob([records.map(x=>x.map(csvCell).join(',')).join('\r\n')],{type:'text/csv'}))
 });
 let page=0;
 function fill(){
  const chosen=rows.map((r,i)=>[r,i]).filter(([r])=>(!by('outcome').value||by('outcome').value===(r.hit?'Hit':'Miss'))&&(!by('who').value||r.persona===by('who').value)&&(!by('how').value||r.mode===by('how').value)&&(by('which').value==='all'||r.category===by('which').value)&&[r.id,r.response,describe(r.group.items[r.target])].join(' ').toLowerCase().includes(by('query').value.toLowerCase()));
  by('matches').textContent=chosen.length+' records';by('prev').disabled=page===0;by('next').disabled=12*(page+1)>=chosen.length;
  by('range').textContent=chosen.length?(page*12+1)+'–'+Math.min(12*(page+1),chosen.length)+' of '+chosen.length:'No matches';
  by('ledger').innerHTML=chosen.slice(page*12,page*12+12).map(([r,i])=>'<tr><td>'+esc(r.id)+'</td><td>'+r.persona+' · '+r.mode+'</td><td>'+types[r.category]+'</td><td>'+esc((r.response||r.status).slice(0,90))+'</td><td>'+esc(describe(r.group.items[r.target]))+'</td><td class="'+(r.hit?'good':'bad')+'">'+(r.hit?'Hit':'Miss')+'</td><td><button data-row="'+i+'">View</button></td></tr>').join('')
 }
 for(const k of ['outcome','who','how','which','query'])by(k).oninput=()=>{page=0;fill()};
 act('prev',()=>{page--;fill()});act('next',()=>{page++;fill()});fill();
 by('ledger').onclick=e=>{
  if(!e.target.hasAttribute('data-row'))return;
  const r=rows[Number(e.target.dataset.row)],d=by('inspect');
  d.innerHTML='<div class="flex between"><small>'+title+'</small><button id="close">Close ×</button></div><h2>'+r.persona+' · '+r.mode+' · '+(r.hit?'Hit':'Miss')+'</h2><p>'+esc(r.response||r.status)+'</p><div class="grid">'+r.group.items.map((it,j)=>'<div>'+card(it,j,r.id)+'<b>'+esc(describe(it))+'</b><p class="help">'+(j===r.target?'Target ':'')+(r.choice===j?'· Pick ':'')+(r.ranking?.length?'· Rank '+(1+r.ranking.indexOf(j)):'')+'</p></div>').join('')+'</div><p>Target rank '+(r.rank||'unranked')+' · '+esc(r.id)+' · '+types[r.category]+'</p>';
  d.showModal();act('close',()=>d.close())
 }
}
const upload=(id,label,multiple=false)=>'<label>'+label+'<input type="file" accept=".json,application/json" id="'+id+'" '+(multiple?'multiple':'')+'></label>';
async function file(f){check(f&&f.size<12000000,'Select a valid local study file under 12 MB.');return JSON.parse(await f.text())}
async function loadFiles(el){
 const out={};
 for(const f of by(el).files){const obj=await file(f);check(typeof obj.type==='string'&&obj.type.startsWith('BV1-')&&!Object.hasOwn(out,obj.type.slice(4)),'Use one file of each required kind.');out[obj.type.slice(4)]=obj}
 return out
}
function download(id,data){save(data.type+'-'+id.slice(0,8)+'.json',data)}
function vault(){
 main.innerHTML=lead('Separate custody','Use an independent custodian’s offline device. Anyone holding the key and vault can access targets. Keep both away from the operator and judge.')+
 '<div class="cols"><section><small>01 / Before recording</small><h2>Seal the targets</h2><p>Prepare 200 sets of five visual targets. Select one per set in advance. Both personas get the same code and instruction for each pair.</p><label>Design<select id="design">'+typeOptions()+'</select></label><button class="primary" id="make">Create a new study</button><div id="created"></div></section>'+
 '<section><small>02 / After recording</small><h2>Prepare blind judging</h2><p>Verify the original receipt and the independent timestamp for the locked responses. Select the four files together. Only the resulting ballot goes to the judge.</p>'+upload('package','Vault, key, receipt and replies',true)+'<button id="prepare">Save masked ballot</button><div id="ready"></div></section></div>'+
 '<section style="margin-top:1rem"><small>03 / After judging</small><h2>Open results</h2><p>Confirm the judge’s final timestamp independently. Add the ranked file to the previous four files. A successful check reveals the full ledger on this device.</p>'+upload('everything','Vault, key, receipt, replies and ranked file',true)+'<button id="unseal" class="primary">Verify and reveal</button></section><div id="result"></div>';
 act('make',async()=>{
  const c=by('design').value;
  by('make').disabled=true;
  const a=await launch(c==='all'?keys:[c]);
  by('design').disabled=true;const list=['roster','receipt','vault','key'],saved=new Set();
  by('created').innerHTML='<p class="help">Save all four files before leaving. Transfer only Operator. Keep the key separately on encrypted offline storage. Timestamp the receipt with an independent witness.</p><div class="picks" style="margin:1rem 0">'+list.map((k,i)=>'<button id="save'+k+'">'+['Operator','Receipt','Vault','Key'][i]+'</button>').join('')+'</div><small>Study '+a.receipt.id+'</small><p class="help">Design commitment</p><code>'+a.receipt.designHash+'</code>';
  changed=true;
  list.forEach(k=>act('save'+k,e=>{download(a.receipt.id,a[k]);saved.add(k);e.target.classList.add('soft');changed=saved.size<4}))
 });
 function verify(f){check(f.sealed&&f.key&&f.receipt&&f.replies,'Select the sealed, key, receipt and replies JSON files together.')}
 act('prepare',async()=>{
  const f=await loadFiles('package');verify(f);
  const ballot=await makeBallot(f.sealed,f.key,f.receipt,f.replies);
  download(ballot.id,ballot);by('ready').textContent='Ballot created. Verify masking before transfer. No answer key is included.'
 });
 act('unseal',async()=>{
  const f=await loadFiles('everything');verify(f);check(f.ranked,'Add the final ranked file.');
  const rows=await reveal(f.sealed,f.key,f.receipt,f.replies,f.ranked);
  report(rows,{sim:false,id:f.receipt.id,designHash:f.receipt.designHash,replyLock:f.replies.lock,judgeLock:f.ranked.judgeLock});by('result').scrollIntoView()
 })
}
function record(){
 main.innerHTML=lead('Record first replies','Open the operator file or a saved checkpoint on a dedicated device. This form cannot make calls, activate a camera, or access hidden images.')+
 '<div id="voiceTool"></div><section>'+upload('operator','Operator or progress file')+'<p id="loaded"></p></section><div id="recording"></div>';
 voiceDesk.mount();
 by('operator').onchange=guard(async()=>{
  const f=await file(by('operator').files[0]),resume=f.type==='BV1-progress',roster=resume?f.roster:f;
  await validPlan(roster);check(!resume||f.id===roster.id,'Checkpoint and roster belong to different studies.');
  const rows=resume?f.rows:roster.plan.map(p=>({seq:p.seq,status:'unrun',response:'',source:''}));
  const kinds={unrun:'Unrun',response:'First description',refusal:'Refusal or no guess',silence:'Verified silence',blocked:'Could not deliver',missing:'Missing evidence'};
  check(Array.isArray(rows)&&rows.length===400&&rows.every((r,i)=>r&&r.seq===i+1&&typeof r.status==='string'&&Object.hasOwn(kinds,r.status)&&typeof r.response==='string'&&typeof r.source==='string'),'Invalid progress rows.');
  // Match validReplies before offering a lock. Flag both sides of a duplicate.
  const delivered=r=>['response','refusal','silence'].includes(r.status);
  function issues(){
   const refs=new Map();
   for(const r of rows)if(delivered(r)){
    const key=r.source.trim();refs.set(key,(refs.get(key)||0)+1)
   }
   return rows.map(r=>{
    if(!delivered(r))return 'Delivery unverified';
    const key=r.source.trim();
    if(!key)return 'Missing evidence reference';
    if(refs.get(key)>1)return 'Duplicate evidence reference';
    if(r.status==='silence')return r.response.trim()?'Silence cannot contain text':'';
    return r.response.trim()?'':'Missing reply text'
   })
  }
  const firstGap=()=>Math.max(0,issues().findIndex(Boolean));
  check(!changed||confirm('Discard unsaved changes?'));
  voiceDesk.attach(roster,resume?f.playback:null,resume);
  let index=firstGap();changed=false;
  by('loaded').textContent='Study '+roster.id;
  by('recording').innerHTML='<div class="two"><section><small id="progress"></small><progress max="400" id="bar"></progress><label>Trial number<input id="seq" type="number" min="1" max="400"></label><div class="flex between"><button id="back">← Previous</button><button id="advance">Next →</button></div><button id="resume">First gap</button><hr><button class="fill" id="checkpoint">Save progress</button><button id="freeze" class="primary fill">Lock all replies</button><p id="frozen" class="help">Save progress before closing. All 400 deliveries and references are required to lock.</p></section>'+
  '<section><small id="trial"></small><p class="prompt" id="words"></p><label>Delivery state<select id="state">'+Object.entries(kinds).map(([k,v])=>opt(k,v)).join('')+'</select></label><label>Evidence reference<input id="ref" placeholder="Unique local record and turn"></label><label>Verbatim first reply<textarea id="text" rows="4" placeholder="Keep uncertainty, errors and contradictions."></textarea></label><p class="help">For refusal, preserve the exact wording. Silence requires confirmed delivery and a working channel for the full window. Keep technical failures unscored.</p></section></div>';
  function progress(){
   const gaps=issues(),n=gaps.filter(x=>!x).length;by('bar').value=n;
   by('progress').textContent=n+' / 400 complete'+(changed?' · unsaved':'')+
    (delivered(rows[index])&&gaps[index]?' · '+gaps[index]:'');
   by('text').disabled=!['refusal','response'].includes(by('state').value);
   by('freeze').disabled=n!==400;voiceDesk.update();
  }
  function show(i){
   index=i;const p=roster.plan[i],x=rows[i];
   by('seq').value=i+1;by('trial').textContent=p.persona+' · '+p.mode+' · '+p.id;
   by('words').textContent=p.prompt;by('state').value=x.status;by('ref').value=x.source;by('text').value=x.response;
   by('back').disabled=i===0;by('advance').disabled=i===399;voiceDesk.show(p);progress()
  }
  function sync(){
   const x=rows[index];x.status=by('state').value;x.source=by('ref').value;x.response=by('text').value;
   if(!['refusal','response'].includes(x.status))by('text').value=x.response='';
   changed=true;progress()
  }
  for(const id of ['ref','state','text'])by(id).oninput=sync;
  by('seq').onchange=()=>show(Math.max(0,Math.min(399,Math.round(Number(by('seq').value)||1)-1)));
  act('back',()=>show(index-1));act('advance',()=>show(index+1));act('resume',()=>show(firstGap()));
  act('checkpoint',()=>{download(roster.id,{type:'BV1-progress',id:roster.id,roster,rows,playback:voiceDesk.journal});changed=false;progress()});
  act('freeze',async()=>{
   const data=await freezeRun(roster,rows);download(roster.id,data);changed=false;progress();
   voiceDesk.freeze();
   by('frozen').textContent='Timestamp this reply digest before judging. '+data.lock;
   for(const id of ['ref','state','text','freeze','advance','back','seq','resume','checkpoint','operator'])by(id).disabled=true
  });show(index)
 })
}
function judge(){
 main.innerHTML=lead('Rank the candidates','Read the description first. Select the five images from closest to least similar. Give contradictions the same attention as apparent matches.')+
 '<section>'+upload('ballot','Masked ballot or judge checkpoint')+'</section><div id="judging"></div>';
 by('ballot').onchange=guard(async()=>{
  const f=await file(by('ballot').files[0]),resume=f.type==='BV1-judging',ballot=resume?f.ballot:f;
  const {ballotHash,...base}=ballot;
  check(base.type==='BV1-ballot'&&ballotHash===await hash(base)&&!changed,'Verify the file or save current progress.');
  const {tasks,auto}=ballot;check(tasks.length+Object.keys(auto).length===400);
  const ranks=resume?f.ranks:{...auto};
  let i=Math.max(0,tasks.findIndex(t=>!ranks[t.alias])),order=[];
  by('judging').innerHTML='<section><div class="flex between"><small id="count"></small>'+motionButton()+'</div><progress max="400" id="bar"></progress><p class="prompt" id="reply"></p><div class="grid" id="images"></div><div class="flex"><button id="undo">Undo</button><button id="clear">Reset rank</button><button id="last" class="right">← Previous</button><button class="primary" id="forward">Confirm & next →</button></div><p id="done"></p><hr><div class="flex between"><button id="checkpoint">Save judging progress</button><button class="primary" id="submit">Lock final rankings</button></div></section>';
  function draw(){
   const task=tasks[i],n=Object.keys(ranks).length;by('count').textContent='Response '+(tasks.length?i+1:0)+' of '+tasks.length+' · '+n+' / 400 finalized';
   by('bar').value=n;by('reply').textContent=task?task.text:'All cases are automatic misses.';
   by('images').innerHTML=task?task.images.map((x,j)=>'<button class="'+(order.includes(j+1)?'chosen':'')+'" data-j="'+j+'">'+card(x,j)+'<b>'+(order.includes(j+1)?'Rank '+(order.indexOf(j+1)+1):'Image '+(j+1))+'</b></button>').join(''):'';
   by('forward').disabled=order.length!==5;by('last').disabled=i===0;by('undo').disabled=by('clear').disabled=order.length===0;by('submit').disabled=n!==400;
   by('move').hidden=!task?.images.some(t=>t.category==='motion');
   by('done').textContent=n===400?'All rankings complete. Save the final lock.':'Select all five and confirm. Save your progress before leaving.'
  }
  function show(n){i=n;order=[...(ranks[tasks[i]?.alias]||'')].map(Number);draw()}
  function edit(){delete ranks[tasks[i].alias];changed=true;draw()}
  by('images').onclick=e=>{const button=e.target.closest('button');if(button){const n=Number(button.dataset.j)+1;if(!order.includes(n)){order.push(n);edit()}}};
  act('undo',()=>{order.pop();edit()});act('clear',()=>{order=[];edit()});act('move',e=>toggleMotion(e.target));
  act('last',()=>show(i-1));act('forward',()=>{
   ranks[tasks[i].alias]=order.join('');changed=true;
   const j=tasks.findIndex(x=>!ranks[x.alias]);show(j<0?i:j)
  });
  act('checkpoint',()=>{download(ballot.id,{type:'BV1-judging',id:ballot.id,ballot,ranks});changed=false;by('done').textContent='Confirmed rankings saved. Any unconfirmed order must be entered again.'});
  act('submit',async()=>{
   const result=await submitBallot(ballot,ranks);download(ballot.id,result);changed=false;
   by('judging').innerHTML='<section><h2>Rankings locked</h2><p>Timestamp the judge digest and send the ranked file to the custodian.</p><code>'+result.judgeLock+'</code></section>';
   by('ballot').disabled=true
  });show(i)
 })
}
function guide(){
 main.innerHTML=lead('Run a blind study','This program creates and scores a study without connecting to any provider. Durable checkpoints require downloaded files.')+
 '<section><h2>Separate the roles</h2><p><b>1. Custodian.</b> Use a separate offline computer. Choose the study design once, download all four files, and timestamp the receipt and protocol independently. Keep the secret key offline and apart from the encrypted vault. To open the app directly in the correct role, rename a copy to Operator.html or Judge.html before transferring it. A tab on the same computer cannot enforce blinding.</p>'+
 '<p><b>2. Operator.</b> If using the offline voice, test a dedicated virtual audio cable with the call disconnected. Select that microphone in the call browser. Open only the operator file in Record on another device. Never load any vault, key or ballot. Speak each prompt once using the fixed voice or read it manually, with camera, screen-sharing, prior context and memory disabled. Use only authorized free sessions. No feedback or retries after delivery. Log source references and exact replies. Save progress between calls.</p>'+
 '<p><b>3. Custodian.</b> Verify delivery records and the timestamped reply lock before generating a ballot. Inspect for identifying language. The ballot contains masked responses and unlabeled candidates. Provide only this file to a preselected independent judge.</p>'+
 '<p><b>4. Judge.</b> Rank by visible fit, highest first. Consider omissions, contradictions and specificity. Play every moving candidate for at least two loops. Break exact ties by smaller displayed position. Confirm each ranking, save progress and timestamp the final digest.</p>'+
 '<p><b>5. Custodian.</b> Verify all locks. Use Open results and export every row. The key holder can decrypt early. Without independent custody and witnessed timestamps this is a practice run.</p></section>'+
 '<section><h2>What counts as a hit?</h2><p>Only a first-place rank for the preselected image. A refusal, a response with no guess, or confirmed silence after 30 seconds counts as a miss. Include guesses even if hedged. Uncertain delivery or lost evidence blocks scoring. Do not invent replacements.</p>'+
 '<p>Both personas receive the same 200 codes. The mixed design has 20 per type, 10 per instruction. A single-type study has 100 per instruction. Order of personas is balanced across the study. Random grid codes do not encode a real place. The analytical and first-impression prompts change wording. Hidden reasoning settings are unknown.</p>'+
 '<p>For a study, each target is a fixed rendering recipe selected before the call. Local code generates image pixels on demand. The encrypted vault retains the original ordering, variants, seeds and selected slots. Preserve this exact HTML file. Consecutive studies use fresh draws, though familiar subjects or words can recur.</p>'+
 '<p>Results apply to this design and judge. A high match rate requires an ordinary information-leak audit and independent replication before any stronger interpretation. Never treat these scores as an assessment of a person.</p></section>'
}
const pages={lab,vault,record,judge,guide};
function nav(name){
 if(changed&&!confirm('Some work has not been saved. Leave this tab?'))return;
 changed=false;message('');by('inspect').innerHTML='';
 document.querySelectorAll('nav button').forEach(b=>{b.classList.toggle('on',name===b.dataset.nav);b.setAttribute('aria-pressed',String(name===b.dataset.nav))});
 pages[name]();scrollTo(0,0)
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>nav(b.dataset.nav));
window.onbeforeunload=e=>{if(changed){e.preventDefault();e.returnValue=''}};
nav(/\/Operator\.html$/i.test(location.pathname)?'record':/\/Judge\.html$/i.test(location.pathname)?'judge':location.hash==='#record'?'record':location.hash==='#judge'?'judge':location.hash==='#custody'?'vault':'lab');
