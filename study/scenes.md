# Generated scenes for a new study

This is an offline stimulus generator for a **separate, prospectively declared run**. It does not change the archived photo schedule, reuse targets, retrieve a key, choose correct slots, contact the personas, or score any answers. These are original, tightly controlled vector illustrations. Their results would apply to this particular scene distribution. Combining them with photographic trials would change the estimand.

## Run on the isolated custodian computer

Use Python 3.10 or newer, the Inkscape command line and ImageMagick 7 (`magick`). For independent verification also install Pillow. All rendering is local. No model credentials or online services are used. Use a fresh assignment and key for this arm and a new output directory every time.

```sh
python scenes.py new-study/ids.json new-study/scene-bank
python verify_scenes.py new-study/scene-bank
```

The input file is a JSON list of 200 fresh, distinct six-digit **strings**, with no leading zeros. ID order determines filenames only. Start from the same neutral ID list used for the new run’s planning, never a list ordered using hidden outcomes. The generator creates an independent 32-byte seed from OS randomness and uses a local Python pseudo-random stream to draw the stimuli. It rejects an existing output directory. If interrupted, leave the incomplete directory out of the trial workflow and log the failure.

The generator writes into the output directory.

| Path | Contents and handling |
|---|---|
| `photos/<id>/A.jpg` through `E.jpg` | Five 232 × 232 RGB JPEG choices per ID for blinded judging after transcript freeze. |
| `credits.csv` | Same nine columns as the photo-bank checker. Each row includes the SHA-256 digests of the exact standalone SVG source and of the final JPEG. |
| `source/<id>/<slot>.svg` | Original drawings, for later inspection. |
| `manifest.json` | Script, seed and CSV digests. Only the commitment to the credits CSV is needed to identify the complete bank in advance. |
| `PRIVATE-SEED.hex` and `PRIVATE-ATTRIBUTES.csv` | Private custodian records. Isolate from operators, judges and model inputs until results are final. |

Use the bank only after the verifier passes. Register the CSV digest before collection. Independently choose each target slot uniformly using the separate custodian procedure. Never derive slot selection from the stimulus seed, visual attributes, filenames or IDs. Do not expose candidate images or labels while collecting impressions. Supply the five unannotated candidates only to the blind judging workflow.

## Stimulus construction

Each set contains five different subjects, counts 1–5, five foreground colors and five sky palettes, independently shuffled. Subjects range from a sailboat and butterfly to a rocket and car. Two adjacent sets exhaust a shuffled ten-subject deck. This balances the pool at 100 occurrences per subject. Candidate order does not prescribe the correct slot. Small changes to direction, sky details and foreground geometry prevent exact repeats. Shapes, silhouettes and quantities supplement color. Do not use this arm to infer a person's ability to distinguish similar hues.

Use the same prompt, blinded first-rank scoring and reporting rule as the declared arm. If studying color, shape, subject or count matches as new endpoints, commit their matching rules and multiple-testing plan before seeing data. Matching one such attribute alone is not a primary hit. Record renderer versions and retain the generated bank because rasterization can differ across machines. The software verifies unique decoded images and byte-level integrity, not equal perceptual salience.
