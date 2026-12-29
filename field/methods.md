# How the research changed the pipeline

Focused review through 29 December 2026. We searched for remote viewing, associative remote viewing, blind ranking, transcripts and computational judging, then followed methodological and data links. We used Hugging Face, Zenodo, Figshare, journal pages, PubMed, ACL Anthology, arXiv and public GitHub projects. We prioritized sources with enough detail to reconstruct sample selection, supervision or scoring. This is a targeted review with no systematic coverage claim. A source's availability says little about the strength of its evidence.

## Decisions from the literature

| Evidence | Adaptation and limit |
|---|---|
| [Gao, Yao and Chen, SimCSE, EMNLP 2021](https://aclanthology.org/2021.emnlp-main.552/) | Contrastive learning can train a model to rank related texts together. We used explicit cross-speaker project pairs. Same-project reports can cover different questions, so these positives are weak labels. |
| [Solatorio, GISTEmbed, 2024](https://arxiv.org/abs/2402.16829) and [Moreira et al., NV-Retriever, 2024](https://arxiv.org/abs/2407.15831) | Distractor selection matters. Mining the most similar texts as negatives could penalize genuine overlap between two historical projects. We used all 24 alternatives from one reference speaker for each training query and disclosed the risk of related themes. We did not implement either paper's mining algorithm. |
| [MMTEB, 2025](https://arxiv.org/abs/2502.13595) | Embedding evaluation benefits from diverse tasks and domains. We separated report grouping, paired captions after display and new header slots. Scores from an embedding leaderboard cannot establish performance here. |
| [Weiler et al., Explore, 2026](https://doi.org/10.1016/j.explore.2026.103506) | A related out-of-body perception study compared 13 descriptions with 100 candidates per trial using embedding similarity and ranks. A known-signal check and the actual concealed-target test address different questions. Our known-image description control and wider candidate comparisons illustrate that distinction. Our archival reports lack equivalent assignment records. |
| [Wanjau, 2026 preprint](https://doi.org/10.5281/zenodo.24918927) and [supplement S1](https://doi.org/10.5281/zenodo.24916663) | Five paraphrased historical accounts and five authored controls are useful for examining judges. Those examples would mix author and source differences with performance if treated as independent original trials. We excluded them from training. |
| [Stevens and Roberts, 2025](https://fbial1.yggycloud.com/getmedia.aspx?guid=143ebf558e519f286aed09b96366486f#page=13) and the [1995 AIR evaluation](https://irp.fas.org/program/collect/air1995.pdf) | Viewer and judge choices can differ. An earlier target mentioned in dialogue can narrow a later candidate set. Preserve all branches and compare to cue-only controls before interpreting matches. See the [longer evidence review](review.md). |

These are design inspirations. We measured two public base models and smaller statistical alternatives on CPU. We did not establish a state-of-the-art result.

## Software and dataset screening

The [repository comparison](tools.md) links to the actual implementations inspected. ARVC Judge-Only and RemoteView AI Lab informed complete rankings and external randomization. RV-AI motivated a comparison with scrambled pairings. Sealed-Psi suggested a transparent lexical comparison. AI RV Harness illustrates the difference between rating an already revealed target and ranking alternatives. Social RV documents multiple generations of judging. These observations came from source review. We did not run third-party study code or infer anything about Nuance's private model weights.

We excluded a public LoRA recipe because instruction examples and report summaries can teach the format or include the answer. Social RV's research export requires separate access. A link to an [OBRV archive](https://doi.org/10.6084/m9.figshare.12192474.v3) in a [2020 study](https://www.aap-akademie.at/mt-content/uploads/2021/12/arep_2020_141541.pdf) did not yield a usable download during this review. No data from those sources entered the reported fits. A missing download does not establish that the data are unavailable elsewhere.

## What would improve the next dataset?

1. **Make the target the unit of collection.** Create exchangeable candidate sets before assignment. Balance colors, scenes, objects and digit lengths within sets. Sample one option uniformly. Store its allocation separately from text, filenames and prompt IDs. Keep a witnessed record of the complete set and the assignment.
2. **Preserve the chronology.** Collect transcription with permission. Mark who spoke, when a target was first displayed, and any earlier clue. Require a locked response before showing candidates. Separate response, monitor questions and feedback in storage. Never train on the reveal or a retrospective highlight reel.
3. **Keep every attempt.** Record silence, repeats, refusals, retries, partial answers and operational failures. Define scoring before the run. Retain all denominators and report delivery failure separately. A synthetic positive control should deliberately supply clues. A negative control should receive only identifiers or randomly reassigned answers.
4. **Train on distinctions that can be audited.** Have two independent annotators mark direct sensory descriptions, explicit negation, inference and contradictions before viewing the assignment. Store their disagreements and report agreement per label. Keep drawings and video temporal descriptions as separate modalities. Avoid guessing participant mental states.
5. **Protect the final comparison.** Group splits by target family, project, writer and recording batch. Hold out prompts and paraphrases together. Compare word matching, a frozen encoder and any learned judge on the same options. A separate blinded human ranking provides an independent check. Keep the test set sealed until preprocessing and all selection decisions are fixed. Run a second independent replication before making capability claims.

## Reporting and ethics

We used the [ACL ARR responsible research checklist](https://aclrollingreview.org/responsibleNLPresearch/) and [ICWSM submission guidance](https://www.icwsm.org/2026/submit.html) to organize documentation. This is an engineering study and secondary analysis. No venue endorsement or submission is implied.

| Area | Record or unresolved issue |
|---|---|
| Scope and selection | The [study report](README.md) discloses counts, exclusions, a partial window, repeated observations and negative findings. Projects with consistent formatting are overrepresented. |
| Provenance and consent | The Farsight source permits model training. Public sources have different reuse conditions. We cannot independently establish every speaker's consent history. We did not collect new participant data or contact anyone. |
| Privacy | The workbook was processed locally using only grouping links and typed caption fields. The released files omit source transcripts, captions, links to individual stimuli, raw drawings, dates and personal survey responses. Pseudonyms and row positions do not guarantee anonymity. Do not attempt to identify individuals. |
| Reproducibility | [Commands](reproduction.md), source digests, exact splits, training traces, shuffled baselines, candidate scores and adverse findings are included. One fixed training initialization per objective leaves seed sensitivity unresolved. We did not estimate energy use. |
| Interpretation | There is no independent assessment of original blindness or pretraining contamination. A shared subject can be enough to match reports. The confidence analysis concerns one historical series and offers no advice about financial decisions. |
| Automation | AI-assisted code and prose, deterministic processing and local model inference were used. No human panel reviewed these results. The four filter comparisons reused both evaluations and are exploratory. |
