// No requests or online models. The identical analysis runs offline in the test harness.
'use strict';
const types={color:'Colors',word:'Words',number:'Numbers',symbol:'Repeating digits',food:'Food',trees:'Trees',architecture:'Architecture',scene:'Complex scenes',motion:'Motion',grid:'Coordinates'};
const palette=[['Teal','#087f79'],['Gold','#f4bc37'],['Red','#cf4638'],['Blue','#3155aa'],['Purple','#844297'],['Pink','#f090ae'],['Green','#739340'],['Orange','#ea752b'],['Black','#202529'],['Gray','#929da2']];
const vocabulary='CANDLE HARBOR RIVER MIRROR PENCIL CROWN ROPE MOON LADDER FIELD TRAIN FLOWER BRIDGE STORM BOOK BICYCLE KEY SHELL LANTERN BOAT WINDOW FISH LEAF CASTLE MOUNTAIN CLOUD GUITAR FOREST CHAIR BELL'.split(' ');
const check=(ok,msg='Wrong study or incomplete file')=>{if(!ok)throw Error(msg)};
const enc=new TextEncoder(), dec=new TextDecoder(), hex=b=>Array.from(b,x=>x.toString(16).padStart(2,'0')).join('');
function bytes(n){return crypto.getRandomValues(new Uint8Array(n))}
function random(n){let x;do{x=crypto.getRandomValues(new Uint32Array(1))[0]}while(x>=4294967296-(4294967296%n));return x%n}
function seeded(seed){let a=seed>>>0;return n=>{a=(a+0x6D2B79F5)>>>0;let x=Math.imul(a^a>>>15,1|a);x^=x+Math.imul(x^x>>>7,61|x);return Math.floor(((x^x>>>14)>>>0)*n/4294967296)}}
function shuffle(arr,r=random){const x=arr.slice();for(let j=x.length-1;j>0;j--){const i=r(j+1);[x[j],x[i]]=[x[i],x[j]]}return x}
function distinct(n,f){const values=new Set();while(values.size<n)values.add(f());return [...values]}
function describe(it){
 const {category:c,variant:v}=it;
 if(c==='color')return palette[v][0];
 if(c==='word')return vocabulary[v];
 if(c==='grid')return 'Column '+('ABCDE'[v%5])+' · Row '+(Math.floor(v/5)+1);
 if(c==='number'||c==='symbol')return String(v);
 return artNames[c][v]
}
function examples(c,r){
 let a=c==='color'?palette.map((_,j)=>j):c==='word'?vocabulary.map((_,j)=>j):c==='symbol'?[111,222,333,444,555,666,777,888,999]:
 c==='grid'?Array.from({length:25},(_,i)=>i):c==='number'?distinct(5,()=>100+r(900)):[0,1,2,3,4];
 return shuffle(a,r).slice(0,5).map(variant=>({category:c,variant,seed:r(2147483648)}))
}
function design(selected,r=random){
 check(selected.length&&selected.every(c=>Object.hasOwn(types,c))&&[1,10].includes(selected.length));
 const n=200/selected.length;
 const pool=shuffle(selected.flatMap(c=>Array.from({length:n},(_,j)=>[c,j<n/2?'Analyze':'Intuitive'])),r);
 const ids=distinct(200,()=>String(100000+r(900000))),first=shuffle(Array.from({length:200},(_,i)=>i%2),r);
 return pool.map(([category,mode],i)=>({id:ids[i],category,mode,first:first[i],items:examples(category,r),target:r(5)}))
}
function simulation(seed,selected,control){
 const r=seeded(seed), sets=design(selected,r),answers=[];
 for(const g of sets)for(let p=0;p<2;p++){
   const j=p^g.first;
   const picks=shuffle([0,1,2,3,4],r);
   if(control==='fixed')picks.sort((a,b)=>a-b);
   if((control==='leak' && j===0 && g.mode==='Analyze' && r(100)<30)||control==='perfect'){
     picks.splice(picks.indexOf(g.target),1);picks.unshift(g.target)
   }
   answers.push({id:g.id,persona:['A','B'][j],mode:g.mode,category:g.category,response:describe(g.items[picks[0]]),rank:picks.indexOf(g.target)+1,hit:picks[0]===g.target,choice:picks[0],target:g.target,group:g,status:'scripted'})
 }
 return answers
}
function pairs(rows){
 const m=new Map();
 for(const x of rows){if(!m.has(x.id))m.set(x.id,[]);m.get(x.id).push(x)}
 check(m.size===200&&[...m.values()].every(p=>p.length===2&&p[0].mode===p[1].mode&&p[0].category===p[1].category&&p[0].persona!==p[1].persona));return [...m.values()]
}
function choose(n,k){if(k>n||k<0)return 0;let x=1;for(let j=1;j<=Math.min(n-k,k);j++)x*=(n-j+1)/j;return x}
// Exact null distribution of Analyze hits conditional on mode counts within type.
function stratified(rows){
 const blocks=new Map();let diff=0,total=0,dist=[1];
 for(const pair of pairs(rows)){
  const {category:c,mode}=pair[0];if(!blocks.has(c))blocks.set(c,[0,0,0,0]);
  const q=blocks.get(c), h=Number(pair[0].hit)+Number(pair[1].hit);
  q[h]++;q[3]+=Number(mode==='Analyze');diff+=mode==='Analyze'?h:-h;total+=h
 }
 for(const [z,o,t,n] of blocks.values()){
   check(n*2===z+o+t);const part=Array(2*n+1).fill(0);
   for(let a=0;a<=Math.min(t,n);a++)for(let b=0;b<=Math.min(o,n-a);b++)
    part[2*a+b]+=choose(t,a)*choose(o,b)*choose(z,n-a-b)/choose(n*2,n);
   const next=Array(dist.length+2*n).fill(0);
   dist.forEach((x,i)=>part.forEach((y,j)=>next[i+j]+=x*y));dist=next
 }
 check(Math.abs(dist.reduce((a,b)=>a+b,0)-1)<1e-9);
 return {difference:diff/200,p:Math.min(1,dist.reduce((a,b,j)=>a+(Math.abs(2*j-total)>=Math.abs(diff)?b:0),0))}
}
function results(rows){
 const info=trialStats(rows.map(x=>({...x,persona:({A:'Emma',B:'Nora'})[x.persona]||x.persona})));
 info.cells.forEach(c=>summarizeCell(c,rows));
 info.modeTest=stratified(rows);
 const [a,b]=[info.modeTest,info.personaTest].sort((a,b)=>a.p-b.p);
 a.pHolm=Math.min(1,a.p*2);b.pHolm=Math.min(1,Math.max(a.pHolm,b.p));
 return info
}
function trialPrompt(id,mode){
 const words=[...id].map(d=>'zero one two three four five six seven eight nine'.split(' ')[Number(d)]).join(' ');
 return 'For a blind visual guessing study, the random code is '+words+'. '+(mode==='Analyze'?'Consider several possibilities analytically before choosing your best guess.':'Use your first impression without analyzing or comparing possibilities.')+' Give one short guess describing visible features of the target without explaining.'
}
function pack64(data){let s='';for(let i=0;i<data.length;i+=16384)s+=String.fromCharCode(...data.subarray(i,i+16384));return btoa(s)}
function unpack64(s){return Uint8Array.from(atob(s),x=>x.charCodeAt(0))}
async function hash(obj){return hex(new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(JSON.stringify(obj)))))}
async function launch(selected){
 check(crypto.subtle,'Open the downloaded HTML in a browser with Web Crypto enabled.');
 const sets=design(selected),id=hex(bytes(12)),key=bytes(32),iv=bytes(12);
 const plan=[],slots=[];
 for(const g of sets)for(let p=0;p<2;p++){
   const persona=['Emma','Nora'][p^g.first],seq=plan.length+1;
   plan.push({seq,id:g.id,persona,mode:g.mode,prompt:trialPrompt(g.id,g.mode)});
   slots.push({seq,alias:hex(bytes(12)),display:shuffle([0,1,2,3,4])})
 }
 const manifest={type:'BV1-plan',id,plan},planHash=await hash(manifest);
 const secret={id,sets,order:shuffle(slots),planHash};
 const raw=enc.encode(JSON.stringify(secret));
 const aes=await crypto.subtle.importKey('raw',key,'AES-GCM',false,['encrypt']);
 const encrypted=await crypto.subtle.encrypt({name:'AES-GCM',iv},aes,raw);
 const vault={type:'BV1-sealed',id,iv:hex(iv),cipher:pack64(new Uint8Array(encrypted))};
 const receipt={type:'BV1-receipt',id,planHash,designHash:await hash(secret),vaultHash:await hash(vault)};
 return {roster:{type:'BV1-operator',id,receipt,plan},vault,receipt,key:{type:'BV1-key',id,key:hex(key)}}
}
const fromhex=s=>Uint8Array.from(s.match(/../g),x=>parseInt(x,16));
async function unlock(v,k,receipt){
 check(v.id===k.id&&k.id===receipt.id&&await hash(v)===receipt.vaultHash,'Wrong case or altered vault.');
 const aes=await crypto.subtle.importKey('raw',fromhex(k.key),'AES-GCM',false,['decrypt']);
 const sec=JSON.parse(dec.decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:fromhex(v.iv)},aes,unpack64(v.cipher))));
 check(sec.id===receipt.id&&sec.planHash===receipt.planHash&&await hash(sec)===receipt.designHash,'Check the original receipt.');
 return sec
}
async function validPlan(r){
 check(r.type==='BV1-operator'&&r.plan.length===400&&r.id===r.receipt.id&&await hash({type:'BV1-plan',id:r.id,plan:r.plan})===r.receipt.planHash,'Roster changed.');
}
function validReplies(rows){
 check(rows.length===400,'Need 400 responses.');
 const refs=new Set();
 for(const [i,x] of rows.entries()){
  check(x.seq===i+1&&['response','refusal','silence'].includes(x.status),'All 400 prompts must have verified delivery.');
  check(typeof x.source==='string'&&x.source.trim()&&!refs.has(x.source.trim()),'Each delivery needs a unique source reference.'); refs.add(x.source.trim());
  check(typeof x.response==='string'&&(x.status==='silence'?!x.response.trim():!!x.response.trim()),'Verify silence or supply reply text.')
 }
}
async function freezeRun(roster,rows){
 await validPlan(roster);validReplies(rows);
 const log={type:'BV1-replies',id:roster.id,roster,rows};
 return {...log,lock:await hash(log)}
}
async function makeBallot(v,k,receipt,frozen){
 const {lock,...log}=frozen;
 check(log.id===receipt.id&&log.roster.id===log.id&&lock===await hash(log)&&await hash(receipt)===await hash(log.roster.receipt),'Reply lock or original receipt mismatch.');
 await validPlan(log.roster);validReplies(log.rows);
 const sec=await unlock(v,k,receipt), tasks=[],auto={};
 for(const {seq,alias,display} of sec.order){
  const x=log.rows[seq-1],g=sec.sets[Math.floor((seq-1)/2)];
  if(x.status!=='response'){auto[alias]='12345';continue}
  const code=[...g.id].map(d=>'zero one two three four five six seven eight nine'.split(' ')[Number(d)]).join('[ ,–-]+');
  const masked=x.response.replace(/\b(emma|nora|nuance|nuplex)\b/gi,'[name]').replace(new RegExp('\\b('+code+'|'+[...g.id].join('[ ,–-]*')+')\\b','gi'),'[code]').replace(/Consider several possibilities analytically before choosing your best guess|Use your first impression without analyzing or comparing possibilities/gi,'[instruction]');
  tasks.push({alias,text:masked,images:display.map(j=>g.items[j])})
 }
 const ballot={type:'BV1-ballot',id:log.id,replyLock:lock,tasks,auto};
 return {...ballot,ballotHash:await hash(ballot)}
}
async function submitBallot(ballot,ranks){
 const {ballotHash,...base}=ballot;
 check(ballotHash===await hash(base),'Altered judge packet.');
 check(Object.keys(ranks).length===400,'Rank all eligible responses.');
 for(const alias of [...base.tasks.map(t=>t.alias),...Object.keys(base.auto)]){
  const rank=ranks[alias];
  check(typeof rank==='string'&&[...rank].sort().join('')==='12345'&&(!base.auto[alias]||rank==='12345'),'Each image must have a distinct rank.')
 }
 const j={type:'BV1-ranked',id:base.id,replyLock:base.replyLock,ballotHash,ranks};
 return {...j,judgeLock:await hash(j)}
}
async function reveal(v,k,receipt,log,judged){
 const ballot=await makeBallot(v,k,receipt,log);
 const final=await submitBallot(ballot,judged.ranks);
 check(final.judgeLock===judged.judgeLock&&final.id===judged.id&&judged.replyLock===log.lock&&judged.ballotHash===ballot.ballotHash,'Judging did not match the locked materials.');
 const secret=await unlock(v,k,receipt), rows=[];
 for(const slot of secret.order){
   const seq=slot.seq, p=log.roster.plan[seq-1],r=log.rows[seq-1],g=secret.sets[Math.floor((seq-1)/2)];
   const order=r.status==='response'?[...final.ranks[slot.alias]].map(j=>slot.display[Number(j)-1]):[];
   const rank=order.indexOf(g.target)+1;
   rows.push({...p,...r,category:g.category,choice:order[0]??null,target:g.target,rank:rank||null,ranking:order,hit:rank===1,group:g})
 }
 return rows.sort((a,b)=>a.seq-b.seq)
}
// Equal-tailed Clopper-Pearson intervals for individual cells only.
// These are model-based, without adjustment for selecting a cell.
function exactInterval(k,n){
 function lower(s){
  if(!s)return 0;
  let lo=0,hi=1;
  for(let step=0;step<52;step++){
    const p=(lo+hi)/2;let tail=0;
    for(let j=s;j<=n;j++)tail+=choose(n,j)*p**j*(1-p)**(n-j);
    if(tail<.025)lo=p;else hi=p
  }
  return (lo+hi)/2
 }
 return [lower(k),1-lower(n-k)]
}
function summarizeCell(c,rows){
 c.interval95=exactInterval(c.hits,c.n);
 const z=rows.filter(x=>x.mode===c.mode&&(({A:'Emma',B:'Nora'})[x.persona]||x.persona)===c.persona);
 c.dispositions=Object.fromEntries(['scripted','response','refusal','silence'].map(k=>[k,z.filter(x=>x.status===k).length]));
 c.rankCounts=[1,2,3,4,5].map(k=>z.filter(x=>x.rank===k).length)
}
