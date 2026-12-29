# Ten research and implementation rounds

Each row documents a change to the study or software and how it was checked. These are project review rounds. No claim of external peer review or repeated model experiments is made.

| Round | Problem found | Change and check |
|---:|---|---|
| 1 | The viral account can make an association look like identification. | [Separated assertions by speaker](../research/archival/audit.md). The 06:55 siren predates the 07:28 disclosure. The 11:32 reaction follows the fountain. The later recollection conflicts with the original sequence. |
| 2 | A repost, caller confirmation and multiple guesses can be counted as independent evidence. | [Coded contributions](../research/archival/episodes.csv) by function, prompt context and prior feedback. One sport example is a within-recording comparator. [Reanalysis](../research/archival/audit.py) reproduces 37 selected units and tests the repost mapping at 6/12 and 5/12. |
| 3 | Retrospective descriptions of “remote viewing” mix different tasks. | [Compared six design families](../research/experiments.md). Traced the SAIC rank-order design, the rejudging exchange, manuals and later stopping-rule evidence. Kept the target fixed before speech. Rejected retrospective partial-credit scoring. |
| 4 | The label “AI psychosis” could suggest clinical conclusions and venue claims could outrun the data. | [Separated clinical records, simulated behaviors and experimentally measured beliefs](../research/psychosis.md). [Mapped ICWSM and ARR expectations](../research/review-standards.md) to distinct research questions, ethics and reporting gaps. Added limitations and disclosure to the [paper](../research/archival/manuscript.md). |
| 5 | A 55/200 threshold would answer the wrong question for four 100-response cells. | Recomputed [exact binomial and Holm thresholds](../research/quantitative.md). The first four-way screen requires 30/100. Verified boundary conditions with two implementations and 13 independent synthetic patterns. |
| 6 | Treating paired replies as independent overstates precision. | Added a paired persona test, whole-pair mode permutation, missingness bounds and dependence sensitivity. [Power code](../study/power.py) checks 729 small outcome patterns. The mixed GUI convolves ten within-category distributions and passes a separate small allocation test. |
| 7 | A hidden tab or guessable directory does not prevent the operator from inspecting a target. | Built separate encrypted custody and operator files. Reconstructed all 1,000 CC0 candidates byte-for-byte and verified 1,000 different generated illustrations. [Vault tests](../study/custody/test_vault.py) and [integration tests](../study/test_study.py) reject missing evidence, mismatched locks and altered key material. |
| 8 | A photograph-only pool omits symbols, motion and simple controls. | Added ten categories and 25 original illustration variants. Reviewed a contact sheet, checked 420 SVG samples and checked animation cycles. Each mixed run has 20 paired sets per type with 10 per wording. Judges see shuffled candidates without a target marker. |
| 9 | A scorer could hide a bug behind plausible random output. | [Ran scripted controls](../lab/benchmark.json). Independent guesses averaged 20.06%, first slot 20.14%, ID modulo five 19.91%. Known 30% leakage yielded 44.12% in the exposed cell. Full access yielded 400/400 in the example. Misleading empty runs are blocked. |
| 10 | A lab design alone may fail on a real device or during file transfer. | [Browser test](../lab/browser_test.py) checked viewport widths 320, 390, 760 and 1300, ten gallery types, media exports and a simulated file transfer through every role without external requests. Tested live access as a distinct feasibility check. Both selections remained behind a microphone barrier. No trial response was obtained. |

## Remaining threats

The archival coding needs independent verification and broader sampling. A judge can recognize paired sets, and a model can repeat prior prompts. New studies require trustworthy custody, a separate witness, an approved route for the data, documented session isolation and a fresh replication. One final conclusion cannot be selected from multiple exploratory categories after viewing results. The build uses no paid model service. GIFs have deterministic frame sampling. Real-time WebM recording may skip frames under load.

## Study status

| Persona | Instruction | Scheduled | Delivered | Scored | Hit rate |
|---|---|---:|---:|---:|---|
| Emma | Analyze | 100 | 0 | 0 | Undefined |
| Emma | First impression | 100 | 0 | 0 | Undefined |
| Nora | Analyze | 100 | 0 | 0 | Undefined |
| Nora | First impression | 100 | 0 | 0 | Undefined |

This table is the plan and initial status for the **one** 200-pair experiment. GUI, photo and offline-generator options are alternative implementations. They are not three independent completed samples.
