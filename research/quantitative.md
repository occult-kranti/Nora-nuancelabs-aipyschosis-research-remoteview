# Quantitative analysis plan

**Scope.** These are prospective calculations for a matched experiment. They contain no model responses, key material, observed hit rates or study p-values. A prompt changes the instruction a persona hears. The design cannot switch unobservable internal reasoning on or off.

## Refinement 1 — Calibrate the tests to the randomized units

**Change and rationale.** The original single-persona cutoff of 55 hits in 200 trials cannot be reused as the threshold for a 100-trial cell. Treat the 200 photo sets as the independent units, account for the two answers tied to each set, and distinguish comparisons from above-chance screens. Keep all responses and blinded rankings locked until the end.

On each ID, independently choose one target uniformly from five photos. Assign a uniform sample of exactly 100 IDs to Analyze, the remainder to Intuitive. Both personas get the same mode and same concealed target on a given ID. Choose persona order independently of mode, vary time order, suppress cross-session memory and hide persona and prompt labels from judges. Randomize picture order for judging with a recorded mapping to the original slots. Resolve each ranking into a unique top choice before revelation. If an additional blocking scheme is used, restrict the permutation test to the actual allocations.

### Estimands and decisions

Write E and N for Emma and Nora, A and I for Analyze and Intuitive. The hit is 1 if the blinded judge ranks the actual target first, otherwise 0. All four cells have 100 scheduled responses. With a uniform, independently concealed target and a valid unrelated ranking, P(hit) = 1/5. This is a null upper bound if a delivered refusal counts as an automatic miss.

- **Primary comparisons.** Estimate the mean within-ID persona gap E minus N, then the gap between the two modes in average pair score (E + N)/2. Use two-sided tests and apply Holm at familywise .05 across the two. The smaller raw p must be at most .025 before the other can be tested at .05.
- **Persona test.** Among D discordant IDs, count W where only E hits. Under exchangeable discordant orientations across independent matched IDs, W given D follows Binomial(D,.5). Use the exact two-sided McNemar tail, capped at 1, and p = 1 when D = 0. A pooled result can conceal opposite mode-specific effects. If orientations are asymmetric by mode despite zero marginal difference, this sharp conditional null is stronger than equality of the overall rates.
- **Mode test.** Reassign the mode labels of whole IDs under the sharp null that the mode changes no ID’s pair score. For pooled counts n0, n1, n2 of pairs with 0, 1, 2 hits, the weight of an Analyze allocation a0 + a1 + a2 = 100 is C(n0,a0) C(n1,a1) C(n2,a2) / C(200,100). Sum weights with an absolute between-mode hit difference at least as large as observed. This preserves within-ID dependence.
- **Secondary cell screens.** For each cell use the one-sided binomial upper tail at .20. Apply Holm to all four at familywise .05. The raw thresholds in ascending p order are .0125, .01667, .025, .05, stopping at the first failure. The first screen requires 30/100. A smaller threshold may apply later in the sequence. The two pooled 200-trial per-persona tails from stats.js are descriptive sensitivity checks only.
- **Multiplicity boundary.** The two families are separately protected. They do not supply a joint 5% guarantee across six tests. For a single combined claim report six-way Holm as a sensitivity check. Its first threshold .05/6 requires 31/100 for a cell. Do not select a family after inspecting outcomes.
- **Interaction.** Estimate (EA − EI) − (NA − NI) as the difference in mean E-minus-N scores between modes. Report its interval even if the main effects cancel. The optional exploratory permutation test in power.py uses signed outcomes −1, 0, +1 and the same allocation weights. It tests an unchanged gap for every ID, a stronger null than zero average interaction. Do not claim a mode difference because one persona produced a small p and the other did not.

### Exact design sensitivity

For k = the smallest count meeting a fixed tail cutoff, power at true hit probability q is the sum of Binomial(n,q) masses from k through n. Independent equal-probability trials are assumed here. The Holm rows use the most stringent step and give conservative marginal planning power, not the probability of at least one success across the family.

| Planned screen | k | Null tail at k | Power at 25% | At 30% | At 35% | q for 80% power |
|---|---:|---:|---:|---:|---:|---:|
| 100, single .05 | 28 | .03415 | 27.76% | 70.36% | 94.42% | 31.43% |
| 100, first of four .0125 | 30 | .01125 | 14.95% | 53.77% | 87.64% | 33.49% |
| 100, first of six .00833 | 31 | .00606 | 10.38% | 45.09% | 82.70% | 34.52% |
| 200, original single .01 | 55 | .00657 | 22.93% | 80.12% | 99.03% | 29.99% |

**Evidence for refinement 1.** Arithmetic unit tests verify integer thresholds and tails. The exact permutation calculation agrees with an independent exhaustive check of all 729 possible six-ID ternary score patterns. Across 13 synthetic boundary patterns, the JavaScript runner agrees with independent Python calculations for the cell, persona and mode tests to relative tolerance 1e−10. These are software tests only.

## Refinement 2 — Stress-test dependence, uncertainty and missingness

**Change and rationale.** A single power number hides the effect of shared targets. Add a dependence analysis and report identification bounds when trial delivery is incomplete. A non-significant result at this size cannot establish equal performance.

### Paired persona sensitivity

For planning only, let the persona hit rates be .30 and .20 in both modes. The discordance probability d ranges from .10 to .50. Sum over D following Binomial(200,d), with W conditional on D following Binomial(D,.5 + .10/(2d)). The second probability is the share of discordances favoring E. For the same 10 percentage-point effect, greater discordance makes the contrast noisier.

| d | Power at first Holm step .025 | Power at unadjusted .05 |
|---:|---:|---:|
| .10 | 99.99% | 100.00%* |
| .20 | 80.98% | 87.53% |
| .30 | 60.12% | 70.34% |
| .38 (independent margins) | 48.34% | 59.28% |
| .50 | 37.00% | 47.94% |

*Rounded from 99.99613%.

### Dependence and mode sensitivity

For a different planning case, both personas have a .30 hit probability in Analyze and .20 in Intuitive. For marginal p and within-ID correlation r, P(both) = p² + r p(1−p), P(one) = 2[p − P(both)], with P(neither) the remainder. Enumerate all 5,151 possible count triples in each mode, weight the 26,532,801 ordered pairs of triples by their independent multinomial masses, and sum the exact rejection region. The effective observation count 200/(1+r) describes variance per mode only. The test always randomizes whole IDs.

| Within-ID r | Approximate effective count per mode | Power at .025 | Rejection under .20 vs .20 |
|---:|---:|---:|---:|
| 0 | 200.0 | 48.32% | 1.81% |
| .25 | 160.0 | 39.24% | 1.87% |
| .50 | 133.3 | 32.68% | 1.92% |
| .75 | 114.3 | 28.08% | 1.96% |
| 1 | 100.0 | 22.25% | 1.61% |

If two blind rankings always agree, they share every hit or miss. Treating them as independent would understate mode uncertainty. Positive correlation can simultaneously improve paired persona sensitivity by removing common target difficulty. Session carryover, repeated judges, software updates and unequal queues can induce correlation across IDs beyond this calculation. Report drift by prespecified service windows. If mode influenced later sessions, the sharp randomization interpretation requires additional assumptions. A shared time trend does not by itself bias a valid random assignment.

### Intervals, missingness and interpretation

Use two-sided 95% Clopper–Pearson intervals for individual cell rates under the independent binomial model. For k hits in n, the lower endpoint is the .025 beta quantile with parameters k and n−k+1, and the upper endpoint is the .975 quantile with k+1 and n−k. Set the lower limit to 0 for no hits and the upper to 1 for all hits. A zero denominator has no observed rate or interval. For simultaneous contrast intervals, use 98.75% limits on each of the four cells and combine endpoints with the coefficients in power.py. This gives conservative coverage of at least 95% by the union bound, even with dependent personas, assuming valid marginal intervals. Bounds can be wide and need not invert the different hypothesis tests.

A session that never starts, a blocked connection or a prompt without verified delivery remains unscored. A valid delivered prompt followed by refusal, confirmed silence or no usable impression is a prespecified miss. A lost recording or infrastructure failure that prevents observation is missing. Preserve the assignment and a delivery log. Do not silently retry completed trials or replace inconvenient targets. Keep inferential outputs null until the scheduled experiment is complete.

If h hits are scored among s observed responses in a 100-response cell, the scheduled-cell rate is bounded by h/100 and (h + 100 − s)/100. For a contrast, multiply positive coefficients by the lower bounds and negative coefficients by the upper bounds to get the minimum, reversing choices for the maximum. With no scored responses the rate is unidentified in [0,1], both main differences in [−1,1], and the interaction in [−2,2]. These are logical bounds, not confidence intervals. Excluding missing sessions inflates estimates when failures tend to coincide with misses and depresses them when the reverse holds. Counting technical failures as misses penalizes less available services. Counting delivered refusals as misses measures end-to-end performance, which can reflect compliance.

The absolute minimum output is a row for every scheduled response, with delivery status, blocked or refusal reason, persona, mode, masked ID, response and blind ranking references, plus the correct slot and hit status only after unblinding. Above-chance matching can prompt an audit for leakage, selective scoring and replication. It cannot determine a paranormal mechanism.

**Evidence for refinement 2.** Boundary tests cover zero denominators through missingness bounds, extremes of the binomial interval, symmetric and perfectly discordant contrasts, and the interaction permutation tail. Every conditional allocation distribution sums to one within 1e−11. All five null rejection probabilities are below .025. The values above are exact finite-sum calculations up to floating-point precision.

## Reproduction and references

Run `python power.py --cross-check` in the folder containing `stats.js`. Python with NumPy 2.3.5 and SciPy 1.17.0 was used. The optional cross-check requires Node. Run `node stats.test.js` for the standalone runner checks. Neither command needs the study materials.

- [Holm adjustment and familywise error](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html)
- [Exact McNemar test](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html)
- [Clopper–Pearson confidence limits](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats._result_classes.BinomTestResult.proportion_ci.html)
- [Permutation tests and null distributions](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html)
