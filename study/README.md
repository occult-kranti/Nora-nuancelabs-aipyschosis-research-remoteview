# Alternate offline study for photographs or generated illustrations

The [browser application](../Blind-Image-Lab.html) is the simplest implementation for the ten-category study. The Python coordinator below is a separate experiment for one bank of still images. It uses an unstratified 100-of-200 assignment and its own file formats. Keep experiments separate.

Run from this directory on the independent custodian’s device. Python 3.11+, cryptography, Pillow, SciPy, NumPy, Inkscape, ImageMagick 7 and Node 20+ are the relevant dependencies. No package is installed by these commands. Use a fresh private study folder outside the repository and a separate private location for the key. Example shell session for a new generated run follows.

```sh
umask 077
mkdir -p "$HOME/offline-custody" "$HOME/separate-key"
R="$HOME/offline-custody/new-study"
K="$HOME/separate-key/new-study.key"
python study.py setup "$R" "$K"
```

This generates the [illustration bank](scenes.md) and verifies 1,000 images. To run the [CC0 photo](custody/SOURCES.md) alternative, first reconstruct the bank with custody/rebuild.py in a private directory containing the identical credits.csv and a photos subdirectory. Supply `--photos /path/to/that-directory` to **every** study.py command, starting with a fresh study path. The public CC0 manifest is already visible to anyone with this repository. For stronger content concealment use newly generated images on an independent machine.

Timestamp receipt.json, the program digest and protocol. Send only operator-private.html to the operator for manual entry. The operator returns intake.json through a private channel. Follow the delivery and recording procedures in the [protocol](../research/protocol.md). Its visual prompt changes to “illustration” or “photograph” here. Confirm rights to retain and use the resulting material.

```sh
python study.py freeze "$R" /path/to/intake.json
python study.py packet "$R"
```

Independently lock and verify responses.json before transferring only judge-private.html. Review the automated masking for residual identifiers under the blind. The judge returns judging.json after locking all rankings. Timestamp it. Follow [custody instructions](custody/CUSTODY.md) to verify the original commitments before reveal.

```sh
J="/path/to/judging.json"
A="$HOME/separate-key/answers.json"
python custody/vault.py reveal --vault "$R/study-vault.json" --secret "$K" \
  --plan "$R/plan.json" --responses "$R/responses.json" --judging "$J" --out "$A"
python study.py score "$R" "$J" "$A"
```

The custodian gets results-private.html, all-trials.csv and comparison.json. The supplementary null calculation enumerates the five possible true slots within each set, holding both rankings fixed, then convolves pair-hit probabilities across sets. A shared first choice can contribute two hits together. Counting the two guesses as independent would miss that dependence.

Run from here for local tests only.

```sh
node stats.test.js
python -B test_study.py
python -B custody/test_vault.py
python -B power.py --cross-check
```

Only artificial records enter the end-to-end test. Actual images are tested separately using verify_scenes.py or custody/rebuild.py. The archived demonstration ciphertext cannot be used for live work. No solution can prove caller identity or when a file was generated using a local checksum alone.
