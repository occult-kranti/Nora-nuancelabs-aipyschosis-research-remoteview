# Running the two-family experiment

The [design](protocol.md) was recorded with a [target commitment](commitment.json) in [6e19cfa](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/commit/6e19cfa66cd7f8ed2e7a75b226cdd837a3540f7c). We used 200 independent target draws with replacement. The same draw is reused across conditions and models. The paired design makes it possible to trace a single code across six decisions for each method. Do not count these as 1,200 independent draws.

## Inspect the completed run without downloading model weights

Open the [offline viewer](Five-Hidden-Scenes.html) after downloading it, or read [outcomes.csv](run/outcomes.csv). Each row contains both the native letter decision and the fitted readout. The labels are scene classes. Model inputs contain text only. A scene picture serves as an illustration of a label. Model perception of image pixels was never tested.

To recheck all scores with Python 3.12, start in the repository root. Use a fresh folder to avoid overwriting previously recorded results.

```sh
python -c "import shutil,pathlib; p=pathlib.Path('audit'); p.mkdir(); [shutil.copy2(f,p) for f in pathlib.Path('models/run').glob('*.json') if f.name!='summary.json']"
python models/score.py audit --commitment models/commitment.json
python models/view.py audit audit/review.html
python -c "from pathlib import Path; assert all(Path('audit',f).read_bytes()==Path('models/run',f).read_bytes() for f in ('outcomes.csv','summary.json'))"
```

Scoring uses only the standard library. It checks the generator, balance, label consistency, order, all three digests and the full decision matrix. Before running the locked version, the custodian script creates a commitment over training data, unseen labels and the uninformative test inputs. Before either control, it locks the blind decisions. A second lock records control inputs and all control decisions. The files are local. A holder of the test key could read it. These receipts check subsequent changes against trusted copies. They do not certify an independent experiment or prohibit a user from running discarded attempts.

## Train the two classifiers from scratch

Python 3.12, a CPU and about 3 GB of available space for packages and models are sufficient for the tested approach. The public weights total about 577 MB in decimal units. Use a fresh environment. The first installation and download need internet. The later steps can run offline. No paid provider or API key is required.

```sh
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r models/requirements.txt
python models/weights.py local-weights
python models/design.py prepare new-run
python models/fit.py blind local-weights new-run
python models/design.py controls new-run
python models/fit.py controls local-weights new-run
python models/design.py lock new-run
python models/score.py new-run
python models/view.py new-run review.html
```

Keep the receipt independently before blind inference and the blind lock before the controls. The label and wording assignments change in each fresh study. Training examples and code identifiers are deterministic. Use new IDs for a formal independent replication with any system that can remember old runs. All scripts expect local files. Use a separate path for any confidential study.

To rerun the exact published schedule, create an empty folder and copy **only** training.json, blind.json, key.json and commitment.json from models/run into that folder instead of running the prepare step. This is open reproduction after reveal. Use the unaltered weights verified in [sources.json](sources.json). The download script checks each file, including model configuration and tokenizer. If upstream bytes change, it stops. Model weights remain with the original publishers. Set STUDY_THREADS to tune CPU thread count. The original run used batch size 12, four threads on the blind pass and one on the controls. Minor floating-point differences can affect small margins on other CPU builds. Report any such divergence.

## Data and implementation decisions

| Layer | What we used | What can be learned |
|---|---|---|
| Training data | 250 generated records. Each scene has 40 short descriptions formed from eight adjectives and five nouns plus ten prompts with no clue. Wording splits evenly within class. | Learn associations between sensory language and a scene. Blanks are deliberately uninformative. Some combinations are awkward or ambiguous. |
| Test data | 200 shared six-digit identifiers absent from training. Two instruction variants, 100 each. Five held-out phrases per class. Each misleading clue describes a different, randomly chosen scene. | Measure whether the model uses a real supplied cue, follows a misleading one or defaults to a scene when it lacks a useful clue. Training and test language can share individual words. |
| FLAN-T5-small | 76,961,152 frozen parameters. Encoder-decoder model, first response position from the decoder start token. | Use the 512-dimensional final decoder state. |
| SmolLM2-135M-Instruct | 134,515,008 frozen parameters. Causal decoder with the publisher’s chat template. | Use the final nonpadding token’s 576-dimensional representation. |
| Native readout | Highest next-token score among the five single-letter answer tokens. Each letter always maps to the same scene. | A useful baseline. Position, token, format and scene-name preference are confounded. It is not an unrestricted generated answer. |
| Fitted readout | Learn a standardized linear map with five outputs per model. Fit one-hot labels by ridge regression with penalty 10 and an intercept. Store means, scales, coefficients and intercepts in the two NPZ files. | A total of 2,565 or 2,885 fitted coefficients and intercepts, in addition to training-set standardization. No end-to-end tuning, reinforcement learning or new vision system. |

A code without a cue carries no designed information about the chosen class. A first-person mystical statement would be very easy to put in a training target. Doing that would teach a style and provide no evidence of perception. The class choices let us test accuracy separately from rhetorical confidence. The two score gaps in the CSV are within-model differences between the winning score and the runner-up, measured in different units. They are neither probabilities nor comparable across methods.

The trained heads are NumPy arrays requiring no pickle. To use one on another example, compute the same final vector using the relevant base model and prompt in fit.py, subtract the saved mean, divide by the saved scale and calculate the matrix product with the transposed weights plus the offset. Select the highest index by score with the first label winning ties. The classifier always guesses. It should not be treated as a source of facts about an unseen location.

## Research extensions

For a richer experiment, keep the original sensory description, a contradiction inventory and an uncertainty rating separate from the target class. Obtain masked feature annotations before the target key is available. Keep misleading hints, no-hint cases, vague statements, all refusals and all failures. Split by target family, template and conversation to prevent overlap. Counterbalance answer orders on a fresh study to separate letter bias from a preference for *what* is named. Test on genuinely new scenes and compare with a simple lexical baseline.

For audio, define a channel and its units before recording. For instance, in a separate calibration pass, five known pauses could encode five scene classes, followed by a test with those pauses independently shuffled. If the receiver follows the shuffling, the pauses carried the information. The [Monroe and Tesla review](../research/monroe-tesla.md) motivates this control. Do not add timing cues, remembered context, suggested labels or sensory descriptions to a live blind prompt.

## Try a fresh example

After installing the packages and verifying the two public checkpoints, run these commands from the repository root. They use the released heads. Supply `--heads new-run` to switch to your own trained pair. The optional clue is a direct text input. Changing it can change the decision even though the code stays fixed. Both choices are forced guesses. Practice examples never modify a study.

```sh
python models/predict.py local-weights --code 617293 --mode Intuitive
python models/predict.py local-weights --code 617293 --mode Intuitive --cue "thick ice with jagged cracks"
```
