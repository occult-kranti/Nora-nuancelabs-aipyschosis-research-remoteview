// Each ID is shared by the two personas and has a single assigned mode.
// Null or missing rows are unscored. A delivered prompt followed by a
// refusal or silence is scored false by the caller. Tests wait for all 400.
function trialStats(rows) {
  'use strict';
  const names = ['Emma', 'Nora'], styles = ['Analyze','Intuitive'];
  const pairs = new Map(), cellCounts = new Map();
  for (const row of rows) {
    const { id, persona, mode, hit } = row;
    if (typeof id !== 'string' || !id || !names.includes(persona) ||
        !styles.includes(mode) || (hit !== null && typeof hit !== 'boolean'))
      throw new TypeError('Expected a trial ID, valid persona, mode and true, false or null.');
    const pair = pairs.get(id) || { mode };
    if (pair.mode !== mode || Object.hasOwn(pair, persona))
      throw new Error('An ID requires one shared mode and at most one row per persona.');
    pair[persona] = hit;
    pairs.set(id, pair);
    const key = persona + mode;
    cellCounts.set(key, (cellCounts.get(key) || 0) + 1);
    if (cellCounts.get(key) > 100) throw new Error('More than 100 trials in one cell.');
  }
  const units = Array.from(pairs.values());
  if (styles.some(m => units.filter(z => z.mode === m).length > 100))
    throw new Error('More than 100 target IDs per mode.');
  const n = rows.filter(r => r.hit !== null).length;
  const complete = n === 400;
  const hits = rows.filter(r => r.hit === true).length;
  // All binomial coefficients here have n <= 200.
  function choose(n,k){
    if (k<0 || k>n) return 0;
    let c = 1;
    for (let j=1, m=Math.min(k,n-k); j<=m; j++) c *= (n-j+1)/j;
    return c;
  }
  function tail(n,k,p){
    if (k<=0) return 1;
    let sum = 0;
    for (let j=k;j<=n;j++) sum += choose(n,j)*p**j*(1-p)**(n-j);
    return Math.min(1,sum);
  }
  function holm(items) {
    let prev = 0;
    items.slice().sort((a,b)=>a.p-b.p).forEach((r,i)=>{
      prev = r.pHolm = Math.min(1,Math.max(prev,r.p*(items.length-i)));
    });
  }
  function summarize(persona,mode) {
    const picked = rows.filter(r=>r.hit !== null &&
      (!persona || r.persona===persona) && (!mode || r.mode===mode));
    const n = picked.length, hits = picked.filter(r=>r.hit).length;
    const result = { n, pending: (persona && mode ? 100 : 200)-n, hits,
                     misses: n-hits, rate: n ? hits/n : null };
    if (persona) {
      result.persona = persona;
      result.p = complete ? tail(n,hits,0.2) : null;
    }
    if (mode) result.mode = mode;
    if (persona && mode) result.pHolm = null;
    return result;
  }
  const cells = names.flatMap(name=>styles.map(m=>summarize(name,m)));
  const personas = names.map(name=>summarize(name,null));
  const modes = styles.map(m=>summarize(null,m));
  let personaTest = null, modeTest = null;
  if (complete) {
    holm(cells);
    // Two-sided exact McNemar, conditioning on number of discordant pairs.
    const emmaOnly = units.filter(z=>z.Emma && !z.Nora).length;
    const noraOnly = units.filter(z=>z.Nora && !z.Emma).length;
    personaTest = {
      emmaOnly, noraOnly, difference: (emmaOnly-noraOnly)/200,
      p: Math.min(1, 2*tail(emmaOnly+noraOnly,Math.max(emmaOnly,noraOnly),0.5))
    };
    // Exact randomization: 100 of 200 matched IDs assigned to Analyze
    // by simple random sampling, independent of call order and targets.
    // Count allocations at least as extreme by absolute hit-count difference.
    const count = [0,0,0];
    for (const r of units) count[Number(r.Emma)+Number(r.Nora)]++;
    const observed = modes[0].hits-modes[1].hits;
    let extreme = 0;
    for (let two=0;two<=Math.min(count[2],100);two++) {
      const c2 = choose(count[2],two);
      for (let one=Math.max(0,100-two-count[0]);one<=Math.min(count[1],100-two);one++) {
        if (Math.abs(2*(2*two+one)-hits) >= Math.abs(observed))
          extreme += c2*choose(count[1],one)*choose(count[0],100-two-one);
      }
    }
    modeTest = { difference: observed/200,
      p: observed===0 ? 1 : Math.min(1,extreme/choose(200,100)) };
    holm([personaTest,modeTest]);
  }
  return {complete,n,pending:400-n,hits,misses:n-hits,
          cells,personas,modes,personaTest,modeTest};
}
if (typeof module !== 'undefined' && module.exports) module.exports = trialStats;
