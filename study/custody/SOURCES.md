# Candidate photographs

The public bank contains 200 sets of five photographs, 1,000 distinct JPEGs in total. Each image has a 232-pixel long edge. The same five alternatives can be used to compare responses to a matched trial. The inventory contains no indication of which photograph was selected.

## Origin and use

[KoalaAI / StockImages-CC0](https://huggingface.co/datasets/KoalaAI/StockImages-CC0/tree/206f3575579f1187548c6f47042ae9174c0a51fc) labels its photographs [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Provenance rests on the dataset publisher’s declaration. Individual releases were not independently checked. The row numbers in `credits.csv` start at zero inside each of the two pinned Parquet files. Source and thumbnail checksums allow separate verification.

The selection process filtered image tags, dimensions, contrast and perceptual similarity. A contact-sheet review screened for recognizable people and unsuitable material. Small background figures could remain. Each set draws from five broad visual groups. Within-set ordering and trial identifiers were randomized independently of the concealed selection. The sample is curated and results would apply to this bank.

## Verify or rebuild

Run these commands from the directory containing `rebuild.py` and `credits.csv`. Verification uses Python 3.11 or later and reads only local files.

```sh
python rebuild.py --verify-only --out photos
```

Reconstruction downloads approximately 889 MB once. It requires ImageMagick 7 and PyArrow. The reference system used Python 3.12.16, PyArrow 25.0.1, ImageMagick 7.1.1-43 Q16 and libjpeg-turbo 2.1.5. Different encoders may alter the byte-level checksum. Use an unused output path.

```sh
python -m pip install pyarrow==25.0.1
python rebuild.py --out rebuilt-photos
python rebuild.py --verify-only --out rebuilt-photos
```

The script verifies the two source archives and all selected source rows, generates metadata-stripped JPEGs, checks the results against the original manifest and refuses to overwrite an existing bank. It never reads or creates a scoring key. Keep all alternatives away from operators and respondents until their answers have been finalized.
