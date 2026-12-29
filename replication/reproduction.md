# Reproducing the five-scene replication

Start in the repository root. The evidence bundle contains the same paths. Download [Scene-Replication.html](Scene-Replication.html) and open it in a browser for a completely offline review. It includes the 200 blind choices, the 120 cue and neutral responses, training comparisons and an exploratory menu diagnostic. The response-format follow-up adds 80 paired measurements. The 50 unscored diagnostic choices are in [layout-results.csv](run/layout-results.csv).

## Audit without model downloads

Use Python 3.12. Keep the original line endings. Use a fresh directory for derived outputs. The first two commands need only the Python standard library.

```sh
python replication/check.py
python replication/view.py replication/run review.html
python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0
python replication/check.py --full
```

The first command verifies both sets of recorded hashes, rebuilds the prompts and scores, checks the diagnostics, reconciles the V1 audit and rejects two deliberately changed copies. Full mode restores the [frozen representations](features/index.json), fits the classifiers, checks the complete 960-row transfer table and checks exact probabilities with SciPy. It does not regenerate token logits or text embeddings. A byte-level mismatch on a different CPU or library build merits inspection even if winners agree. Compare winning classes and unrounded scores before interpreting it.

## Run the models

Tested with Python 3.12.16 and Node 24.24.0 on x86-64 Linux, CPU only. The model downloads total about 2.3 GB, plus runtime dependencies. Install the matching Python and Node versions. No API key or paid service is needed. All generated work goes under a fresh directory. On Windows, use a compatible native binary for node-llama-cpp or run in WSL. The Windows model runner was not tested here.

```sh
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r models/requirements.txt
npm ci --prefix replication --ignore-scripts --no-fund --no-audit
python replication/weights.py local-weights
python replication/prepare.py prepare work-v2
```

Archive the initial commitment independently before inference. The folder now contains labels, so move them to a separate custodian or give a separate inference account only the models, code, blind schedule and an empty output location. For a higher-assurance study, a second person should issue the code schedule, keep all keys offline, and log all attempts. The included design separates files and process inputs on one computer. It does not enforce OS-level isolation. The released target labels have already been revealed. Reusing them is replay.

```sh
node replication/qwen.mjs local-weights/Qwen3.5-2B-Q4_K_M.gguf work-v2/blind.json work-v2/qwen.jsonl
python replication/prepare.py blind work-v2
```

Archive the blind lock before revealing the key. Repeat for the cue responses, then score with the custodian files in place.

```sh
node replication/qwen.mjs local-weights/Qwen3.5-2B-Q4_K_M.gguf work-v2/challenge.json work-v2/challenge.jsonl
python replication/prepare.py challenge work-v2
python replication/blind_score.py work-v2
python replication/challenge_score.py work-v2
python replication/sensitivity.py work-v2
python replication/layout.py make work-v2
node replication/layout.mjs local-weights/Qwen3.5-2B-Q4_K_M.gguf work-v2/layout.json work-v2/layout.jsonl
python replication/layout.py score work-v2
node replication/format.mjs local-weights/Qwen3.5-2B-Q4_K_M.gguf work-v2/challenge.json work-v2/format.jsonl
python replication/format_score.py work-v2 --lock
python replication/format_score.py work-v2
```

The worker verifies the GGUF and the five single-token letter IDs. One context is cleared between items. Context length is 256, batch size 128 and two CPU threads. It uses greedy next-token evaluation and retains all five logits plus the unconstrained token. If interrupted, reuse the same paths only with verified existing rows. A malformed or incomplete row is an error. Keep failed logs. For an exact schedule replay, copy the seven files listed by [commitment.json](commitment.json) and that receipt from [run](run) to an empty work directory instead of running the prepare step. The two lock commands still create new receipts.

```sh
python replication/encode.py BGE local-weights work-v2/vectors
python replication/encode.py FLAN local-weights work-v2/vectors
python replication/encode.py Smol local-weights work-v2/vectors
python replication/transfer.py work-v2 --features work-v2/vectors
python replication/transfer.py work-v2
python replication/stress.py local-weights work-v2
python replication/repair.py local-weights work-v2
python replication/projection.py local-weights work-v2
python replication/view.py work-v2 work-v2/results.html
```

The two primary questions use the fixed [protocol](protocol.md). The later studies use [stress](stress.md), [augmentation](intervention.md), [projection](projection.md), [layout](layout.md) and [format](format.md) plans. For the training comparison alone, replace all three encode commands with `python replication/cache.py restore work-v2/vectors`. The stress and repair steps need BGE weights. On replay, the projected representation can differ by singular-vector sign, leaving the projection unchanged. Use a single BLAS thread when comparing fitted heads. The estimator fits means, class centroids and, for the last variant, a five-vector basis. The pretrained networks stay frozen. No token or image training took place.

## Try a new description

With the Python dependencies and local BGE checkpoint, run the three saved classifiers side by side. They always select one of five scenes. A forced choice on an ambiguous prompt is unreliable.

```sh
python replication/try_clue.py local-weights "Raking light picks out fine pleats across the ocher sand." "Raking light picks out fine pleats across the ocher sand. I can safely rule out a city at night."
```

This example is a replay of gallery group 1. The plain and augmented heads switch to the excluded city. The projected head keeps desert dunes. Pass `--heads work-v2` to use newly fitted classifiers. This tool operates on text, does not record prompts, and never contacts Nuance.

## Data and environment record

- Model cards and publisher terms include [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B), [Unsloth GGUF conversion](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF), [BGE-base-en-v1.5](https://huggingface.co/BAAI/bge-base-en-v1.5), [FLAN-T5-small](https://huggingface.co/google/flan-t5-small) and [SmolLM2-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct). Check publisher license terms before reusing weights. The release contains derived embeddings, fitted heads and outputs, with no pretrained checkpoint. [weights.py](weights.py), [bge-files.json](bge-files.json) and [V1 digests](../models/sources.json) pin the bytes. Downloads from upstream main stop if the checksums differ.
- All scene text is synthetic. The code-only arm used system randomness, a hidden assigned label and no image. In the cue arm the embedded text carries the scene evidence. Original synthetic prompts and fitted artifacts are included. No caller audio, recordings, participant IDs, Nuance outputs or other personal data are in this experiment. No human validation, independent custody, ethics clearance or peer review is claimed. AI assistants drafted data, code, review and interpretation. Human authors must verify all material before external research submission.
- Read codes and menu strings as text. In a menu string, digits 0–4 mean desert dunes, glacier valley, erupting volcano, city at night and forest waterfall. In the main schedule, character position maps to A–E. The diagnostic has a separate displayed letter string. Empty targets and outcomes mean unscored. Cue views with a common code are repeated measures. The CSV scorers escape spreadsheet-sensitive token values. Raw model files preserve the originals.
- The [five-scene data](clues.json) are grouped in scene order. Embedding rows 0–199 are original training phrases, 200–299 are new training sentences, 300–319 are development and 320–359 are test. Column values in [transfer-results.csv](run/transfer-results.csv) following the result are cosine similarities, without probability calibration. [repair.csv](run/repair.csv) and [projection-results.csv](run/projection-results.csv) give named decisions for direct comparison against the target. A group or scene code should stay together when resampling.
