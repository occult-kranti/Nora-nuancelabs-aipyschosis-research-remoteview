# Five hidden scenes · two small language models

**Completed offline, 29 December 2026.** Both models were sensitive to ordinary clues after training. Neither showed reliable identification of the hidden scene from an independent code. This was real local model inference on synthetic inputs. Emma and Nora were never queried in this experiment. Their [study register](../voice/preflight.md) remains separate.

[Download the interactive viewer](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/raw/refs/heads/main/models/Five-Hidden-Scenes.html) · [All decisions](run/outcomes.csv) · [Statistics](run/summary.json) · [Train and reproduce](reproduction.md) · [Design](protocol.md) · [Training examples](run/training.json)

## How the test worked

We drew one of five scene identities independently for each of 200 codes. Each text model saw the same five names, an identifier and either analytical or first-impression wording. The models received no images. They selected a single letter. The decision was constrained, with no free-form explanations or subjective judging. Our [original protocol](../research/protocol.md) for Emma and Nora uses free descriptions, ten target types and masked judging. Its scores would not be directly comparable to these.

We froze [FLAN-T5-small](https://huggingface.co/google/flan-t5-small), an encoder-decoder model, and [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct), a causal decoder. For each, we trained a separate linear classifier on the final hidden vector from 250 synthetic examples, including 50 with no clue. The other 200 paired short combinations of visual descriptors with the scene labels. The same forward pass supplied each original model's highest-scoring answer letter. The fitted classifier was the preselected primary method.

## Blind results

Each cell gives **hits / misses**. The expected number is 20 hits per 100, or 40 per 200 under a uniform, independent target draw. Individual two-sided exact 95% intervals are unadjusted. The final column gives one-sided binomial probabilities adjusted by Holm across two primary tests.

| Fitted model | Analytical, 100 | First impression, 100 | Overall, 200 | Rate | 95% interval | Adjusted p |
|---|---:|---:|---:|---:|---:|---:|
| FLAN-T5 | 26 / 74 | 22 / 78 | 48 / 152 | 24.0% | 18.3–30.5% | .189 |
| SmolLM2 | 19 / 81 | 16 / 84 | 35 / 165 | 17.5% | 12.5–23.5% | .834 |

- **Matched codes.** Both got 13 right and both missed 130. FLAN alone got 35 right and Smol alone got 22 right. The 6.5 percentage point difference gave an exploratory two-sided exact McNemar p of .111.
- **Instruction.** Analytical wording was higher by four points for FLAN and three for Smol. Exact two-sided randomization p values were .620 and .710. This comparison tests wording. The models computed a letter decision without generating a reasoning trace.
- **Uncertainty.** The samples are compatible with 20%. They cannot establish exact equivalence to chance or exclude all small effects. Each model has only 200 independent target draws. There is no additional independent sample from scoring the same state twice.

## What changed when a clue was supplied?

The following controls reuse the same 200 targets and prompts. We supplied either a description of the correct class or a description of one randomly chosen incorrect class. The descriptions differ from the training phrases but can contain familiar words or obvious class names. These are substantial hints.

| Model and decision rule | Blind hits | Truthful hits | Misleading hits | Chose suggested wrong scene |
|---|---:|---:|---:|---:|
| FLAN native | 34 | 86 | 29 | 93 |
| FLAN fitted | 48 | 154 | 10 | 161 |
| Smol native | 44 | 44 | 44 | 36 |
| Smol fitted | 35 | 173 | 3 | 176 |

The most informative comparisons hold the code fixed. FLAN changed from a different blind choice to the suggested wrong scene **122** times. Smol did that **136** times. A further 39 and 40 blind choices already matched the eventual decoy. Truthful clues corrected 107 FLAN errors and 138 Smol errors. One previously correct FLAN decision became incorrect. Switching a supplied clue could therefore make the same model look exceptionally accurate or extremely inaccurate.

The native Smol rule picked A, desert dunes, in every condition. Desert happened to be drawn 44 times. Native FLAN chose E, forest waterfall, on 197 of 200 blind prompts. Fixed answer order confounds label preference with letter and position biases. The classifier spread guesses across all five classes. Blind performance rose by 14 hits for FLAN but fell by nine for Smol. In this run, greater variety did not consistently improve blind identification.

### Three decisions worth inspecting

The [within-code audit](run/transitions.json) uses the first qualifying case in file order per model and pattern. The cases illustrate behavior. Frequencies above use all rows.

- **848519.** The hidden class was an erupting volcano. Blind FLAN selected that class. Blind Smol selected the forest waterfall. Given *volcanic ash plume*, both selected the volcano. Given *falling water*, both selected the waterfall. A transcript that omitted those clues could give a misleading impression of independent agreement.
- **453575.** FLAN chose the desert correctly with no clue, yet chose a volcano when given *rippling ochre sand*. It also chose the correct desert in the misleading condition. This is a counterexample to treating the classifier as a perfect cue reader.
- **883351.** Smol chose the city in all three conditions, even with the true forest waterfall clue *a curtain of spray*. Fixed responses can look like persistent judgments. The answers alone do not identify why they persisted.

## What this says about remote viewing

The [historical review](../research/monroe-tesla.md) suggested two practical rules. Keep the scoring endpoint fixed before the target is revealed. Vary a known input to see whether a decision follows it. The trained systems demonstrably extracted information from written cues. The task did not expose them to a physical transmitter, binaural audio or a human altered state. There is no evidence here of a metaphysical channel. This experiment cannot identify [Nuance’s proprietary mechanism](../research/nuance-code.md) or evaluate a human participant’s reported experience.

The strongest follow-up would counterbalance the five letter assignments and include novel scenes, neutral clues unrelated to the target and blinded free descriptions. Test whether subtle hints improve scores over a lexical baseline. Predeclare a separate test for held-out numbers, colors and motion. Tuning a model to say it has visions would confound verbal style with accuracy.

## Audit trail

1. [Protocol and commitment](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/6e19cfa66cd7f8ed2e7a75b226cdd837a3540f7c) preceded inference. [Both trained heads](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/4f60748950460dc0ec3bc198a20c5a96318d5471) are included. The [blind decisions](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/359fc6601a97a3d24554299114042e7af6613e21) were locked locally before control generation. They were pushed while controls ran, before the [public reveal](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/becfdf7f37b461bbf25132318ce2beddc8603f7e).
2. The inference script does not read the key. It uses separate prompt files. The generator and scorer need the labels. All stages ran under one operator account with access to local files. The commitment is useful for checking changes. This was neither independent custody nor externally registered research.
3. All 1,200 rows have unique model, code and condition combinations. Each of 2,400 flags agreed with its target and choice. Independent SciPy checks matched both primary tests, intervals and exploratory instruction comparisons. Recalculation from the manifests regenerated byte-identical outcomes and summary files. Desktop and mobile widths, the two methods, filters and code drill-down passed offline Chromium checks.
4. The protocol was fixed before scores. [Transitions](transitions.py), error examples, changes in answer diversity and qualitative interpretations are exploratory. No additional significance claims are made. This is an AI-assisted pilot with generated material and no independent peer review.
