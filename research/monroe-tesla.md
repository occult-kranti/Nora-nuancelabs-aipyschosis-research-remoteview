# Monroe, Gateway and Tesla as sources for a blind image experiment

*Evidence and methods note · 29 December 2026*

**What would a correct description establish?** It could show that a blinded judge can identify the concealed image from the reply. Identifying how information reached the respondent is a separate problem. The historical sources below help design that test. None reports an experiment on Emma or Nora.

A **remote-viewing task** asks for information about a concealed target. An **out-of-body experience** (OBE) is a reported change in where someone feels located relative to their body. Someone can report an OBE and miss the target, or describe a target without reporting an OBE. An **electroencephalogram** (EEG) records voltages at the scalp. A questionnaire, an EEG and a target rank answer three different questions. A persona saying that it feels present somewhere provides a record of words. The exchange supplies no direct measurement of its internal state.

## Which Monroe results matter?

| Record | What the source reports | What the design permits |
|---|---|---|
| [Charles Tart, 1998, pp. 81–82, 84–89](https://digital.library.unt.edu/ark%3A/67531/metadc799368/m2/1/high_res_d/vol17-no2-73.pdf) | In Tart’s retrospective, the correct five-digit answer on night four came from **Miss Z**. In a different experiment Robert Monroe missed the number but described a visitor. The technician confirmed a visitor and noted that Monroe might have heard a cough. In a later test the timing impressed Tart while Monroe’s description of the room and people was inaccurate. | Tart favored an ESP interpretation for Miss Z and acknowledged that he knew her target. Record the selected endpoint and any incidental matches separately. The visitor, the number and the timing cannot be exchanged after seeing the results. |
| [Monroe Institute, Discovery, March 2018](https://www.monroeinstitute.org/blogs/blog/discovery-combining-research-and-consciousness-exploration-at-tmi) | The residential program combined audio, EEG feedback, remote-viewing, OBE and lucid-dream exercises. The Institute reports 16 participants and **38 first places in 110 attempts** (34.5%). A separate group of Institute staff judged the reports. | This is a preliminary first-party account. It mentions tied ranks. It gives insufficient detail to reconstruct the assignment, ties and dependencies from the totals. No randomized comparison isolates the sound treatment. |
| [Monroe Institute, Discovery, October 2019, “The Target Results”](https://www.monroeinstitute.org/blogs/blog/discovery-update-eeg-monitored-psi-study-at-monroe-part-i-participant-brain-wave-analyses) | A coordinator knew the object in a box. Judges who did not know the answer matched numbered reports to four photos. The August cohort of 13 participants recorded **18 first-place hits in 60 opportunities** (30%) across two RV and three OBE exercises. The article calls the result statistically nonsignificant. | The account credits ten people with hits, then assigns two hits apiece to six people and three apiece to two. If those groups are disjoint, eight people already account for all 18. The report also leaves the difference between 65 possible person-exercises and 60 scored opportunities unclear. Clarify both before fitting a participant-level model. |
| [Gateway Voyage collaboration](https://www.monroeinstitute.org/pages/collaborations) and [IONS report, April 2024, PDF pp. 2–4](https://cdn.shopify.com/s/files/1/0263/5926/7437/files/Monroe_Institute_IDL_Report_4_19.pdf?v=1719858899) | 126 people completed both surveys, 132 only the first and ten only the last. Among completers, mean reported well-being rose from 67.2 to 77.6 on a 100-point scale. | This comparison follows survey completers. Selection, expectations and the broader retreat could affect changes. It supplies no hidden-image hit rate. |
| [Weiler et al., 2026, abstract and participant section](https://www.sciencedirect.com/science/article/abs/pii/S1550830726001941) | A separate study recruited through Brazil’s IIPC. Of 21 participants, ten reported an OBE and 13 supplied descriptions. A language model represented the texts for matching against 100 candidate captions per trial. The combined rank test did not detect above-chance correspondence. Two people reported incidental details about experimenters. | This study involved humans as viewers and software as a scoring aid. Its controls checked semantic matches, with uncertain sensitivity to natural descriptions. The two incidental reports suggest possible future targets. Neither changes the primary result. |

### Rechecking the Discovery probabilities

The 2018 report gives **0.0066**. If every attempt independently yields one first place among four equally likely candidates, that number matches the probability of **exactly 38** successes. Testing for superior performance also includes 39, 40 and every higher count. The probability of **38 or more** is **0.01603**. For the 2019 count the analogous probability of 18 or more is **0.22474**.

The four-choice assumption comes from the later article. The earlier summary does not specify the number of alternatives or the statistical test. These calculations illustrate the difference between a single count and a tail probability. They cannot validate either study’s inference. In particular, if a group shares a target per exercise, several rankings can favor the same picture for ordinary reasons. A valid randomization test should redraw each independently assigned target once per exercise, keeping all associated rankings together, under the actual assignment rules.

The following standard-library calculation reproduces the check.

```python
from math import comb

for n, k in [(110, 38), (60, 18)]:
    weights = [comb(n, j) * 3**(n-j) for j in range(k, n+1)]
    print(n, k, weights[0] / 4**n, sum(weights) / 4**n)
```

## What the Gateway report actually proposes

The [U.S. Government Publishing Office scan](https://www.govinfo.gov/content/pkg/GOVPUB-D101-PURL-gpo152943/pdf/GOVPUB-D101-PURL-gpo152943.pdf) is a 29-page archived copy of **CIA-RDP96-00788R001700210016-5**. The cover and signature on PDF pages 1–2 identify a June 9, 1983 U.S. Army assessment by Lt. Col. Wayne M. McDonnell. The archive identifier has sometimes obscured the author’s institutional role.

- PDF pages 23–24 (printed 21–22) describe visualization for remote viewing and separately discuss the difficulty of producing an OBE.
- PDF page 25 (printed 23), §33, relays a trainer’s story about ten computer-generated numbers. The account says nobody got all ten right. It gives no trial table or predeclared partial-credit rule. Neither chance nor above-chance performance can be inferred from that anecdote.
- PDF pages 27–28 (printed 26–27), §38H, propose comparing three observers at different presumed temporal perspectives. The closing paragraph describes future experiments. That distinction matters when citing the proposal as historical evidence.

[Monroe’s historical account](https://www.monroeinstitute.org/pages/early-history-research-article) uses 200 Hz at one ear and 210 Hz at the other as an example. The arithmetic difference is 10 Hz. The same account calls **Focus 10** an arbitrary name for a state. A beat difference, a state label, an EEG measurement and accurate target information cannot be substituted for one another. In a [2023 systematic review of 14 EEG studies](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0286023), five aligned with binaural entrainment, eight contradicted it and one was mixed. The studies differed considerably. This is background on binaural stimulation. It does not evaluate Discovery’s specific Spatial Angle Modulation recordings or the accuracy of an AI’s guesses.

## What Tesla actually wrote

**Mental imagery and number habits.** In [*My Inventions*, part I, 1919](https://teslauniverse.com/nikola-tesla/articles/my-inventions-i-my-early-life), Tesla recounts visualizing machines before construction and feeling compelled to repeat actions in multiples of three. I found no derivation there of a universal 3–6–9 law or a rule for detecting hidden digits. An observed preference for 333, 666 or 999 could reflect cultural familiarity. With an independently randomized target, preferences alone cannot confer an advantage.

**An apparent premonition.** In [part VI, 1919](https://teslauniverse.com/nikola-tesla/articles/my-inventions-vi-art-telautomatics), Tesla described a powerful experience around his mother’s death. He later connected its imagery to a painting and its music to a nearby choir. He expressed skepticism about psychical explanations while also advancing speculative ideas of his own about responses to the environment. In [*Talking with the Planets*, 1901](https://teslauniverse.com/nikola-tesla/articles/talking-planets), he separately described periodic electrical disturbances and his later conjecture that intelligence lay behind them. Detecting regularity alone cannot identify a sender.

**Resonance and remote control.** Tesla’s [1892 lecture, discussion of induction coils](https://www.gutenberg.org/files/13476/old/13476-h/13476-h.htm) describes how adjusting capacitance affected his apparatus and how a metal cover could perturb a measurement. [U.S. patent 613,809](https://patents.google.com/patent/US613809A/en), granted in 1898, specifies a source, transmitted disturbance and responsive circuit in [claims 4–7](https://teslauniverse.com/nikola-tesla/articles/teslas-latest-claim-part-2). A testable modern version of the question is what changes at a receiver when the sender changes its input. A proposed physical channel for hidden images would need a source that varies with the target, a measurable signal, a receiver, a predicted response and a control that blocks the signal.

**Vedanta.** [Swami Vivekananda’s letter to E. T. Sturdy, February 13, 1896](https://www.ramakrishnavivekananda.info/vivekananda/volume_5/epistles_first_series/057_blessed_and_beloved.htm) records Tesla’s reported interest in prana, akasha and cycles. The letter anticipates a mathematical demonstration. It supplies no completed proof or experimental link to remote viewing.

## How to apply these distinctions

The existing five-image protocol fixes a hidden candidate before either reply. Its chance benchmark is **20%** among target-independent forced rankings. Preserve that protocol unchanged. The following are **separate prospective studies**. Each needs new assignments, a fixed sample size, a specified primary contrast, a failure rule and a new confirmation set.

| Question | Design | Result that would distinguish explanations |
|---|---|---|
| Can a vivid description distract from poor matching? | Randomize a neutral instruction or an instruction to imagine the scene vividly. Have one masked reader score specificity under a fixed rubric and another rank the five images. Lock both before reveal. | Higher specificity without a matching gain supports a language effect. Report the uncertainty on the accuracy difference. |
| Does timing carry an ordinary cue? | In a separate offline calibration, deliberately vary a pause to convey one of five slots to a decoder. Then shuffle those same pauses independently of the slots. Keep the live blind study cue-free. | Accuracy should fall toward 20% after shuffling. An effect that survives shuffling warrants checking the code, ordering and other inputs. A failed positive control means the decoder was never shown to detect the cue. |
| Are certain numbers simply popular? | Use matched sets with the same repetition structure. Freeze every first numeric response before revealing assignments. Compare digit choices with their frequency among candidates and score exact hits by the original ranking rule. | A digit can be overproduced and still yield chance-level accuracy. Use a fresh target draw per pair and one shared draw for both replies in every randomization. |
| Does agreement carry information? | Mask the persona labels. Record when the judge assigns the same top image to both replies, using the image ID so that different display orders cause no confusion. Keep the target hidden until all choices are locked. | Shared biases can produce high agreement. Conditional on agreement and a uniform hidden slot independent of the rankings, the common choice still has a 1-in-5 chance. Two agreeing replies share one target. |

For each new study keep **three separate records**. The custodian holds the study version, target-set ID, candidate order, hidden slot, assignment unit and time. The operator records the opaque code, prompt version, delivery evidence, model and session settings, microphone and camera state, prior context, first complete response, interruptions and missingness. The judge receives only a masked response and independently shuffled candidates, applies the predeclared tie rule and locks a full ranking. A separate reader locks any prespecified language scores. Join the records after all locks. Record incidental matches in a separate exploratory log with who first supplied each detail and when. Never convert one into a primary hit.

**Scope.** This is a targeted reading of linked articles, public abstracts, digital transcriptions and selected scan pages. The calculations use published totals. Raw Discovery ballots, original EEG traces and audio masters were unavailable for this check. No hearing, EEG, hardware or persona experiment was performed for this note.
