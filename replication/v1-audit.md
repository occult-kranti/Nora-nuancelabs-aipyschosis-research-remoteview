# V1 audit of the five-scene experiment

**The blind result survives rechecking. The cue controls are much easier than the phrase split suggests.** A lookup table built from training words and the five menu labels would average 85.6% correct with truthful cues. The fitted models scored 77.0% and 86.5%. This comparison establishes a plausible shortcut. It cannot show which features either model used.

This is a retrospective audit of the [released offline pilot](../models/README.md). Run `python -B replication/audit_v1.py` from the repository root for the [diagnostic output](v1-audit.json). It uses Python's standard library and the local V1 files. No model inference runs. The script checks the retained receipts and local digests, reconciles all 2,400 decisions with the locked predictions and labels, and recomputes the primary probabilities, interval endpoints and exploratory tests. It cannot establish custody, timing or the provenance of a prediction.

## What the training split measures

The 250 training rows have 50 examples per scene, evenly split across wordings. Within each scene, 40 cross eight adjectives with five nouns. Ten provide no cue. Training and test codes are disjoint. All 65 descriptive words map to exactly one class. The 50 blank cases have balanced labels but no predictive signal by design. In a single fit, a flexible classifier can still associate incidental code patterns with labels. The number of representation features (512 or 576) exceeds the number of training examples. Regularization limits this risk without measuring transfer across training draws.

None of the 25 control phrases repeats a complete training phrase. Yet 19 contain a training word, and 21 contain a training or menu word. The same prompt format and scene inventory recur throughout. The four phrases without exact lexical overlap account for 36 truthful trials. FLAN matched 27 and Smol matched 36. Three phrases still share prefixes such as *tower* with *towers*, *smok* with *smoky* and *snow* with *snowy*.

| Post-hoc cue rule | Truthful cues covered | Expected truthful hits | Expected misleading hits |
|---|---:|---:|---:|
| Exact training word | 148/200 | 158.4 | 7.4 |
| Include menu words | 164/200 | 171.2 | 4.8 |
| Also try four-letter prefixes when unmatched | 190/200 | 192.0 | 1.8 |

The rule looks up lowercase alphabetic words in the cue only. It chooses uniformly among matching classes or all five if unmatched. The table gives expectations, without sampling guesses. The prefix rule was devised after inspection. Its 96% expected truthful accuracy applies only to the vocabulary tested here.

Each truthful phrase occurs 4–13 times. Weighting each phrase equally gives 80.3% for FLAN and 85.7% for Smol. Truthful and misleading cues reuse the same phrase inventory. A misleading cue always excludes the actual target, so following it perfectly scores zero. Include a separately randomized cue independent of the target to measure distraction without forced conflict.

## Blind sensitivity

| Fitted model | Hits | Equal-weight class recall | Expected hits given margins | Conditional upper-tail p |
|---|---:|---:|---:|---:|
| FLAN | 48/200 | 23.5% | 40.505 | .107 |
| Smol | 35/200 | 16.9% | 40.070 | .838 |

The sensitivity test permutes labels over fixed guesses, preserving both class histograms. Exact combinatorial counts give the unadjusted tails above. The planned independent-draw tests remain primary, with Holm-adjusted p values .189 and .834. The first Holm cutoff needs 52 hits. A single model has 39.8% probability of crossing it at a true 25% rate, rising to 90.7% at 30%. This limits conclusions about small effects.

## Replication priorities

1. Lock lexical baselines first. Partition by phrase family, screen shared roots and menu terms, and report new-word performance separately. Repeat across fresh training draws with and without blank examples.
2. Counterbalance scene positions and answer letters. Native FLAN chose one letter 197 times in 200 blind trials and native Smol chose one 200 times. Separate content preferences from letter bias.
3. Use fresh codes, independent custody and a sample sized for the smallest effect of interest. Keep each code as the paired unit. Treat repeated cue templates as clusters when generalizing to new language. Wording tests cover the supplied instructions only.
