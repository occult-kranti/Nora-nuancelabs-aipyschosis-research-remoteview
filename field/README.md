# Can models match two remote-viewing reports from the same project?

**29 December 2026 · Archival study · Free CPU runs**

The most useful change was keeping more of each description. On **25 additional projects**, lifting a 48-word cap raised the word matcher's score from **22 to 27 of 50**. This was an exploratory test on previously scored examples. In the planned comparison, training a neural layer on 100 reports **reduced** BGE accuracy from 78 to 67 of 240. The trained layer also memorized random labels.

[Download the offline viewer](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/raw/refs/heads/main/field/Remote-Viewing-Lab.html) · [Reproduce or try your own reports](reproduction.md) · [Evidence review](review.md) · [GitHub tools](tools.md)

A query contains words from one archived account. The model must pick the account filed under the same project from five alternatives, all from a different speaker slot. **A hit means the two records belong together in the archive.** Shared instructions, dialogue, editorial choices, prior knowledge or real similarities between accounts can all produce hits. We cannot verify the original blinding or factual claims. The experiment supplies candidate texts to the matcher. It does not ask a model to perceive a hidden target. No Emma or Nora session contributed data.

## What changed in the training set

We used [Courtney Brown and The Farsight Institute's transcript collection](https://huggingface.co/datasets/courtnoski/Farsight-SRV-Transcripts), which explicitly permits training with attribution. It contains project summaries and other material alongside session sections. We used a specific JSONL file and recorded its digest. Of 318 rows, 49 contained all four selected session headers. We excluded two with multiple rounds and two with repeated openings. The sample favors projects with stable formatting and long contributions from recurring speakers.

| Partition | Project rows | Session sections | Use |
|---|---:|---:|---|
| Training | 25 | 100 | Learn vocabulary weights, projections and blends |
| Initial evaluation | 20 | 80 | Compare models on new projects with the same four speaker slots |
| Follow-up | 25 | 50 | Evaluate four other header slots in two pairs |
| Total | 70 | 230 | No shared project row across partitions |

We removed headers, skipped 60 introductory words per section, and read up to 600 alphabetic words. The first model kept up to 48 occurrences from a [300-term English dictionary](sensory.txt). This reduces incidental cues but can remove syntax, location relations and distinctions between observation and interpretation. Header initials are proxies for speakers. We did not verify identities. Recurrent themes and undisclosed pretraining overlap remain possible.

The [data audit](run/quality.json) compared the underlying windows, including words excluded from training. Of 8,000 training versus initial evaluation pairs, 24 shared at least one ten-word sequence. The largest Jaccard similarity of ten-word sequence sets was 0.0034. Only one of 5,000 training versus follow-up pairs shared such a sequence. These tests can miss paraphrases. We retained the locked splits.

## Planned comparison

The 25 training projects contributed 300 ordered cross-speaker pairs. For each query the other 24 projects from the same reference speaker supplied distractors. We fitted separate 32-dimensional linear layers over frozen [BGE](https://huggingface.co/BAAI/bge-base-en-v1.5) and [SmolLM2](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) representations, plus scrambled-label controls. Their 24,576 and 18,432 trainable weights leave considerable room to memorize. Neither base model was updated. See the [objective, seeds and controls](protocol.md) and [training traces](run/training.json).

| Method | Hits / 240 | Misses | 20 choices, hits / 240 | Caption control, hits / 100 |
|---|---:|---:|---:|---:|
| Word TF-IDF | 78 | 162 | 32 | 52 |
| BGE frozen | 78 | 162 | 24 | 71 |
| BGE fitted | 67 | 173 | 24 | 60 |
| BGE shuffled training | 60 | 180 | 16 | 54 |
| Smol frozen | 66 | 174 | 30 | 38 |
| Smol fitted | 70 | 170 | 23 | 33 |
| Smol shuffled training | 70 | 170 | 31 | 34 |

Each of four panels contains five projects. Twelve ordered speaker pairs per project give 240 correlated decisions from **20 projects**. Treating them as 240 independent trials would overstate precision. On five choices, the fitted BGE layer gained 18 matches and lost 29 versus frozen BGE, a **4.6 percentage point decline**. Panel changes were −2, −3, −7 and +1. Both correct and scrambled BGE assignments reached 100% on training. Smol's four extra matches are hard to interpret given its shuffled control tied it.

Random realignment of speaker slots within panels gave a mean of 48.3 BGE-fit matches across 5,000 draws, with a central 95% range of 34–63. Rebuilding the panels 100 ways while preserving actual pairings gave 58–83. This sensitivity to decoys is a reason to publish the full schedule. Archive labels lack the random assignment required to interpret this as an experiment on anomalous perception.

The [caption control](https://doi.org/10.6084/m9.figshare.20103365) uses Julia Mossbridge's 2022 Bial-funded data. We grouped **post-display** descriptions by exact link, retained 50 of 54 eligible pairs in complete panels and scored both directions. Typed descriptions followed image display in the [study procedure](https://doi.org/10.31156/jaex.24743). We did not train on them. Link equality is an imperfect image identifier. Reversing candidate order changed 23 lexical choices due to ties, compared with zero for BGE. This makes lexical comparisons fragile for sparse captions. Adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) per DataCite.

## Can a smaller model generalize?

We designed the [second study](transfer-plan.md) after seeing the first. It learns only two independent parameters. Five new panels use 25 additional projects, with both directions evaluated. The learned weights were 83.0% lexical, 10.7% frozen BGE and 6.3% frozen Smol. A second version trained on early and late crops as well, expanding 300 pairings to 2,700 correlated examples from the same 25 training projects.

| Method | Hits / 50 | Misses |
|---|---:|---:|
| Word TF-IDF | 22 | 28 |
| BGE frozen / fitted | 21 / 13 | 29 / 37 |
| Smol frozen / fitted | 17 / 21 | 33 / 29 |
| Equal blend | 21 | 29 |
| Learned blend | 23 | 27 |
| Learned blend with crops | 23 | 27 |

The cropped blend gained six and lost four versus equal weights. Omitting the panel containing the one short section left both at 18/40. With every candidate from the relevant speaker pair, the cropped blend retrieved 10/30 among 15 choices and 5/20 among ten. More crops yielded no gain over the simple blend. There is no independent replication yet.

## Filter experiment after seeing both evaluations

The 48-word limit removed 1,472 of 5,922 training matches. Ten training windows contained a retained term immediately after *no*, *not*, *never* or *without*. For example, a fictional report saying “not blue” would contribute “blue.” We tested a mask that drops the next word when it is a dictionary term. It misses longer dependencies. We refitted the word weights for each variant on the same 100 training reports and applied the corresponding filter to evaluation texts. This measures the full processing change and cannot isolate a training-only effect.

| Processing | Initial hits / 240 | Gained / lost vs original | Follow-up hits / 50 | Gained / lost vs original |
|---|---:|---:|---:|---:|
| Original cap | 78 | 0 / 0 | 22 | 0 / 0 |
| Cap with mask | 80 | 3 / 1 | 21 | 0 / 1 |
| All sensory matches | 83 | 25 / 20 | 27 | 7 / 2 |
| All with mask | 84 | 26 / 20 | 26 | 6 / 2 |

**Recommended next test.** Freeze the uncapped lexical matcher against the original cap on fresh projects. It improved both sets without a decision about negation. The mask's direction changed across sets. Never pick the best filter separately for each evaluation. More words may also capture repeated task instructions. A stronger corpus would tag facilitator turns, observation, inference and reveal separately using two independent annotators blind to the target. Measure agreement, retain unresolved cases and publish counts by source. No such manual annotation has been performed here.

## Independent calibration question

Can a human confidence value estimate whether the recorded judgment was correct? The [time split](calibration.md) uses 4,603 training rows and all 1,074 final-year rows from one historical archive. All 825 session totals were checked against the published derivative. **553 hits and 521 misses** describe the original judgments. The fitted model classified 531 of those outcomes correctly at the 0.5 threshold.

Mean Brier loss was 0.250788 for confidence, 0.250057 for a constant training hit rate and 0.250000 for a fixed half probability. Lower is better. The difference versus training rate was +0.000731 with a 95% grouped bootstrap interval of −0.000919 to +0.002041 using 30 connected session and feedback-day groups. There was no clear predictive improvement. Neither the timing of confidence entry relative to feedback nor generalization to other people is established. Retain the [Open Data Commons attribution](run/ATTRIBUTION.txt) for Greg Kolodziejzyk and Adrian Ryan.

## Evidence and audit trail

- [Primary decisions and controls](run/scores.csv) · [Detailed summaries](run/summary.json) · [Follow-up decisions](run/transfer.csv) · [Filter comparisons](run/ablation.csv) · [Confidence ledger](run/calibration-results.csv)
- [Archived design](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/87bc8b042665da508274d0e4dd5b07efe7e00ac1) → [Fitted heads](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/f4e7748297b2af3bfa542794208540fcb977af4b) → [Results and follow-up plan](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/6aa8ff122aeea256c1dde8db6c04bb3eed425a98) → [Locked blends](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/16bf5fedd404b212f1652a5edb5945dbabaa6cdd)
- [Training literature and safeguards](methods.md) · [Study design review](review.md) · [Implementation review](tools.md)

These commits document sequencing within one team. This secondary analysis has no external preregistration, independent custody, formal ethics approval or peer review. No enrollment or live Nuance calls took place. Keep private reports and personally identifying information out of public uploads.
