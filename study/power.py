"""Design calculations only, no trial data, image or answer-key inputs.

Run "python power.py" with NumPy and SciPy. All exact probabilities below
are finite sums or inversions using floating-point arithmetic, not simulations.
"""
from math import comb, isclose
from itertools import combinations
import numpy as np
import scipy
from scipy.stats import beta, binom
from scipy.optimize import brentq


def cutoff(n, alpha, p0=.20):
    """Smallest hit count meeting the one-sided tail cutoff."""
    return int(binom.isf(alpha, n, p0)) + 1


def binpower(n, alpha, p):
    return float(binom.sf(cutoff(n, alpha)-1, n, p))


def detectable(n, alpha, target=.80):
    return brentq(lambda p: binpower(n, alpha, p)-target, .20, 1.)


def paired_power(n, alpha, d, delta):
    """Exact McNemar power under independent homogeneous matched pairs.

    d = Pr(only one hit), delta = Pr(Emma hit) - Pr(Nora hit).
    """
    if not (0 <= d <= 1 and abs(delta) <= d):
        raise ValueError('infeasible discordance or effect')
    if d == 0:
        return 0.
    m = np.arange(n+1)
    # Difference in either direction counts. Zero discordances never reject.
    k = binom.isf(alpha/2., m, .5) + 1
    q = .5 + delta/(2*d)
    tails = binom.cdf(m-k, m, q) + binom.sf(k-1, m, q)
    return float(binom.pmf(m, n, d) @ tails)


def cp(k, n, alpha=.05):
    """Two-sided Clopper-Pearson interval for one binary probability."""
    if n <= 0 or k not in range(n+1):
        raise ValueError('need a scored denominator and integer hits in range')
    return (float(beta.ppf(alpha/2, k, n-k+1)) if k else 0.,
            float(beta.isf(alpha/2, k+1, n-k)) if k<n else 1.)


def linear_bounds(intervals, weights):
    if len(intervals) != len(weights):
        raise ValueError('wrong number of components')
    endpoints = [(min(w*a,w*b),max(w*a,w*b)) for (a,b), w in zip(intervals,weights)]
    return tuple(sum(x) for x in zip(*endpoints))


# Order throughout is Emma Analyze, Emma Intuitive, Nora Analyze, Nora Intuitive.
WEIGHTS = {'persona': (.5,.5,-.5,-.5), 'mode': (.5,-.5,.5,-.5),
           'interaction': (1,-1,-1,1)}


def missing_bounds(cells, planned=100):
    """cells contains four (hits, scored) pairs. Does not impute any outcomes."""
    if len(cells)!=4 or any(not (0<=k<=n<=planned) for k,n in cells):
        raise ValueError('expected four valid cells')
    b = [(k/planned, (k+planned-n)/planned) for k,n in cells]
    return {'cells':b, **{name:linear_bounds(b,w) for name,w in WEIGHTS.items()}}


def contrast_cis(hits, n=100, alpha=.05):
    """Conservative contrast CIs using simultaneous cellwise CP limits."""
    limits = [cp(k,n,alpha/4) for k in hits]
    return {name:linear_bounds(limits,w) for name,w in WEIGHTS.items()}


def arm_probabilities(p,rho):
    """Cluster categories: neither, one, both correct. Equal margins p."""
    both = p*p+rho*p*(1-p)
    probs = np.array([1-2*p+both,2*(p-both),both])
    if np.min(probs)<-1e-12:
        raise ValueError('infeasible within-target correlation')
    return np.maximum(probs,0.)


def mode_power(n, alpha, cases):
    """Exact power of stats.js's two-sided matched-target randomization test.

    n independent target pairs per mode. Each case gives two vectors of
    probabilities for 0,1,2 hits per pair. Enumerates all (n+2 choose 2)^2
    combinations of arm counts. First recover null tails conditional on
    pooled counts. Then weight the rejection indicator by alternative masses.
    Also works for the exploratory interaction using signed scores shifted +1.
    """
    # For each arm, i,j,k count pairs with 0,1,2 hits.
    i,j = np.tril_indices(n+1)
    i = i-j
    k = n-i-j
    h = j+2*k
    C = np.array([[float(comb(a,b)) for b in range(n+1)] for a in range(2*n+1)])
    denom = float(comb(2*n,n))
    coeff = C[n,i]*C[n-i,j]

    def pattern(a):
        if np.min(a)<0 or abs(sum(a)-1)>1e-12:
            raise ValueError('invalid probabilities')
        return coeff * a[0]**i * a[1]**j * a[2]**k

    def blocks():
        for s in range(0,len(i),64):
            t = slice(s,s+64)
            u,v = i[t,None]+i, j[t,None]+j
            w = 2*n-u-v
            index = (u+v)*(u+v+1)//2+v
            dist = abs(h[t,None]-h)
            yield t,u,v,w,index,dist

    table = np.zeros((comb(2*n+2,2),2*n+1))
    for t,u,v,w,index,dist in blocks():
        mass = C[u,i[t,None]] * C[v,j[t,None]] * C[w,k[t,None]] / denom
        np.add.at(table,(index,dist),mass)
    np.cumsum(table[:,::-1],axis=1,out=table[:,::-1])
    assert np.allclose(table[:,0],1.,atol=1e-11,rtol=0)
    thresholds = np.sum(table>alpha+1e-13,axis=1)
    rejection = np.zeros(len(cases))
    pmfs = [(pattern(a),pattern(b)) for a,b in cases]
    for t,u,v,w,index,dist in blocks():
        reject = dist >= thresholds[index]
        for m,(a,b) in enumerate(pmfs):
            rejection[m] += (a[t,None]*b*reject).sum()
    return rejection


def interaction_p(analyze,intuitive):
    """Exploratory two-sided label permutation test on E-minus-N outcomes.
    Both arguments list per-ID signed differences in {-1,0,1}, one per pair.
    """
    n = len(analyze)
    if not n or len(intuitive)!=n:
        raise ValueError('two equally sized, nonempty groups required')
    vals = list(analyze)+list(intuitive)
    neg,zero,pos = [vals.count(z) for z in (-1,0,1)]
    if neg+zero+pos != 2*n:
        raise ValueError('each pair difference must be -1, 0 or 1')
    obs = abs(sum(analyze)-sum(intuitive))
    tail = 0
    for plus in range(min(n,pos)+1):
        for minus in range(max(0,n-plus-zero),min(n-plus,neg)+1):
            if abs(2*(plus-minus)-sum(vals)) >= obs:
                tail += comb(pos,plus)*comb(neg,minus)*comb(zero,n-plus-minus)
    return tail/comb(2*n,n)


def checks():
    """Arithmetic unit checks only. No experiment outputs or manifests."""
    assert [cutoff(100,a) for a in (.05,.0125,.01)] == [28,30,31]
    assert cutoff(200,.01)==55
    assert isclose(binpower(100,.0125,.20),.011248978720991648)
    assert isclose(binpower(200,.01,.20),.006566704793949776)
    assert isclose(paired_power(200,.025,.1,.1),binom.sf(6,200,.1))
    assert paired_power(200,.025,.38,0) <= .025
    assert paired_power(200,.025,0,0)==0
    assert isclose(paired_power(200,.025,.38,.1),paired_power(200,.025,.38,-.1))
    assert isclose(cp(0,100)[1],1-.025**.01)
    assert isclose(cp(100,100)[0],.025**.01)
    assert missing_bounds([(0,0)]*4)['interaction']==(-2,2)
    assert missing_bounds([(0,0)]*4)['mode']==(-1,1)
    assert missing_bounds([(19,90)]*4)['cells'][0]==(.19,.29)
    assert contrast_cis([100,100,0,0])['persona'][1]==1
    assert interaction_p([1]*5,[-1]*5)==2/comb(10,5)
    assert interaction_p([0]*5,[0]*5)==1
    # Exhaustively verify a small-n permutation distribution via independent brute force.
    a,b = (.3,.5,.2),(.1,.1,.8)
    from itertools import product
    from math import prod
    brute = 0.
    for x in product(range(3),repeat=6):
        obs = abs(2*sum(x[:3])-sum(x))
        tail = sum(abs(2*sum(x[j] for j in s)-sum(x))>=obs
                   for s in combinations(range(6),3))/comb(6,3)
        if tail <= .10:
            brute += prod(a[t] for t in x[:3])*prod(b[t] for t in x[3:])
        assert isclose(interaction_p([v-1 for v in x[:3]],[v-1 for v in x[3:]]),tail)
    assert isclose(mode_power(3,.10,[(a,b)])[0],brute,abs_tol=1e-12)
    assert mode_power(4,.025,[((1.,0.,0.),(0.,0.,1.))])[0]==0


def cross_check():
    """Optional arithmetic comparison with stats.js. Requires Node."""
    import json, subprocess
    from pathlib import Path
    from scipy.stats import binomtest
    script = """
    const st=require('./stats.js');
    const out=[];
    for(let k of [1,3,4,7,9,11,15,19,37,57,100,157,200]){
      const v=Array.from({length:200},(_,i)=>[i<k,i%7===0]);
      const rows=v.flatMap(([a,b],i)=>['Emma','Nora'].map((persona,j)=>({
        id:'test-'+i,mode:i<100?'Analyze':'Intuitive',persona,hit:[a,b][j]})));
      const {modeTest,personaTest,cells}=st(rows);
      out.push([v,modeTest.p,personaTest.p,cells[0].p]);
    }
    console.log(JSON.stringify(out));
    """
    result = subprocess.check_output(['node','-e',script],cwd=Path(__file__).parent)
    for v,pm,pp,pc in json.loads(result):
        d=[sum(a)-1 for a in v]
        x=sum(a and not b for a,b in v)
        y=sum(b and not a for a,b in v)
        assert isclose(interaction_p(d[:100],d[100:]),pm,rel_tol=1e-10)
        assert isclose(binomtest(x,x+y,.5).pvalue,pp,rel_tol=1e-10)
        k=sum(a for a,b in v[:100])
        assert isclose(binomtest(k,100,.2,alternative="greater").pvalue,pc,rel_tol=1e-10)
    print('All 13 boundary-pattern cross-checks passed.')


def report():
    print('Design calculations only. No trial responses or outcomes used.')
    print('NumPy',np.__version__, 'SciPy',scipy.__version__)
    print('n, alpha, cutoff, actual null tail, powers at .25 .30 .35 .40, p for 80% power')
    for n,a in [(100,.05),(100,.0125),(100,.01),(100,.05/6),(200,.01)]:
        print(n,round(a,7),cutoff(n,a),
              *(f'{binpower(n,a,p):.7f}' for p in [.2,.25,.30,.35,.4]),f'{detectable(n,a):.7f}')
    print('Persona comparison at fixed .30 vs .20 margins, discordance and exact power (.025, .05)')
    for d in [.1,.20,.30,.38,.50]:
        print(d,*(f'{paired_power(200,a,d,.1):.7f}' for a in [.025,.05]))
    rhos = [0,.25,.5,.75,1]
    cases = [(arm_probabilities(.30,r),arm_probabilities(.20,r)) for r in rhos]
    cases += [(arm_probabilities(.20,r),arm_probabilities(.20,r)) for r in rhos]
    rates = mode_power(100,.025,cases)
    print('Mode comparison with .30 vs .20 margins and .025 alpha')
    print('within-ID rho, effective observations per mode, exact power, null rejection rate')
    for i,r in enumerate(rhos):
        print(r,round(200/(1+r),2),round(rates[i],7),round(rates[i+len(rhos)],7))
        assert rates[i+len(rhos)] <= .025 + 1e-12
    print('All arithmetic checks passed.')


if __name__ == '__main__':
    import sys
    checks()
    if '--cross-check' in sys.argv:
        cross_check()
    report()
