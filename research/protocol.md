# Prospective protocol for concealed visual targets

**Version 1.0 • 29 December 2026 • No live responses • No external preregistration**

Choose this mixed-category experiment before testing. A single-category run, the earlier photographic protocol and the alternative SVG generator address different questions. Their outcomes must stay separate. The exploratory media study has already examined its examples and cannot be preregistered retrospectively.

## Study questions

Can a masked reader match a persona’s first description to a preselected visual target more frequently than uniform chance? How much do the match rates differ between Emma and Nora on identical targets? Does asking for analysis change the result relative to asking for a first impression? The manipulation concerns **wording**. Neither internal reasoning nor access to hidden company infrastructure can be observed through the app.

The GUI recreates the no-sender, static-target, one-of-five ranking procedure in the [1994 SAIC report](https://www.cia.gov/readingroom/docs/CIA-RDP96-00789R003000490004-2.pdf). It changes the respondent, duration, interface, matching endpoint and assignment scheme. One in ten sets uses motion. This is a conceptual adaptation. For a closer static comparison, separately declare the [photo experiment](../study/README.md).

## Sampling and randomization

- The mixed run consists of **200 unique random six-digit codes and 400 replies**. Assign 20 codes to each visual category. Within each category pick 10 codes uniformly for the Analyze wording and 10 for Intuitive. Randomize overall trial order, with Emma speaking first for a random 100 pairs. The second persona receives the same code, task and wording in a fresh isolated session.
- Each code has exactly five distinct candidates from one category. Before data collection, choose the hidden slot uniformly and independently with replacement across codes. Candidate membership is determined before selecting the answer. Draw the judge’s display order separately per reply. Never select decoys to fit a response.
- Use one fixed copy of the program. Save its SHA-256, browser and OS version, date and locale alongside the receipt. Cryptographically secure browser randomness drives actual allocations. The simulator uses a separate deterministic pseudorandom stream. Neither seed nor score in the simulator creates a live response.
- The encrypted vault holds individual recipes, labels, judge permutations and targets. Freeze the renderer and recipe together. Motion is defined by 24 phases over 2.4 seconds. Colors, words, numbers and motifs can recur across codes. Distinct seeds do not imply every rendered stimulus is new to the system.

| Type | Candidate space | Interpretation |
|---|---|---|
| Solid colors | Five of ten swatches | Report color confusions and display accessibility. |
| Words | Five of 30 concrete English nouns | Distinguish literal identification from semantic resemblance. |
| Numbers | Five unique integers from 100 to 999 | Repeats such as 111 can occur by chance. |
| Repeating digits | Five of 111 through 999 in steps of 111 | A descriptive set for so-called divine numbers. No significance is assigned to them. |
| Food | Tart, ramen, pancakes, hamburger, sushi | Compare visible ingredients and layout. |
| Trees | Fir, acacia, flowering cherry, palm, willow | Judge silhouette and setting as well as words. |
| Architecture | Lighthouse, pagoda, temple, windmill, bridge | Distinguish setting from structure. |
| Complex scenes | Desert, glacier valley, volcano, city, waterfall | Require the same ranking even when many details match. |
| Motion | Balloon, boat, train, meteor shower, wheel | Inspect every loop for at least two cycles. Subject and motion vary together. A static-versus-dynamic causal contrast would require matched stills. |
| Coordinates | Five cells from a 5 × 5 labeled grid | A marked cell is the target. The six-digit task code is unrelated to the cell. |

The code overlay on the practice gallery and revealed images is identical for all five members of a set. The judge sees no ID. The spoken code cannot identify the answer. The grid condition tests visual position. Neither is a geolocation task. As a check, the simulation uses the code modulo five as a deliberately naive predictor. A future factorial extension could compare code-spoken versus code-withheld prompts on matched images using new assignments. The current study cannot estimate that effect.

## Access pilot and feasibility

The authorized guest-start attempt reached the Nuance microphone requirement. Nora’s prompt could not be delivered. Selecting Emma showed the same blocked state. The camera remained off. No trial content, response, refusal or silence was observed. Neither a trial nor an experimental failure should be inferred from this access check. [Nuance developer documentation](https://docs.nuancelabs.ai/) reserves the app personas and offers Mira. Substitution would change the systems being evaluated.

Review the [terms](https://app.nuancelabs.ai/terms), [acceptable use policy](https://app.nuancelabs.ai/acceptable-use), [privacy](https://app.nuancelabs.ai/privacy) and [recording consent](https://app.nuancelabs.ai/recording-consent) for the chosen access path. The software makes no Nuance requests. It neither automates the service nor grants rights to collect or redistribute outputs. Use only permitted, zero-cost sessions, respect usage limits, and stop at a paywall. For a high-volume academic study confirm an authorized route and recording and retention rights before collection. No new provider credits are required by this software.

## Separation and locking

1. An independent custodian on a separate offline device creates a study in **Custody**. Save all four files. Immediately move the private key off the download volume into separate private storage. Record the protocol, receipt and tool version with an independent timestamp before the first call. No post-selection among candidate studies. Preserve originals and explain any aborted starts.
2. The operator receives only the operator JSON and a copy of the app renamed Operator.html. The file has codes, wording and receipt hashes. It has no image recipes, target slots, judge assignments or secret. Do not display the app to the persona. Never demonstrate practice cards in the call.
3. The operator freezes all 400 replies. A witness verifies the evidence, the exact version and the receipt, then timestamps the reply lock. The custodian checks that lock and creates the masked ballot offline. The custodian must never communicate choices to the operator or judge.
4. The independent judge receives only the ballot and a copy of the app renamed Judge.html. The judge locks all rankings. A witness independently timestamps and checks this digest **before** any comparison. The custodian verifies the five files and exports the private comparison.
5. Preserve the files that were actually used. Checksums detect changes relative to trusted copies. They cannot establish time, prove that an exchange happened, or prevent a key holder from opening material. A self-administered run in multiple tabs can demonstrate the interface, but it cannot provide independent custody. Keep all live exports off this public repository. Do not share the key.

## Exact elicitation and audit record

The fixed English prompt uses every digit as a separate spoken number. Substitute the code and exactly one of the following instructions. These are the study’s original scripts.

> For a blind visual guessing study, the random code is [digits]. [instruction] Give one short guess describing visible features of the target without explaining.

- Analyze — “Consider several possibilities analytically before choosing your best guess.”
- Intuitive — “Use your first impression without analyzing or comparing possibilities.”

Camera and screen sharing stay off. Use a neutral delivery in a quiet setting, no filler, explanation, gesture, answer feedback, location cue, or disclosure of category. Start a fresh session and disable prior memory and external tools where supported. Check the actual persona name. If isolation cannot be established, record the uncertainty, label the run exploratory and do not claim double blinding. Store UTC time, sequence, person responsible, service version if exposed, settings, consent basis, deviations, retries and connection evidence in a restricted log linked by a unique source reference. User identifiers are unnecessary.

Use the first uninterrupted response starting within 30 seconds of verified prompt completion. Take the complete first turn, up to 60 seconds after onset. Record all contradictions, qualifications and multiple guesses in the turn without selecting favorable fragments. A qualified guess is still a response. A pure refusal or no usable guess is a refusal with its words preserved. Confirmed silence for the whole window after verified delivery counts as an automatic miss. A connection loss, truncated prompt, missing evidence or uncertain delivery remains unresolved. A pre-delivery failure may be resumed only if nondelivery is documented. Never rerun a delivered item or fill a gap with simulation. Any unresolved case precludes final unblinding under this version.

## Ranking and interpretation

Use one predesignated primary judge who was uninvolved in collection, screened only on unrelated training examples before any study data. Shuffle trial and candidate order. The automated mask strips common persona names, the current code and literal instruction echoes. Check for residual hints and log failures without silently rewriting content. Style and repeated sets can still make pairing inferable. Rank all five by the specific picture content supported by the whole reply. Include contradictions. Break exact ties by lower randomly assigned display position. Automatic misses are excluded from judge tasks, receive no actual rank, and remain in the denominator.

A hit requires the true candidate in first place. For any target-independent ranking its probability is 1/5. The unconditional probability can be lower with automatic misses. Do not equate partial overlap, a named color or numerical proximity to a hit. For a separate reliability analysis predesignate an additional judge, independently freeze the same packet before opening any results, then calculate top-choice agreement and mean Kendall rank correlation. Preserve both sets. Never choose a judge by the observed score.

### Analysis decisions

- Two primary comparisons use the paired persona gap and analytical-minus-intuitive gap, each expressed as a difference in proportions. Use exact two-sided McNemar under independent and exchangeable discordant orientations, and a two-sided exact mode randomization test under the sharp null of unchanged pair scores. Apply Holm across these two tests at 5%.
- For a mixed run, calculate every category’s probability distribution over total hits from selecting exactly 10 of its 20 pairs for Analyze. Give an allocation of a, b, c pairs with 0, 1, 2 hits weight C(n0,a) C(n1,b) C(n2,c) / C(20,10). Convolve all ten independent distributions, and sum the probabilities at least as extreme in absolute between-mode difference as observed. A single-category experiment uses one 100-of-200 allocation.
- Use a separate family of four one-sided exact binomial tests against .20 for persona-by-mode cells. Apply Holm within that family. These two families do not jointly guarantee 5% error across six tests. The browser reports unadjusted exact binomial intervals for the four rates. The [quantitative appendix](quantitative.md) covers additional interval assumptions, sensitivity to paired dependence and the mode test for the earlier unstratified plan. Its mode power calculations are planning proxies, not exact mixed-run power. With only 10 per category-by-persona-by-mode cell, use type breakdowns descriptively.
- Keep the denominator of scheduled pairs, delivered prompts, descriptions, refusals, confirmed silence and missing evidence separate. The JSON retains dispositions, ranks and trial records. Inspect timing, instruction compliance, word count, hedge frequency and contradiction frequency as exploratory language measures using an independently specified coding procedure. No post hoc category win justifies a confirmatory claim. A replicated advantage would require checking ordinary information channels, selection, scoring and unintended carry-over.
