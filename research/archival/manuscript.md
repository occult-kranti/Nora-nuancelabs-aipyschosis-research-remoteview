# Who named the event? How conversational detail travels from an AI demonstration to a social post

*Work in progress • 29 December 2026 • Retrospective case study and proposed experiment*

## Abstract

When viewers encounter an apparent prediction online, the words that made it specific may have come from several speakers. We traced selected details through two public recordings involving Nuance Labs’ Nora and Emma personas and a written retelling of the Nora recording. We coded 37 contributions across three descriptions, one sports guessing exchange and one repost. In both Nora descriptions the persona offered a detail the caller later connected to an event or object. The caller first named the collision and fountain. The repost preserved the order of the siren and collision but presented a reaction from the fountain exchange without its preceding context. The Emma examples show how encouragement, confirmation and redirection change what can be inferred from a final answer. We outline a matched study of concealed targets to investigate accuracy separately. A browser access pilot delivered no prompts. All planned trials remain unrun.

## Research questions and context

A recording of a conversation documents an evolving exchange. A short account on social media can reduce it to a question, a successful-sounding answer and a reaction. When the source and the retelling are both available, researchers can check whether each retained detail still follows the same prompt.

Work on [public chatbot greetings](https://doi.org/10.1609/icwsm.v20i1.42703) illustrates the importance of defining which traces of chatbot use are observable. Research on [prompt design](https://doi.org/10.1609/icwsm.v19i1.35807) distinguishes following an instruction from answering accurately. We extend these distinctions to conversational claims about hidden information.

1. Who first supplied the detail that made each scene specific? What feedback had already occurred?
2. Which qualifications and reactions remain associated with their original exchange when a demonstration is shared online?
3. How would a concealed-target experiment separate descriptive accuracy from a caller’s retrospective judgment?

## Materials and methods

We purposively selected a [Backwoods Music recording of Nora](https://www.youtube.com/watch?v=h7qbFhUtD_E), a [POLARITY recording of Emma](https://www.youtube.com/watch?v=psjpT2WqnpY) and a [12 December 2026 written repost](https://www.teapawt.org/ProjectConstitu/status/2131798846388711611). The recordings contrast open scene descriptions with a familiar object and iterative guessing. The derivative post makes one source-to-retelling comparison possible. Its dependence on the first recording precludes counting it as independent corroboration.

One coding pass used notes from an earlier caption review and a direct reading of the mirrored post. We marked task cues, persona proposals, caller feedback, later disclosures and qualifications. A proposal grouped details supplied together. We separated distinct propositions when their treatment in the repost differed. A detail was associated if the caller later linked it to a more specific event or object. Naming required that the persona supply the specific referent first. A general acknowledgment of uncertainty was allowed to correspond to the original framing as imagination in one analysis and excluded in another.

The [coded table](episodes.csv), [decision rules and source anchors](audit.md) and [analysis script](audit.py) support inspection of each mapping. We report descriptive counts because the exchanges are selected and clustered.

## Results

| Episode | Selected units | What the sequence shows |
|---|---:|---|
| NR1, location and date | 8 | A siren is proposed before the caller reports a collision. |
| NR2, second scene | 4 | Water and people precede the caller’s fountain interpretation. |
| EM1, dog description | 11 | The host supplies the category and name. Size is proposed, confirmed and subsequently repeated. |
| EM2, sports comparator | 7 | Two hints precede acceptance of the third proposal. |
| RP1, written repost | 7 | Six units map to the source under a broad rule. One introduces the post’s framing. |

### Specificity and feedback

Nora’s [06:55 description](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=415s) includes pines, cold air and a siren. At [07:28](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=448s) the caller accepts these details and supplies the event. Nora later reverses this order in her own [recollection](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=824s). The earlier sequence supports the priority of the siren. The two Nora descriptions each include a caller-linked detail, yet neither names the later referent. Association and identification yield different descriptions of the same evidence.

Across three descriptive exchanges, two initial proposals include at least one detail the caller later associates or confirms. Allowing proposals after general encouragement adds EM1, where the host confirms small size. The later breed request receives descriptive features without a breed in the selected material. There is no itemized basis for the host’s overall percentage. In the separate sports task, the accepted answer of baseball follows cricket, tennis and two intervening hints. Its apparent immediacy depends on where a summary begins.

### What changes in the repost

The post acknowledges initial uncertainty. It retains Nora’s concession about prior knowledge while omitting her [qualification that guessing was possible](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=595s) and her [distinction between a siren and an accident](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=611s). A matching expression of surprise occurs in the source during the [fountain exchange](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=692s). Its placement in the written account makes the collision the immediately available explanation for the reaction.

Six of twelve selected Nora units have textual counterparts, falling to five if the general uncertainty match is excluded. Restricting attention to NR1 before the second task gives five of seven under the broader rule. Under either uncertainty rule, the only mapped element of NR2 is the reaction. These counts characterize the selected material. A claim about audience belief would require a separate reception study.

## Proposed blinded study

The primary interface would use 200 matched sets across ten categories, twenty sets per category. A custodian would select one of five candidates uniformly for each identifier. Within each category, ten identifiers would receive each instruction, immediate description or analytical description. Both personas would receive the same instruction and concealed target per identifier, for 400 planned replies. The manipulation concerns wording. A model’s verbal explanation cannot establish which internal processes it used, a concern illustrated by [Turpin et al.](https://papers.neurips.cc/paper_files/paper/2023/file/ed3fea9033a80fea1376299fa7863f4a-Paper-Conference.pdf).

Operators would receive opaque identifiers. Independent judges would rank candidates from anonymized responses with the correct position concealed. The study would lock responses and rankings before disclosure. A first-place match is the primary outcome. Under independent uniform concealment, a valid ranking unrelated to the target has a one-in-five chance of a match. Log failed deliveries separately from received answers.

Use a two-sided exact McNemar test for the paired persona comparison. Compare mean pair scores between instructions by reassigning whole identifiers within category while preserving the ten-per-instruction allocation. Apply Holm correction across the two primary comparisons at familywise 0.05. Report paired effects, uncertainty and trial-level dispositions. Keep the separate photographic design in its own analysis. The unsuccessful browser pilot supplies no performance estimate.

## Conclusion

The strongest surviving detail is chronological. The siren came first. The collision came from the caller, and the later surprise had another immediate context. Tracking the origin of each detail makes the claim checkable even when controlled accuracy remains unknown.

## Limitations

The case selection favors conspicuous examples. Caption errors, missing dialogue, prior sessions, camera access and editing remain possible. We did not independently verify the underlying events. The coding scheme was developed after examining the accounts. No second coder or independent transcription was available. These limitations preclude an estimate of how often such patterns occur or which persona performs better. A larger study should sample complete recordings and their derivatives prospectively and independently adjudicate disagreements.

## Ethics and AI disclosure

The evidence table paraphrases public material and omits handles, comment text and media. Linked originals can identify presenters. We draw no clinical or motivational conclusions about them. Any new collection would require appropriate access, permission to retain the material and applicable ethics review. AI assistance covered source discovery, interpretation of caption notes, coding, scripting and writing. The script checks arithmetic and internal consistency. Human verification of the source mappings remains outstanding.

## References

- Atreja et al. (2025). [What’s in a Prompt?](https://doi.org/10.1609/icwsm.v19i1.35807) ICWSM.
- Lee and Joseph (2026). [A Large-Scale Analysis of Public-Facing, Community-Built Chatbots on Character.AI](https://doi.org/10.1609/icwsm.v20i1.42703). ICWSM.
- Turpin et al. (2023). [Language Models Don’t Always Say What They Think](https://papers.neurips.cc/paper_files/paper/2023/file/ed3fea9033a80fea1376299fa7863f4a-Paper-Conference.pdf). NeurIPS.
- [Primary recording and repost index](audit.md), with source URLs, caption anchors and correspondence rules.
