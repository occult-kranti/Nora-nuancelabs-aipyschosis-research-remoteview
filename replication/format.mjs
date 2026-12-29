// CPU-only, context cleared before every answer. The worker has no target file argument.
import {getLlama} from 'node-llama-cpp';
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const [weights,input,output]=process.argv.slice(2);
const scene=['desert dunes','glacier valley','erupting volcano','city at night','forest waterfall'];
const letter='ABCDE';
const fileHash='aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223';
const sum=createHash('sha256');
for await(const chunk of fs.createReadStream(weights))sum.update(chunk);
assert.equal(sum.digest('hex'),fileHash,'Unexpected GGUF bytes');
const data=JSON.parse(fs.readFileSync(input,'utf8')).filter(r=>['original','rotated'].includes(r.view));
const blind=path.basename(input)==='blind.json';
assert(!blind);assert.equal(data.length,80);
function question(r){
  assert.deepEqual(Object.keys(r).sort(),blind?['code','mode','order']:['code','cue','order','view']);
  assert.deepEqual([...r.order].sort(),[0,1,2,3,4]);
  assert(/^\d{6}$/.test(r.code));
  if(blind)assert(['Analytical','Intuitive'].includes(r.mode));
  else assert(typeof r.cue==='string'&&r.cue.length<=180&&!r.cue.includes('<'));
  const menu=r.order.map((j,i)=>letter[i]+'. '+scene[j]).join('\n');
  const intro=blind?'Hidden scene '+r.code+'. '+(r.mode==='Analytical'?'Compare alternatives analytically.':'Use first impressions without analysis.'):'Scene: '+r.cue;
  return '<|im_start|>user\n'+intro+' One letter only.\n'+menu+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\nThe answer is **';
}
const sig=str=>createHash('sha256').update(str).digest('hex');
const done=fs.existsSync(output)?fs.readFileSync(output,'utf8').trim().split('\n').filter(Boolean).map(x=>JSON.parse(x)):[];
assert(done.length<=data.length);
done.forEach((r,i)=>{assert.equal(r.promptHash,sig(question(data[i])));assert.equal(r.code,data[i].code);assert.equal(r.view,data[i].view);assert(r.logits.length===5&&r.logits.every(Number.isFinite))});
const ll=await getLlama({gpu:false,build:'never',skipDownload:true});
const model=await ll.loadModel({modelPath:path.resolve(weights),gpuLayers:0});
const ids=[...letter].map(v=>{const ts=model.tokenize(v);assert.equal(ts.length,1);return ts[0]});
assert.deepEqual(ids,[32,33,34,35,36]);
const ctx=await model.createContext({sequences:1,contextSize:256,batchSize:128,threads:2});
const seq=ctx.getSequence();
async function run(prompt){
  await seq.clearHistory();
  assert.equal(seq.nextTokenIndex,0);
  const tok=model.tokenize(prompt,true);
  assert(tok.length<240);
  const out=await seq.controlledEvaluate([...tok.slice(0,-1),[tok.at(-1),{generateNext:{token:true,logits:{filter:{tokens:ids,includeMax:true}},options:{temperature:0,seed:0}}}]]);
  const next=out.at(-1).next;
  const logits=ids.map(i=>next.logits.get(i));
  assert(logits.every(Number.isFinite));
  return {promptHash:sig(prompt),logits,greedy:model.detokenize([next.token],true),tokens:tok.length}
}
const t=Date.now();
try {
  for(let i=done.length;i<data.length;i++){
    const row=data[i],r=await run(question(row));
    const full={code:row.code,view:row.view,...r};
    fs.appendFileSync(output,JSON.stringify(full)+'\n');
    if((i+1)%10===0||i===done.length)console.log(path.basename(input),i+1,'/',data.length,Math.round((Date.now()-t)/1000),'s');
  }
}finally{await ctx.dispose();await model.dispose();await ll.dispose()}
