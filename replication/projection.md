# Exploratory repair 2 · remove directions associated with naming a decoy

The first augmentation pilot changed two wrong answers to other wrong answers. A more useful training signal might be the **difference** between a sentence and a version that rules out a scene. The two sentences retain the same intended label. This follow-up tests one fixed representation change on fresh text. It cannot alter the primary tests.

## Fit once

Reuse exactly the 100 clean and 100 paired augmented sentences in `augmented-train.csv`. Embed with the same frozen BGE model and normalize. Fit a matrix with one row per augmented vector minus its clean partner. Use the first **five** right singular vectors of the uncentered matrix as a nuisance basis, fixed in advance at one direction per possible distractor. Project each normalized vector onto the orthogonal complement of that basis and normalize again. Fit class prototypes to the 100 projected original sentences, using the usual centering and normalization. No test text, decoy label, parser, or operator field is used at prediction time. Compare with the original baseline and the 200-record augmentation from the first pilot. No rank search.

## Test once

Ask a separate writing worker, with no access to model outcomes, for ten short photographic observations per scene avoiding the scene names. It wrote the previous 40 visitor descriptions. Check duplicates, word overlap and class counts. Keep all 50 items. For each item interleave the original and all four valid exclusions using “I can safely rule out [decoy].” This yields 250 prompts, clustered into 50 groups. The template differs from both previous pilots. It still explicitly names a scene.

Report clean hits out of 50, hits across the 200 extensions, excluded-scene choices, number of groups correct on all four extensions and groups that retain their clean prediction under all shifts. Measure gains and losses against the plain classifier. Give the mean within-group hit-rate difference with a 95% percentile bootstrap interval from 10,000 resamples of whole groups within intended class (NumPy seed 189). No hypothesis tests. Check clean accuracy for collateral harm. The bootstrap conditions on this author and the five categories. A projection could also discard useful information. An invariant wrong choice still counts as a miss. This is a controlled English template experiment with synthetic text.

[Iterative nullspace projection](https://aclanthology.org/2020.acl-main.647/) and [LEACE](https://arxiv.org/abs/2306.03819) are related work on removing information from representations. Our simpler paired singular-vector heuristic uses neither algorithm and carries no guarantee of concept removal. [NevIR](https://aclanthology.org/2024.eacl-long.139/) motivates keeping the change in interpretation visible.
