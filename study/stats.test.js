// Unit tests only. No real trial data are read or written.
'use strict';
const assert = require('node:assert/strict'), stats = require('./stats.js');
function fixture(f) {
  return Array.from({length:200},(_,i)=>['Emma','Nora'].map((persona,j)=>({
    id:'test-'+i, persona, mode:i<100?'Analyze':'Intuitive', hit:f(i,j)
  }))).flat();
}
function close(a,b){assert.ok(Math.abs(a-b) < 1e-10*Math.abs(b)+1e-150);}
const empty = stats([]);
assert.equal(empty.n,0);
assert.equal(empty.cells[0].rate,null);
assert.equal(empty.modeTest,null);
assert.deepEqual(empty,stats(fixture(()=>null)));
const part = stats(fixture(i=>i===0?false:null));
assert.equal(part.misses,2);
assert.equal(part.pending,398);
assert.equal(part.cells[0].p,null);
const dup = fixture(()=>null);
dup[1] = dup[0];
assert.throws(()=>stats(dup));
const mismatch = fixture(()=>null);
mismatch[1].mode = 'Intuitive';
assert.throws(()=>stats(mismatch));
assert.throws(()=>stats(fixture(()=>1)));
const tied = stats(fixture(i=>i%100<30));
close(tied.cells[0].p, 0.011248978720991648);
close(tied.cells[0].pHolm, 0.04499591488396659);
assert.equal(tied.personaTest.p,1);
assert.equal(tied.modeTest.p,1);
const asym = stats(fixture((i,j)=>i<50 || (i<55 && j===0)));
close(asym.personas[0].p, 0.006566704793949776);
close(asym.personaTest.p, 0.0625);
close(asym.personaTest.difference,0.025);
const split = stats(fixture(i=>i<100));
close(split.modeTest.p,2/9.054851465610328e58);
close(split.modeTest.pHolm,4/9.054851465610328e58);
assert.equal(split.modeTest.difference,1);
assert.equal(split.personaTest.p,1);
const slight = stats(fixture((i,j)=>i<2 && j===0));
close(slight.modeTest.p,99/199);
const all = stats(fixture(()=>true));
close(all.cells[0].p,0.2**100);
close(all.personas[1].p,0.2**200);
console.log('All statistical unit tests passed.');
