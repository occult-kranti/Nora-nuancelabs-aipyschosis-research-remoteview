'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const trialStats=require('../study/stats.js');
const source=['art','core'].map(f=>fs.readFileSync(f+'.js','utf8')).join('\n');
const api=Function('trialStats',source+'\n return {types,describe,simulation,results,launch,freezeRun,makeBallot,submitBallot,reveal,random,design,trialPrompt,hash,exactInterval}')(trialStats);
async function test(){
 assert(Math.abs(api.exactInterval(0,100)[1]-(1-.025**.01))<1e-10);
 assert(Math.abs(api.exactInterval(50,100)[0]-.3983211295)<1e-8);
 const keys=Object.keys(api.types);
 const report={source:'SIMULATED ONLY',seed:20261229,runs:{}};
 for(const method of ['null','fixed','leak','perfect']){
   const a=api.simulation(report.seed,keys,method),b=api.results(a);
   assert.equal(a.length,400);assert.equal(b.cells.length,4);assert.equal(new Set(a.map(g=>g.id)).size,200);
   assert.deepEqual(a,api.simulation(report.seed,keys,method));
   if(method==='perfect')assert.equal(b.hits,400);
   if(method==='fixed')assert.equal(b.personaTest.p,1);
   for(const c of keys)for(const m of ['Analyze','Intuitive']){
    const subset=a.filter(x=>x.category===c&&x.mode===m);
    assert.equal(subset.length,20)
   }
   report.runs[method]={hits:b.hits,misses:b.misses,A_Analyze:b.cells[0].hits,A_Intuitive:b.cells[1].hits,B_Analyze:b.cells[2].hits,B_Intuitive:b.cells[3].hits,
     paired_p_Holm:b.personaTest.pHolm,mode_p_Holm:b.modeTest.pHolm};
   console.log(method,report.runs[method]);
   if(method==='null'){
    let csv='origin,seed,seq,id,script,mode,category,guess,target_name,target_slot,choice_slot,rank,outcome\n';
    a.forEach((r,i)=>{csv+=['SIMULATED ONLY',report.seed,i+1,r.id,r.persona,r.mode,r.category,r.response,api.describe(r.group.items[r.target]),r.target+1,r.choice+1,r.rank,r.hit?'Hit':'Miss'].join(',')+'\n'});
    fs.writeFileSync('simulation-only.csv',csv)
   }
 }
 const n=1000,counts=Object.fromEntries(keys.map(k=>[k,0]));let hit=0,leak=0,flag=0,fixed=0,coord=0;
 for(let s=1;s<=n;s++){
  const a=api.simulation(s,keys,'null'),b=api.results(a);
  hit+=b.hits;
  if(b.cells.some(c=>c.pHolm<=.05))flag++;
  for(const x of a){counts[x.category]+=+x.hit;coord+=+(Number(x.id)%5===x.target);fixed+=+(x.target===0)}
  const l=api.simulation(s,keys,'leak');leak+=l.filter(x=>x.mode==='Analyze'&&x.persona==='A'&&x.hit).length
 }
 report.benchmark={n,seed_range:'1..1000',null_rate:hit/(n*400),fixed_rate:fixed/(n*400),id_mod_five_rate:coord/(n*400),
 any_null_cell_flagged:flag,leak_A_Analyze:leak/(100*n),null_by_category:Object.fromEntries(keys.map(k=>[k,counts[k]/(40*n)]))};
 assert(Math.abs(report.benchmark.null_rate-.20)<.005);assert(Math.abs(report.benchmark.leak_A_Analyze-.44)<.01);
 for(const k of keys){
   const rows=api.simulation(54,[k],'null');
   const ref=trialStats(rows.map(x=>({...x,persona:x.persona==='A'?'Emma':'Nora'})));
   assert(Math.abs(api.results(rows).modeTest.p-ref.modeTest.p)<1e-10)
 }
 // Independently enumerate the 2x(choose 2 of 4) allocation example using the actual convolution.
 const perm=Function(source+'\nreturn stratified')();
 let toy=[];
 for(let i=0;i<200;i++)for(let j=0;j<2;j++)toy.push({id:i,mode:i%4<2?'Analyze':'Intuitive',category:Math.floor(i/4),persona:j,hit:i<8&&i%4<2});
 assert(Math.abs(perm(toy).p-2/36)<1e-10);
 const a=await api.launch(keys), b=await api.launch(keys);
 assert(!/target":|items"|variant"|category"|seed"|alias"|cipher"|display"/.test(JSON.stringify(a.roster)));
 const rows=a.roster.plan.map((x,i)=>({seq:x.seq,status:i===0?'silence':i===1?'refusal':'response',source:'mock-'+i,response:i===0?'':i===1?'Declined':'Emma '+x.id+' red'}));
 await assert.rejects(api.freezeRun(a.roster,rows.slice(0,399)));
 await assert.rejects(api.freezeRun(a.roster,rows.map((x,i)=>i===0?{...x,status:'blocked'}:x)));
 const lock=await api.freezeRun(a.roster,rows);
 await assert.rejects(api.makeBallot(a.vault,b.key,a.receipt,lock));
 const ballot=await api.makeBallot(a.vault,a.key,a.receipt,lock);
 assert(!JSON.stringify(ballot).includes('Emma'));assert(!JSON.stringify(ballot).includes('"target"'));assert(!JSON.stringify(ballot).includes('mock-'));
 assert.equal(ballot.tasks.length,398);assert.equal(ballot.tasks[0].text,'[name] [code] red');
 await assert.rejects(api.submitBallot(ballot,{}));
 const ranks={...ballot.auto,...Object.fromEntries(ballot.tasks.map(x=>[x.alias,'35124']))},j=await api.submitBallot(ballot,ranks);
 const out=await api.reveal(a.vault,a.key,a.receipt,lock,j);
 assert.equal(out.length,400);assert(!out[0].hit&&!out[1].hit);
 assert.equal(out[2].choice,out[2].ranking[0]);
 await assert.rejects(api.reveal(a.vault,a.key,a.receipt,lock,{...j,judgeLock:'changed'}));
 await assert.rejects(api.makeBallot(a.vault,a.key,a.receipt,{...lock,lock:'altered'}));
 console.log(report.benchmark);console.log('Synthetic custody, scoring, falsification and tamper checks passed.');
 fs.writeFileSync('benchmark.json',JSON.stringify(report,null,2)+'\n')
}
test().catch(e=>{console.error(e);process.exitCode=1})
