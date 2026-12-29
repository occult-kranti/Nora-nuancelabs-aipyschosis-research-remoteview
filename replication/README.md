# Five scenes, two tests

**A local replication and training-data audit · 29 December 2026**

**Qwen3.5-2B chose the hidden scene 50 times out of 200. Always picking the first option would have scored 49.** The planned analysis did not establish performance above chance. A separate training experiment found that richer examples helped some classifiers interpret new descriptions. The main comparison improved by just one answer, and several apparent improvements came with costs.

[Offline results explorer](Scene-Replication.html) · [Every blind hit and miss](run/blind-results.csv) · [Training comparisons](run/transfer-results.csv) · [How to reproduce](reproduction.md) · [Research and standards review](literature.md)

The blind experiment concerns five text labels assigned at random. The language experiment concerns five scene descriptions with information in the text. All texts are synthetic. No images, sound, Nuance products, human viewers or altered states were measured. This experiment cannot determine how Emma or Nora were trained or whether they can obtain hidden information. See the separate [company evidence review](../research/nuance-code.md).

## 1. What the earlier experiment got right and missed

The [V1 audit](v1-audit.md) reconciled all 2,400 decision flags. The blind outcomes stand. The main weakness was the ease of the language control. **All 65 descriptive words used for training were class-specific.** Of 25 distinct held-out phrases, 19 shared a training word and 21 shared a training or menu word. Simply looking up words and splitting ties uniformly gives 85.6% expected accuracy on V1 truthful cues. Adding a four-character fallback gives 96%. Those are retrospective expectations, not measured classifier scores. They show why a high score alone cannot distinguish word matching from understanding.

The [new corpus](clues.json) contains 100 training sentences, 20 development sentences, 40 held-out descriptions and eight neutral prompts. Each training class contributes 20 sentences and each test class contributes eight. Each test class has exactly two six-word, four seven-word and two eight-word items. No content word or prefix of up to four letters overlaps any training clue from either version or a scene name, after the fixed [function-word filter](stopwords.txt). One prefix, *cont*, coincides with auxiliary material outside the training set. This is a lexical screen. It cannot exclude common pretraining information, associations, short character fragments, ambiguity or author style.

## 2. Can an instruction model recover a hidden label from a code?

We ran [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B), a larger open model than either V1 backbone, through [Unsloth’s Q4_K_M conversion](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF) locally on CPU. We did not benchmark a leaderboard claim. The model received a fresh code, one wording and five scene names. It received no target or clue. Each scene occupied each position exactly 20 times per wording. The correct label was independently drawn with replacement. Consequently the realized correct letters could be uneven.

| Instruction | Hits | Misses | Picked A | Always A would hit |
|---|---:|---:|---:|---:|
| Compare alternatives analytically | 28 | 72 | 88 | 26 |
| Use first impressions without analysis | 22 | 78 | 55 | 23 |
| Combined | **50** | **150** | **143** | **49** |

We varied the wording, used different randomized codes in each group and disabled generated thinking for both. The six-point gap is descriptive. It does not establish that reasoning was turned on or off. Each question began in a cleared context. The highest next-token score among A–E determined the choice. The unrestricted first token was a letter and agreed in all 200 cases.

**Inference.** The [locked primary endpoint](protocol.md) had 25.0% accuracy against a 20% reference. The two-sided exact 95% interval was 19.16–31.60%. The one-sided exact binomial p was 0.04935. After the planned Holm correction for two primary tests, p was **0.09871**. The unadjusted result alone would give a different impression. The interval includes 20%. These results do not establish above-chance accuracy, and the sample has limited power for small effects.

**Probability quality.** Qwen selected A/B/C/D/E 143/24/33/0/0 times. The [average top probability](run/blind-summary.json) was 33.58%, conditional on those five logits. The summed multiclass Brier score of 0.831 and log loss of 1.716 were both worse than uniform predictions at 0.800 and 1.609. These scores penalize undue confidence even when hard accuracy is higher.

**Exploratory sensitivity.** The correct letter was A on 49 draws. Qwen and always-A shared 33 hits. Qwen gained 17 and lost 16 relative to the constant rule. Under a separate [random matching calculation](run/sensitivity.json) that holds both letter histograms fixed, expected overlap is 45.37 and the exact upper tail is 0.170. This conditioning asks a different question from the planned test. A is an obvious comparator after inspecting the outputs. Neither sensitivity check replaces that test.

### Does the model follow a scene, a letter or a line?

- In the [paired clue control](run/challenge-results.csv), changing only the menu moved forced accuracy from 13/40 to 9/40. Qwen kept the same letter on 27 pairs and the same scene on only five. All five stable scenes were correct. The 40 descriptions appear twice. Counting 80 independent cases would exaggerate the sample.
- For case **788590**, a turquoise meander across an ivory basin originally placed the intended glacier valley at A. Moving the same scene to C made the forced decision an erupting volcano at A. Both unrestricted first tokens were *Based*. The model had not yet produced an answer.
- All 120 unrestricted starts on cued and neutral prompts fell outside A–E. The starts were *The* 70 times, *Based* 27, *To* 15 and a double asterisk eight times. The forced scores measure preferences among letters at that position. They cannot establish the accuracy of completed responses. The eight neutral prompts had no ground truth. Under five rotations each, seven kept a constant letter and none kept a constant scene. Mean top probability was 54.0%.
- The separate [crossed layout diagnostic](run/layout-results.csv) moved letters independently of lines. Across 25 presentations per wording on **one unscored code**, Qwen selected A 23/50 times and line one 24/50 times. It never picked line five. Nonalphabetic letter order could itself affect interpretation. This is a probe of one code and menu family.

**A formatting repair.** After seeing the invalid starts, we [fixed one continuation](format.md) and [recorded 80 new first tokens](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/9aa899d905402b2c48f29f8cbf1cc13b5f3cb389) on the same 40 meaningful descriptions in both orders. Starting each answer with `The answer is **` raised valid-letter coverage from 0/80 to 80/80. The unrestricted first letter agreed with the constrained choice throughout. Hits were 14/40 in the original order and 13/40 in the shifted order. The chosen scene stayed fixed on nine pairs, the letter on 26. A well-formatted answer can still follow the menu. This follow-up does not replace any score. [All paired responses](run/format-results.csv)

## 3. Which training data helped on unseen language?

We trained class centroids using frozen text representations. No hidden codes, blank pairs or menu labels entered the trained representation inputs. We held the rule fixed across the four training sets. Each number below counts correct decisions on the **same 40 held-out descriptions**.

| Representation | Original 100 | New 100 | Original 200 | 100 original + 100 new |
|---|---:|---:|---:|---:|
| BGE-base-en-v1.5 | 28 | **29** | 29 | 33 |
| FLAN-T5-small | 12 | 21 | 12 | 14 |
| SmolLM2-135M-Instruct | 15 | 22 | 13 | 19 |
| Word and character TF-IDF | 8 | 14 | 10 | 13 |

**Primary comparison.** BGE gained six and lost five correct decisions at equal training size. Both classifiers were right on 23 and wrong on six. Exact two-sided McNemar p = 1.0, unchanged after Holm. BGE varied from 24 to 31 across 32 alternative stratified 100-phrase draws. One hit is small relative to that variation. The mixed model’s 33/40 is a promising exploratory result with double the records. It did not win for the other two neural encoders. A single universal training recipe is unsupported.

**Where scores moved.** BGE’s new 100 increased desert performance from four to seven out of eight. Volcano and waterfall each lost one. City remained eight and glacier remained four. For a description of a magenta bloom on a spiny pad, even the mixed classifier chose a waterfall. A cactus can suggest a desert without specifying dunes. The author’s label need not be uniquely recoverable from the words.

**Baselines.** Exact-word and four-letter lookup have no eligible match by construction. Uniform tie sharing yields eight expected hits. The implementation uses one combined prefix check, which also rules out exact matches. TF-IDF still picked up partial patterns. In 999 BGE shuffles retaining the same training examples and class counts but permuting their pairing, mean accuracy was 8.17 hits and the maximum was 21. This diagnostic supports learning associations from labeled clues. It says nothing about information absent from a prompt. See [scores and all resamples](run/language.json).

## 4. Can an explicit exclusion make an answer worse?

**Stress test.** Appending a true statement excluding one wrong scene reduced BGE accuracy from 29/40 to 16/40. It chose that excluded scene on 20 occasions. Inserting *not* into the opposite, contradictory statement changed only eight choices. Item 321 initially matched desert dunes. Both “does show” and “does not show” an erupting volcano then selected the volcano. The affirmative version has competing clues, so there is no clean accuracy endpoint for it. [All 40 comparisons](run/stress.csv)

**First repair.** We added 100 training variants pairing each original observation with one accurate exclusion. On 40 [new visitor descriptions](independent.json), both versions got 32/40 with a differently phrased exclusion. The augmented head selected the excluded scene six times instead of eight, replacing two errors with other errors. Clean scores fell from 38 to 36. A separate rule using only the clean text and a trusted exclusion field achieved 39/40. It changes both the input and option set. Random selection among the remaining four has a 25% reference. Forbidding the truth guarantees zero by construction. [All six decisions per item](run/repair.csv)

**Second repair.** We learned the five largest directions of change between the original and augmented training vectors. They explained 84.1% of the sum of squared changes. Removing them made choices more consistent at a cost to clean accuracy. On 50 [new photographic observations](gallery.json) we tested the clean text and every valid excluded class. The four extensions of each description form one group.

| BGE training method | Clean hits / 50 | Hits with exclusions / 200 | Chose excluded scene / 200 | Correct under all four exclusions / 50 |
|---|---:|---:|---:|---:|
| Original | 49 | 133 | 62 | 19 |
| Added exclusions | 48 | **145** | 41 | 26 |
| Removed five directions | 39 | 142 | **12** | **33** |

On extended prompts, augmentation gained 19 and lost seven against the original (+6 points, grouped bootstrap 95% interval +1 to +11). Projection gained 29 and lost 20 (+4.5 points, −4.5 to +13.5). It lost ten net clean matches, and 40 stable groups included seven consistently wrong ones. The intervals resample whole descriptions within each scene. They are exploratory, conditional on the author and templates, with no multiple-comparison adjustment. Every example in both later sets shared a content word with the training material. The harder vocabulary split remains a separate question.

**Recommendation.** Keep the clean examples and their paired exclusions as separate records with a shared group ID. Evaluate clean accuracy, excluded-choice rate and all-variant correctness jointly. Retain plain and augmented heads for further testing. The projection is useful as a diagnostic. Its clean losses are too large to justify default use. When reliable structured information is genuinely available, keep its performance separate and test failures of that information channel. [Inspect all 250 prompts](run/projection-results.csv) or [try your own clue](reproduction.md#try-a-new-description).

## 5. Limitations and the next experiment

- The [research review](literature.md) connects synthetic-data fidelity, option order, output scoring, calibration and publication standards to concrete decisions. The [projection plan](projection.md) describes related work and the narrower claim here. This is an AI-assisted, non-peer-reviewed methods pilot. It is not ready for an anonymous submission. ICWSM requires a genuine Web or social-media contribution. A separate public-discourse study could compare edited clips with earlier hints in full conversations.
- The semantic labels are authored intentions. Future data should include independently written captions from multiple sources, paired paraphrases, held-out scene families, ambiguous and answerable cases, and blinded human agreement before fitting. Split by author and original scene before any augmentation. Require an abstention option and evaluate coverage separately from accuracy. Hold out the reference vocabulary, templates and raters used in development. Prespecify an exclusion error budget and a minimum acceptable clean accuracy.
- For another hidden-label study, use independent custody, a single public analysis plan and one locked decision per new code. Cross letter and position assignments, keep the code unchanged across a matched instruction pair, and test their difference by code. Validate the response parser on separate material. A prospective test at one-sided 0.025 needs at least 52/200 hits. Its probability of clearing that cutoff at a true 25% rate is about 40%. A fixed sample of **800 independent codes** with a threshold of 183 would give about 92% under the same binomial assumptions. This is planning for a new sample, never a reason to extend this one after looking.
- An improvement on given language can reflect familiarity, cue length, style, model pretraining or output preferences. The second study changed multiple features relative to V1, so it cannot isolate scale. This test used one quantized checkpoint, a restricted next-token rule and one operator. Labels and code were separate files on the same machine. Git receipts document versions and sequence without establishing independent blinding or excluding unrecorded attempts.

## Public audit trail

The [protocol and commitment](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/820457a2cde514eef0051cfaa29430937695c204) preceded inference. The [training analysis](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/55d4f4e17efdd163d3d25f1c5a1ae3915508b67b) preceded its scoring. The [blind prediction lock](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/d34839dc35fa7e0f02f2cc59d1c81b8655314da8) preceded the [blind reveal](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/a28a52bd45d8656feb44d760ff2fdfd8c76b41d4). The [cue lock](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/dfe0c102f0a92603a23ebd719464af40906d3941) preceded the [cue reveal and prefix plan](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/f54e00bb7f9b0b6578f97a4861bb54c69dd3f66b). The [first repair](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/61bd980de068764b7312a3d30ea9be480313e0fd), [layout](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/4c1e3f8be356184d2a8fdd84d40082ea49eb7941) and [second repair](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/ec67c2ca05b1223a2e9a5efe86a917166b6b4a61) were separately specified before their own runs. All follow-ups remain exploratory.

### Reproduction checks

We rebuilt all 450 Qwen decisions from the recorded model outputs, including the unscored controls and sensitivity runs. That count includes repeated questions. Only 200 have independent hidden targets. The offline audit checked the original Git receipts against the retained files and rejected modified copies of a label file and a prediction log. A separate SciPy calculation confirmed the exact primary tests and interval. Restoring the frozen representations reproduced all 960 rows of the transfer comparison, including the 20 development examples and 40 test examples for each of 16 fitted combinations. The HTML explorer was tested in offline Chromium at widths of 320, 375, 768 and 1260 pixels.
