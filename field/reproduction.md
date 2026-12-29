# Run the archive lab

Run commands from the folder containing `field`, `models` and `replication`. The viewer and released-result check work without downloading data or using any account. Always use the original binary files and LF text for byte comparisons.

## Inspect the results offline

Open `field/Remote-Viewing-Lab.html` in a desktop or mobile browser with JavaScript enabled. If opened from GitHub, download the HTML first. Use **Try a match** to compare one supplied description with five others using the four lexical filters. **New speakers** shows the separate follow-up. No prompts leave the page. External source links open only if selected.

Run the standard-library audit using Python 3.12. It checks the split lists, head digests, rankings, the paired changes, all 1,074 confidence forecasts, Brier losses and the viewer rebuild. It checks the numerical ledger against the stored similarities. A new inference run needs the source files below.

```sh
python field/check.py
```

| Ledger | How to interpret it |
|---|---|
| [scores.csv](run/scores.csv) | 7 methods × (240 archive queries + 100 known-image caption queries) |
| [transfer.csv](run/transfer.csv) | 8 methods × 50 queries with different speaker labels |
| [ablation.csv](run/ablation.csv) | 4 filters × the same 290 archive queries, including repeat baseline rows |
| [calibration-results.csv](run/calibration-results.csv) | 1,074 historical outcomes. The final column records whether a forecast classified an outcome correctly. |

Each ranking row lists the choices and similarities in presentation order, separated by pipes. A higher score indicates a closer match. Equal maxima resolve in presentation order in the research ledgers. The practice tool flags ties. The truth column is the project or caption group. Reference and source identify speaker slots or caption order. The four ledgers describe distinct analyses with repeated rows. Do not add up rows to obtain a number of trials.

## Try the two neural matchers

Tested on Linux x86-64 with Python 3.12.16, CPU, two PyTorch threads and single-threaded NumPy fitting. Use an isolated environment. On Windows, substitute `.\.venv\Scripts\Activate.ps1` for the shell activation line. `get_models.py` downloads only the two public encoders needed for this study and verifies their SHA-256 hashes. No API keys, GPU rental or paid inference are required.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r models/requirements.txt
python -m pip install openpyxl==3.1.5
python field/get_models.py local-weights
python field/match.py field/example.json local-weights
```

The example is fictional. All eight methods selected candidate 3 in the smoke test. For your own example, supply a JSON array of six strings, query first. Use only descriptive excerpts that you have permission to process. Remove names, task instructions and feedback. The matcher uses the original cap with no automatic introductory skip for user excerpts. Each entry needs two dictionary matches and at least one term from training. It loads local weights, uses temporary files for vectors and prints rankings. The learned blends combine frozen similarities with the word baseline. The separately fitted projections are also reported. A score is a similarity, never a probability of remote perception.

## Reproduce training from the public sources

Check the [source terms](protocol.md) and [calibration notice](run/ATTRIBUTION.txt) before downloading. Use an empty working directory outside version control for private data. Commands below use the repository's ignored `field-private` directory. Never upload that directory. If a download changes, the scripts stop. Recover the exact listed version from its publisher and keep the verification checks. Public hosting and access can change.

```sh
python field/sources.py field-private
python field/embed.py BGE field-private local-weights field-private/base
python field/embed.py Smol field-private local-weights field-private/base
python field/train.py field-private field-private/base field-private/run
python field/evaluate.py field-private field-private/base field-private/run field-private/run
python field/calibration.py field-private field-private/run
python field/extra.py BGE field-private local-weights field-private/extra
python field/extra.py Smol field-private local-weights field-private/extra
python field/fusion.py fit field-private field-private/base field-private/extra field-private/run field-private/run
python field/fusion.py score field-private field-private/base field-private/extra field-private/run field-private/run
python field/quality.py field-private field-private/run/quality.json
python field/ablation.py field-private field-private/run
python field/view.py field-private/run field-private/fresh.html
python field/compare_runs.py field-private/run
```

Compare files in `field-private/run` to `field/run`. Several scripts use exclusive writes, so start each repetition in a clean working directory. CPU kernels, library versions and newline conversion can affect exact bytes. Model and source verification are separate. A difference in numerical output should be investigated and reported. The fixed data split and primary score ledger must remain intact.

Optional browser regression check on four viewport widths, including validation, filters, local ranking and unexpected network requests.

```sh
python -m pip install playwright
python -m playwright install chromium
python field/browser_test.py
```

Set the environment variable `CHROMIUM` if an existing Chromium executable is available. The Python checker uses assertions. Run without `-O`.
