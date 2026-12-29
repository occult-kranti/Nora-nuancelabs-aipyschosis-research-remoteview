# Who supplied the detail? Coding and replication notes

A siren precedes the caller’s collision report in the longer Nora recording. The caller supplies the collision. Later in the same recording, a different exchange about water precedes the reaction that closes the viral written account. The Emma recording offers a separate example of how an answer develops across rounds of feedback.

## Material and scope

We selected two public recordings already identified in the exploratory review for their contrasting question formats, plus one written retelling of the first. The three descriptions, one sports comparator and one derivative post contribute **no observations to the blinded experiment**. They document what speakers said and what the post retained. They cannot establish whether a reported event occurred.

| Source | Access and anchors | Units |
|---|---|---:|
| [Backwoods Music, Nora](https://www.youtube.com/watch?v=h7qbFhUtD_E) | Earlier review of full captions. NR1 covers the location prompt and later recollection. NR2 covers the second scene. | 8 + 4 |
| [POLARITY, Emma](https://www.youtube.com/watch?v=psjpT2WqnpY) | Earlier caption review. Search for *Suki* and *breed* for EM1, then *cricket*, *tennis* and *baseball* for EM2. Exact times unavailable in the notes. | 11 + 7 |
| [Project Constitution, 12 December 2026](https://www.teapawt.org/ProjectConstitu/status/2131798846388711611) | RP1, mirrored text of the original post. Replies and engagement counts excluded. | 7 |

The [37 coded units](episodes.csv) are paraphrases of selected evidence. The recording rows derive from notes taken during the earlier caption checks. The archival pass checked the post text directly. It did not independently retranscribe either recording or inspect the underlying video edits. Nora times locate passages, sometimes with multiple propositions at a single anchor. Emma anchors locate sections by search term. Within-section order follows the available notes and should be rechecked before a turn-by-turn analysis.

## Chronology and attribution

**NR1.** The caller gives a location and date at [02:13](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=133s). Nora frames the task as imagination at [06:38](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=398s). At [06:55](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=415s), she proposes pines, cold air and a siren. At [07:28](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=448s), the caller accepts the details and describes being struck by a vehicle. Two elements of Nora’s [09:55](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=595s) response matter together. She accepts she lacked prior knowledge and allows that the impressions could be guessed. At [10:11](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=611s), she distinguishes her answer from identifying an accident. Her [13:44](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=824s) recollection reverses the observable sequence. We retain that contradiction and use the contemporaneous ordering.

**NR2 and RP1.** A second request at [11:17](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=677s) elicits water and people. At [11:32](https://www.youtube.com/watch?v=h7qbFhUtD_E&t=692s), the caller supplies a fountain and Nora reacts with surprise. RP1 acknowledges uncertainty early on and preserves the siren’s priority. It places a corresponding expression of surprise after the crash account without the intervening fountain exchange. It omits the later guessability qualification and specificity objection. This mapping describes textual context. Editorial intent and readers’ interpretations remain unknown.

**EM1 and EM2.** The host supplies the dog category and name. Small size appears after encouragement and before explicit confirmation, then reappears after confirmation. Emma offers coat and ear details but no breed in the selected exchange. The host’s 60–70% estimate has no visible itemized denominator. In the sports follow-up the host distinguishes the task from remote viewing. The first two suggestions, cricket and tennis, receive directional feedback. Baseball is accepted third.

## Coding and sensitivity

One AI-assisted coding pass identified task setup, proposals, intervening feedback, disclosures, qualifications, reactions and later recollections. A unit is one relevant conversational contribution. Details in one proposal stay together. Distinct propositions with different implications for the repost are separated. N12 returns to NR1 after NR2. There was no independent second coder. Categories were developed with knowledge of the outcomes.

The six descriptive answer groups comprise one per Nora exchange and four in EM1. EM2 has three more. Feedback resets at each new task. An *initial* group precedes within-task feedback, an *encouraged* group follows generic encouragement, and an *informed* group follows specific confirmation or a directional hint. Initial groups can contain information from the setup and prior conversation.

The link field records the relation to the caller’s account. *Associated* connects a broad detail to a later referent, *affirmed* records confirmation of a newly offered attribute, and *named* requires the specific referent. *Reused* marks a previously confirmed attribute amid further suggestions. *Redirected* indicates a new hint. *Unresolved* means the notes lack itemized confirmation. Only answer groups receive these codes.

| Reanalysis | Count | Interpretation |
|---|---:|---|
| Initial group contains a new detail the caller later associates or affirms | 2 of 3 descriptive exchanges | NR1 and NR2 |
| Include generic encouragement | 3 of 3 | Adds EM1 when small size first appears. Including informed groups adds no exchange. |
| Require Nora to name the later referent | 0 of 2 descriptions | Both contain associated details. Neither specifies a collision or fountain. |
| Compare first and final sports proposals | 1st redirected, 3rd accepted | Two caller interventions separate them. |
| Map RP1 to selected source propositions | 6 of 12 | Five from NR1, only the reaction from NR2. |
| Remove the loose match between imagining and uncertainty | 5 of 12 | The reaction remains the only NR2 link. |
| Restrict the source to NR1 before the second task | 5 of 7 | Excludes the late recollection and NR2. The two qualification omissions remain. |

The association criterion is retrospective. Nothing fixes the number of plausible alternative scenes, independent targets or possible guesses. The repost shares a source with NR1 and NR2. Pooling it as independent evidence would count the same exchange twice.

Run `python3 audit.py` in this directory. The [standard-library script](audit.py) checks identifiers, sequence, feedback and cross-references, then prints the counts and mappings as JSON. It reproduces the arithmetic, leaving the judgments open to inspection. Reviewers can change individual codes in a copy and compare the output.

**Research ethics.** Source links allow verification and can identify the presenters. The dataset omits usernames, media, comment text and verbatim transcripts. Episode labels describe exchanges. They imply no personal attributes or clinical conclusions. No private records were sought.
