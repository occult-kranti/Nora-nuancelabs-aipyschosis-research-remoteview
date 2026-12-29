# Two evidence reviews for the Emma and Nora study

**Assessment date — 29 December 2026.** This is a prospective protocol review. It records methodological changes and outstanding evidence. No live responses or adjudicated matches were supplied for this review. An unrun arm has an unknown hit rate. An inability to reach the platform is an access finding, separate from performance.

**Recommendation.** The most defensible research question concerns how prompt wording and selective retelling can create impressions of extraordinary AI ability. The project can already distinguish an impression from a specific prediction and a response from a subsequent disclosure. It needs an auditable sample to estimate how often those distinctions are lost. The two venues emphasize different parts of that question. Choose one review route for any substantially overlapping paper.

## Round 1 — ICWSM 2027

### Make the online phenomenon observable

The [ICWSM scope](https://icwsm.org/2027/) includes credibility, information diffusion and social behavior. It explicitly excludes work that uses online material solely as a convenient test set. A comparison of two proprietary avatars warrants a social-media paper if it illuminates the relationship between what happened in a conversation and what others saw when a clip circulated.

**Proposed social question.** In matched original conversations and public retellings, which cues, qualifications and corrections survive? How often does the retelling attribute a detail to an avatar when the caller first supplied it? The answer requires comparison of the sources themselves. Engagement counts cannot establish changes in belief.

| Empirical precedent | What the authors measured | Design change for this project |
|---|---|---|
| [Atreja et al., ICWSM 2025, *What’s in a Prompt?*](https://ojs.aaai.org/index.php/ICWSM/article/download/35807/37961/39875) | Their factorial experiment varied prompt features and measured instruction compliance separately from accuracy. | Report prompt delivery, refusal, scorable descriptions and blind matches as separate counts. A smooth response does not establish a successful match. |
| [Lee and Joseph, ICWSM 2026, *A Large-Scale Analysis of Public-Facing, Community-Built Chatbots on Character.AI*](https://ojs.aaai.org/index.php/ICWSM/article/download/42703/50263/46804) | They defined the observable material as public chatbot greetings, with an explicit language boundary. | Keep source conversations, reposts, comments and new experimental sessions in separate tables. A public clip supports claims about that clip. Private interactions and the wider user population remain outside the sampling frame. |
| [Greenfield et al., ICWSM 2026, *What’s Political on TikTok?*](https://ojs.aaai.org/index.php/ICWSM/article/download/42675/50235) | They coupled qualitative coding of participants’ explanations with quantitative exposure measures. | Connect codes to traceable units and denominators. Report counts of retained clues per matched claim, separately from the number of original conversations and reposts. |

### Specify how the qualitative and quantitative evidence meet

1. **Freeze the sampling frame.** Set platforms, query strings, time window, languages, retrieval date, duplicate rules and source availability criteria before extending the sample. Assign each source conversation a family ID. Keep every retelling linked to that ID. Log missing, edited, deleted and inaccessible sources. Treat hand-picked examples as case studies.
2. **Code without seeing the outcome.** Segment the original by speaker and time. For each distinct candidate detail, mark first supplier, whether it precedes target disclosure, specificity, uncertainty, feedback, corrections and later additions. Separately code the retelling for omitted setup, displacement in time, stronger certainty and source attribution. Permit an unresolved code where speaker identity or chronology is uncertain.
3. **Validate the coding.** Have independent coders pilot on material excluded from the principal sample. Freeze a codebook with inclusion and exclusion examples. Preserve their separate labels before adjudication. Report the overlap sample, per-code prevalence, raw agreement and a suitable reliability statistic such as nominal Krippendorff’s alpha with uncertainty. Explain undefined estimates for constant codes. Include contradictory cases in the interpretation.
4. **Join the evidence.** For each matched pair show what was known before the response, what the avatar supplied, how the retelling represented it and which coding decision followed. Estimate changes with uncertainty at the original-conversation level. Recompute giving each family equal weight. Report counts alone when there are too few independent families for credible inference. The experimental match rate answers a different question and has its own denominator.

### Conditions for an ICWSM submission

The [official submission page](https://icwsm.org/2027/submit/) governs. Its January round closes **15 January 2027 at 23:59 Anywhere on Earth**. A January revise-and-resubmit decision moves the earliest possible presentation to the following conference year.

| Requirement | Evidence still needed |
|---|---|
| Initial full paper in English, high-resolution US Letter PDF, [AAAI two-column template](https://www.overleaf.com/latex/templates/aaai-2026-press-formatting-instructions-for-authors-using-latex/qnpmwrzmddjj). Up to 11 pages including references, with eight recommended. | A complete original contribution and a compiled manuscript that supports every main claim in the paper itself. Reviewers need not read appendices. A work-in-progress poster is a closer fit for an unfinished study. Its five-page maximum reserves page five for references. |
| Complete the [official checklist linked from the call](https://www.overleaf.com/read/bnhrsysknzdc) without removing questions. Put it immediately after references and before any appendices. Checklist and appendices are excluded from the full-paper limit. | Verify the exact live template at submission, complete every answer honestly and point to the evidence. This review cannot substitute for that form. The call’s linked templates were identified, but the checklist body was unavailable in the accessible preview. |
| Double-blind full-paper review and generative-AI disclosure. | Remove author and affiliation fields, funding acknowledgments and identifying links. Explain substantive AI assistance without identifying people. The call directs AI disclosures to acknowledgments while also excluding acknowledgments during review. Confirm the placement for the anonymous version with the chairs and retain the full disclosure for the final version. |
| Social relevance, risk, reproducibility and originality. | Document sample coverage, coding reliability, platform permissions, recording and retention practices, licensed image provenance, analysis versions and unresolved harms. Do not submit the same full paper simultaneously to ARR. |

## Round 2 — ACL Rolling Review

### Identify the contribution to language evaluation

The [ARR call](https://aclrollingreview.org/cfp) expects completed research with a substantive contribution to computational language processing. A useful language question is whether an instruction to analyze or to give a first impression alters the **specificity, uncertainty and discriminative value** of a spoken description under identical information constraints.

The intervention is the wording of the instruction. Internal inference settings are unobserved. [Chatterjee et al. (Findings of EMNLP 2024)](https://aclanthology.org/2024.findings-emnlp.852/) demonstrate sensitivity to prompt variation. [Jin et al. (EMNLP 2026)](https://aclanthology.org/2026.emnlp-main.614/) review why verbalized explanations can diverge from underlying computation. One script per arm supports claims about those scripts. Generalization to an instruction style would require balanced, meaning-preserving variants in a separately specified study.

| [ARR review dimension](https://aclrollingreview.org/reviewform) | Concrete check before reporting results |
|---|---|
| Soundness | Define a hit as the true photograph ranked first out of five by a blinded judge. Freeze the response before any feedback. Mask the persona, instruction, trial ID and answer from judges. Keep transport failures distinct from delivered prompts yielding no answer. Preserve the assigned primary rule for refusals and empty responses. Report all denominators. |
| Contribution | Test whether apparent differences in specificity, hedging and verbosity predict correct discrimination. Include a shuffled-target comparison and a generic-description baseline. Compare with a length-matched analysis as a sensitivity check. Label exploratory findings and avoid inferring a mental mechanism from fluent language. |
| Reproducibility | Log the dates, known model labels, app version if exposed, memory and camera state, prompt variants, speaking procedure, answer cutoffs, transcript errors and adjudication. Archive the randomization and analysis code. A reanalysis of frozen data can be reproducible even if a future hosted model changes. |
| Statistical support | In the proposed matched design, two replies share a target set. Count each set once for independent resampling. Preserve prompt assignments and their randomization blocks. Report the prespecified contrast, confidence interval and multiplicity plan. A single-arm comparison with 20% chance does not test the difference between arms. |
| Limitations and impact | Bound findings to the sampled products, period, language, elicitation scripts, image distribution and judges. Explain that even a replicated matching advantage would require investigation of conventional information channels. Discuss how edited clips, traceable quotations and exaggerated claims could harm users and performers. |

### Responsible NLP documentation

Follow the current [Responsible NLP Research checklist](https://aclrollingreview.org/responsibleNLPresearch/) and [ACL Code of Ethics](https://www.aclweb.org/portal/content/acl-code-ethics). Give manuscript section references for affirmative answers. Explain unavailable evidence and genuinely inapplicable items. Human authors should verify these declarations before submission.

| Area | Honest reporting boundary |
|---|---|
| A. Claims and risks | Separate archival observations, planned comparisons, software validation and live results. Include risks from false scientific claims, selection of unusually striking answers, and unwanted identification of contributors. |
| B. Artifacts | Cite original sources and report license, intended use, access restrictions, language, coverage, exclusions and file counts. Review metadata for names, identifiers, locations and offensive content. Preserve provenance under restricted access if public release would reidentify people. |
| C. Computation | Record software versions, settings, elapsed time, observed service usage and any costs. Mark inaccessible backend parameters and compute as unknown. Report uncertainty, failures and deviations. Tests run on artificial fixtures must be separated from live evidence. |
| D. People | Separate the callers in public examples from newly recruited judges and coders. Document applicable ethics review or a formal determination, instructions, consent, recruitment, payment, demographics where appropriate and data retention. Public accessibility alone does not settle whether redistributing a transcript is appropriate. No approval or exemption is asserted here. |
| E. AI assistance | Identify AI help with literature search, writing, study design, code and evaluation wherever used. Distinguish the systems being evaluated from assistants used to prepare the manuscript. Human authors remain responsible for verifying sources, methods and results. |

**Data release.** The [Nuance terms](https://app.nuancelabs.ai/terms) and [acceptable-use policy](https://app.nuancelabs.ai/acceptable-use) set conditions for collecting content and sharing it fairly. Publish only material cleared for the proposed use. Remove bystander information and private identifiers. Keep original recordings, sensitive transcripts and the live answer key outside the repository. Before collection, archive a dated protocol and a commitment to the key. After scoring is locked, release a de-identified row-level audit trail where permitted, with instructions for any restricted verification. A public development repository may identify the authors. Build a separate anonymous snapshot for review, including clean metadata and neutral paths.

### Submission checks

- Use the [official ACL style](https://acl-org.github.io/ACLPUB/formatting.html) in review mode. The [ARR submission checklist](https://aclrollingreview.org/authorchecklist) permits eight content pages for a long paper and four for a short paper. Include a dedicated **Limitations** section after the conclusion and before references, with no new experiments or results. Optional ethical considerations, references and appendices are outside the content limit and remain in the same PDF.
- Anonymize the paper and supplements. Exclude named repository links, tracking services and ordinary personal acknowledgments. Include the AI-use disclosure in the checklist and preserve an anonymous disclosure in the manuscript. The [preprint policy](https://aclrollingreview.org/anonymity/) is separate from anonymization of the submission. Honor any binding preprint choice.
- The [official ARR calendar](https://aclrollingreview.org/dates) lists 4 January 2027 for the January cycle and 6 January for contributor registration. The separate checklist is due within 48 hours of the paper deadline. All authors need accurate OpenReview profiles and ORCIDs. A qualified service contributor within the capacity rules secures review subject to the other requirements. Uncovered papers face a lottery. ACL 2027 commitment is a separate decision with a 15 March deadline.
- The [multiple-submission policy](https://aclrollingreview.org/cfp) precludes simultaneous full-paper review at ICWSM and ARR. A protocol, software demonstration or simulation alone cannot support an empirical comparison of Emma and Nora. An access failure is not a null result. A complete, well-supported negative finding can itself be a contribution.
