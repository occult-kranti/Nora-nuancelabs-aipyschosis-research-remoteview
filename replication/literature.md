# What does a correct scene choice measure?

**Methods review • 29 December 2026**  
This focused review covers 2023–2026 research on multiple-choice evaluation, synthetic data and calibration, plus the current ARR and ICWSM calls. The observations below concern the [completed five-scene pilot](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/tree/main/models). Proposed experiments are recommendations. No study reviewed here tested Emma, Nora or a remote-viewing mechanism.

**The strongest next question is whether a classifier can use unfamiliar clues after ordinary shortcuts are controlled.** A separate blind arm can test independence from the answer key. Those questions have different success criteria. A method that learns the meaning of “ice” should improve on truthful clues and may follow an incorrect clue about ice. It has no corresponding reason to recover an independently drawn target from a six-digit code.

## What the pilot leaves unresolved

The [locked protocol](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/6e19cfa66cd7f8ed2e7a75b226cdd837a3540f7c) used a fitted linear classifier for each frozen text model. Blind hits were 48/200 for FLAN-T5-small and 35/200 for SmolLM2-135M-Instruct. Neither cleared the prespecified adjusted significance threshold. Truthful clues raised fitted hits to 154 and 173. Misleading clues drew 161 and 176 choices to the suggested wrong scene. Those are informative controls for cue following. The models never received scene pixels.

The native Smol rule always selected A. Native FLAN selected E on 197/200 blind trials. In the [prompt and scoring code](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/blob/main/models/fit.py), each letter, position and scene name traveled together. These observations cannot identify which feature drove the preference. The two readouts also received different supervision. One ranked five letter scores. The other learned a scene classifier from 250 labeled examples.

### How unfamiliar were the clues?

An exploratory check of the [training phrases](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/blob/main/models/run/training.json) and [test prompts](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/blob/main/models/run/outcomes.csv) found **21 of 25** distinct control phrases shared a content word with training clues or displayed scene names. The two models saw the same prompts, so each prompt is counted once.

| Source of a matching word | Distinct phrases | Truthful prompts | Misleading prompts |
|---|---:|---:|---:|
| Training clues | 19/25 | 148/200 | 163/200 |
| Scene names | 6/25 | 47/200 | 50/200 |
| Either source | 21/25 | 164/200 | 176/200 |

The four exceptions were *a cone spewing fire*, *office tower lights*, *smoking mountain* and *snowbound mountains*. Even those contain familiar associations. Exact word overlap measures one possible shortcut. It cannot establish what a model used, whether training contained an entire test prompt, or whether a hidden key leaked.

<details>
<summary>Reproduce these counts with Python from the repository root</summary>

The check lowercases English words, removes the listed common words and uses exact matches without stemming. It counts each unique phrase once in the first column and retains repetitions in the two prompt columns.

```python
import csv
import json
import re
from pathlib import Path

run = Path("models/run")
skip = set("a an at of the over after none".split())

def words(text):
    return set(re.findall("[a-z]+", text.lower())) - skip

train = json.loads((run / "training.json").read_text(encoding="utf-8"))
with (run / "outcomes.csv").open(encoding="utf-8", newline="") as stream:
    rows = [r for r in csv.DictReader(stream)
            if r["family"] == "flan" and r["condition"] != "blind"]

vocab = set().union(*(words(r["cue"]) for r in train))
names = set().union(*(words(r["target"]) for r in rows))
phrases = {r["cue"] for r in rows}
for source in (vocab, names, vocab | names):
    matches = {p for p in phrases if words(p) & source}
    print(len(matches), *[sum(r["cue"] in matches for r in rows
                              if r["condition"] == condition)
                          for condition in ("informative", "misleading")])
print(sorted(phrases - matches))
```

</details>

## What recent studies change

These are selected primary studies in conference proceedings and Findings. Their tasks, supervision and model scales vary. The last column gives proposed applications to this study. Published effect sizes do not predict results on the five scenes.

| Study | Evidence | Useful comparison |
|---|---|---|
| [Zheng et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/54dd9e0cff6d9214e20d97eb2a3bae49-Paper-Conference.pdf) and [Pezeshkpour & Hruschka, Findings NAACL 2024](https://aclanthology.org/2024.findings-naacl.130/) | Reordering choices changes predictions. Zheng and colleagues found strong answer-token preferences and proposed estimating those preferences from permutations. | Vary letters independently of display order. Record the selected letter, position and scene. Fit any correction on separate examples and keep the raw result. |
| [Wang et al., Findings ACL 2024](https://aclanthology.org/2024.findings-acl.441/) | The highest-ranked first token and generated answer sometimes disagree substantially, including on refusals. | Compare constrained choices with generated text under a fixed parser. Count invalid and multiple answers explicitly. |
| [Abdallah et al., EMNLP 2026](https://aclanthology.org/2026.emnlp-main.439/) | A controlled benchmark found preferences for popular distractors even when the correct answer stayed fixed. | Repeat the same layout with alternative names for each scene. A persistent scene preference after shuffling deserves separate analysis. |
| [Yan, Wang & Pan, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.717/) | On logic and inference tasks, trained probes could recover labels when answer-string scores performed poorly. Additive label corrections recovered some performance. The paper includes lexical and permutation controls. | Compare a supervised probe, full answer-string scores, a prior correction and a text-only baseline. Recovery on cued cases can arise from the clue. A probe advantage alone cannot identify the source of information. |
| [Xie et al., EMNLP 2024](https://aclanthology.org/2024.emnlp-main.1007/) and [Qiu et al., EMNLP 2026](https://aclanthology.org/2026.emnlp-main.1592/) | Token-specific temperatures can improve calibration. A common positive temperature preserves the ranking and cannot repair an incorrect top choice. | Report accuracy and probability quality separately. Test transfer of a frozen calibration rule across truthful, blind and misleading cases. |
| [Chung et al., ACL 2023](https://aclanthology.org/2023.acl-long.34/) and [Li et al., EMNLP 2023](https://aclanthology.org/2023.emnlp-main.647/) | Diversification can reduce label fidelity. Subjective tasks and examples were more difficult for classifiers trained on synthetic data. | Audit clue ambiguity separately from lexical variety. Distinguish the known generator label from a reader’s judgment of what the text describes. |
| [Springer et al., Findings ACL 2025](https://aclanthology.org/2025.findings-acl.1160/) and [Lago et al., Findings EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.1789/) | Gains for text embedders varied across tasks. Lago and colleagues compared how models learn synthetic and human-written examples across several tasks. | Stratify transfer by clue source, vocabulary and template. Report each group, including losses. Use independently authored material for claims about human descriptions. |
| [Oren et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/46e624c244cff669223d488defd4e835-Abstract-Conference.html) and [Zhang et al., ACL 2026](https://aclanthology.org/2026.acl-long.1390/) | Oren’s order test relies on exchangeable benchmark examples. Zhang’s filtering method controls the expected fraction of contaminated examples retained as clean under its assumptions. Sensitivity still depends on the detectors. | Preserve generation dates, split manifests and access records. Grouped, repeated prompts violate a naive row-exchangeability assumption. A negative detector result cannot certify secrecy. |

## Design choices for a fresh test

1. **Separate the answer from its presentation.** One balanced diagnostic uses 25 layouts. Number slots 0–4. In slot `j`, show scene `(j + a) mod 5` with letter `(j + b) mod 5` for every pair of offsets `a, b` from 0 to 4. Each scene–letter pair visits every slot once. Randomize the initial scene and letter lists independently per code to vary neighbors. Cyclic layouts do not exhaust all orderings. Reuse the same layouts for matched conditions. Map letter predictions back to scenes before scoring. Keep a scene-trained classifier in scene coordinates.
2. **Test shortcuts directly.** Train a word and character n-gram baseline using clues alone under the same split. Include a constant predictor, a shuffled-training-label probe and a neutral phrase matched for length. Hold out entire cue families before fitting. Compare familiar words in new combinations, unseen content words, paraphrases and ambiguous clues. A five-output head can test new descriptions of known classes. Evaluating entirely new classes requires a different scoring rule.
3. **Preserve enough information to evaluate confidence.** Record token IDs in context, whitespace, chat template, padding, model revision and all five native logits from the model’s output. Record fitted scores separately. For a full-string comparison, fix the response format, termination rule and length treatment before scoring. A sum of token log probabilities and a mean per token answer different questions. The pilot’s two winner margins cannot reconstruct a five-way probability distribution.
4. **Distinguish two kinds of calibration.** Subtracting a fitted label prior can change the winner. Dividing all scores by the same positive temperature changes confidence while preserving the winner. Fit corrections on a disjoint development split and freeze them. A softmax restricted to five letters gives a distribution conditional on those options. A ridge score needs its own probability mapping. Report top-choice accuracy, reliability by confidence band with counts, mean negative log probability of the true scene and multiclass Brier score summed over five classes. Uniform predictions score `ln(5) ≈ 1.609` and `0.80` on the last two measures. Lower is better.
5. **Protect the unit of inference.** Generate new identifiers and independent targets after freezing the models, dictionaries and analysis. Isolate the key from inference, lock blind decisions before creating controls and retain failed runs. Predeclare one decision per code or a fixed aggregation rule, tie handling, smallest effect of interest, sample size and multiplicity correction. Resample paired contrasts by code. If generalizing to new language, quantify uncertainty across phrase families too. Repeating a layout never creates another independent target.

## What current review standards would require

**ACL Rolling Review.** The [call](https://aclrollingreview.org/cfp), [author checklist](https://aclrollingreview.org/authorchecklist) and [review form](https://aclrollingreview.org/reviewform) favor an original, completed contribution to language processing. A useful paper would quantify which apparent gains survive changes in representation, wording and label assignment. The pilot alone cannot establish that result. Include the required **Limitations** section, anonymized artifacts and a discussion of plausible misuse. The current [calendar](https://aclrollingreview.org/dates) lists 4 January 2027 for the paper and 6 January for service registration. It gives the separate Responsible NLP form a 48-hour window after the paper deadline. ACL 2027 commitment is a separate step on 15 March.

Use the [Responsible NLP questions](https://aclrollingreview.org/responsibleNLPresearch/) to map claims to evidence. Include model and data licenses, synthetic data generation and exclusions, trainable versus frozen parameter counts, compute, dependencies, tuning, random variation, uncertainty and missing information. Identify all substantive AI help with research, prose, code and evaluation. Human authors must verify the references and results. The [ACL Code of Ethics](https://www.aclweb.org/portal/content/acl-code-ethics) applies. Do not imply ethics clearance or participant consent that has not been obtained.

**ICWSM 2027.** The [scope statement](https://icwsm.org/2027/) explicitly excludes standalone LLM analyses using only non-Web and non-social-media data. A relevant separate study could measure how often public retellings omit clues supplied earlier in an original conversation. Define a sampling frame, link reposts to the original, code first speakers and timestamps independently, report disagreement and missing originals, and estimate uncertainty by source conversation. That design can measure omissions. It cannot infer changes in audience belief from view counts.

The [submission rules](https://icwsm.org/2027/submit/) list 15 January 2027 at 23:59 Anywhere on Earth, double-blind full-paper review and a mandatory unaltered checklist after references and before appendices. The call requires generative-AI disclosure and excludes acknowledgments during review. Confirm anonymous placement with the chairs. The linked checklist preview was unavailable for item-level verification. For any human material, document permissions, ethics review status, consent where applicable, privacy, retention and reidentification risk under [AAAI ethics guidance](https://aaai.org/about-aaai/ethics-and-plurality/). Avoid publishing searchable quotations, usernames or voices unnecessarily. Keep synthetic findings separate from claims about actual users or products.

These rules were checked on the review date. Neither submission nor compliance is asserted. Avoid concurrent review of substantially overlapping full papers.
