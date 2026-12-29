#!/usr/bin/env python3
"""Verify or reconstruct the public candidate photographs. No target key is required."""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
SOURCE = "https://huggingface.co/datasets/KoalaAI/StockImages-CC0"
REV = "206f3575579f1187548c6f47042ae9174c0a51fc"
PARTS = {
    "data/train-00000-of-00002.parquet": "8d0ab6f1c1da83682e752c00b96db0f9c00db9f3364622e776a65a54e49dad1a",
    "data/train-00001-of-00002.parquet": "f04f27040e19a92b65168634b174ca527482cb09bdb370ec07e1fe2a69dab472",
}


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def manifest(path):
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    keys, sources, hashes = set(), set(), set()
    for row in rows:
        if (not re.fullmatch("[1-9][0-9]{5}", row["trial_id"])
                or not re.fullmatch("[A-E]", row["slot"])
                or row["source_dataset"] != SOURCE or row["revision"] != REV
                or row["license"] != "CC0-1.0" or row["shard"] not in PARTS
                or not all(re.fullmatch("[a-f0-9]{64}", row[k])
                           for k in ["sha256_source", "sha256_jpeg"])):
            raise ValueError("Incorrect candidate manifest format or source.")
        keys.add((row["trial_id"], row["slot"]))
        sources.add((row["shard"], int(row["row_zero_based"])))
        hashes.add(row["sha256_jpeg"])
    if not (len(rows) == len(keys) == len(sources) == len(hashes) == 1000
            and len({i for i, _ in keys}) == 200):
        raise ValueError("Expected 200 complete five-photo sets and 1,000 unique images.")
    return rows


def relative(row):
    return Path(row["trial_id"]) / (row["slot"] + ".jpg")


def verify(dest, rows):
    expected = {relative(row) for row in rows}
    actual = {p.relative_to(dest) for p in dest.rglob("*.jpg")}
    if actual != expected:
        raise ValueError("Incomplete photo bank or unexpected JPEGs.")
    failures = sum(sha256(dest / relative(row)) != row["sha256_jpeg"] for row in rows)
    if failures:
        raise ValueError(f"{failures} JPEGs differ from the original bank. Check encoder versions.")
    print("Verified 200 sets, 1,000 unique JPEGs and all checksums.")


def get_part(cache, name):
    local = cache / Path(name).name
    if not local.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            candidate = Path(tmp) / "download.parquet"
            with urllib.request.urlopen(f"{SOURCE}/resolve/{REV}/{name}", timeout=180) as stream:
                with candidate.open("wb") as out:
                    shutil.copyfileobj(stream, out)
            if sha256(candidate) != PARTS[name]:
                raise ValueError("Downloaded source file failed verification.")
            candidate.rename(local)
    elif sha256(local) != PARTS[name]:
        raise ValueError(f"Cache mismatch for {name}")
    return local


def encode(item):
    raw, row, dest = item
    if hashlib.sha256(raw).hexdigest() != row["sha256_source"]:
        raise ValueError("Source image mismatch.")
    jpeg = subprocess.run(
        ["magick", "-quiet", "-define", "jpeg:size=480x480", "jpeg:-",
         "-auto-orient", "-thumbnail", "232x232>", "-quality", "72", "-strip", "jpeg:-"],
        input=raw, stdout=subprocess.PIPE, check=True,
        env={**os.environ, "MAGICK_THREAD_LIMIT": "1"},
    ).stdout
    if hashlib.sha256(jpeg).hexdigest() != row["sha256_jpeg"]:
        raise ValueError("JPEG encoder differs. Use the pinned ImageMagick version in SOURCES.md.")
    target = dest / relative(row)
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(jpeg)


def build(rows, dest, cache):
    import pyarrow.parquet as pq
    if dest.exists():
        raise FileExistsError("Choose an unused --out directory. Existing files will not be replaced.")
    if shutil.which("magick") is None:
        raise RuntimeError("ImageMagick 7 with the 'magick' command is required.")
    cache.mkdir(exist_ok=True, parents=True)
    dest.parent.mkdir(exist_ok=True, parents=True)
    by_shard = defaultdict(dict)
    for row in rows:
        by_shard[row["shard"]][int(row["row_zero_based"])] = row
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp, ThreadPoolExecutor(4) as executor:
        staged = Path(tmp) / "photos"
        staged.mkdir()
        for name, index in by_shard.items():
            source = pq.ParquetFile(get_part(cache, name))
            start = 0
            for batch in source.iter_batches(batch_size=40, columns=["image"]):
                records = batch.column(0).field("bytes")
                jobs = [(data.as_py(), index[j], staged) for j, data in enumerate(records, start)
                        if j in index]
                list(executor.map(encode, jobs))
                start += len(batch)
        verify(staged, rows)
        staged.rename(dest)


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--credits", type=Path, default=HERE / "credits.csv")
    arg.add_argument("--out", type=Path, default=HERE / "photos")
    arg.add_argument("--cache", type=Path, default=Path.home() / ".cache" / "blind-photo-bank")
    arg.add_argument("--verify-only", action="store_true", help="Check existing JPEGs offline.")
    opts = arg.parse_args()
    rows = manifest(opts.credits)
    if opts.verify_only:
        verify(opts.out, rows)
    else:
        build(rows, opts.out, opts.cache)


if __name__ == "__main__":
    main()
