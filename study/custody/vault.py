#!/usr/bin/env python3
"""Offline custodian for the two-persona, 200-target study. Never prints choices."""
from __future__ import annotations

import argparse
import base64
import csv
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import sys

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

FORMAT = "blind-photo-v1"
SLOTS = "ABCDE"


def check(test, message):
    if not test:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    obj = {}
    for key, val in pairs:
        check(key not in obj, "Duplicate JSON property.")
        obj[key] = val
    return obj


def parse(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def store(path, data, private=False):
    """Exclusive creation prevents accidental replacement, including through symlinks."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600 if private else 0o644)
    with os.fdopen(fd, "wb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())


def valid_ids(items):
    check(isinstance(items, list) and len(items) == 200 and
          all(isinstance(i, str) and re.fullmatch("[1-9][0-9]{5}", i) for i in items) and
          len(set(items)) == 200, "Expected 200 distinct six-digit IDs.")
    return sorted(items)


def public_bank(ids_path, credits):
    ids = valid_ids(parse(ids_path.read_bytes()))
    raw = credits.read_bytes()
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    check(len(rows) == 1000 and {(r["trial_id"], r["slot"]) for r in rows}
          == {(i, s) for i in ids for s in SLOTS}, "Manifest must cover A–E for every ID.")
    hashes = {r["sha256_jpeg"] for r in rows}
    check(len(hashes) == 1000 and all(re.fullmatch("[a-f0-9]{64}", h) for h in hashes),
          "Expected 1,000 unique photo digests.")
    return ids, digest(raw)


def validate_key(answers, ids):
    check(isinstance(answers, dict) and sorted(answers) == ids and
          set(answers.values()) <= set(SLOTS), "Invalid answer map.")


def unseal(vault, secret):
    check(vault["format"] == FORMAT and vault["cipher"] == "AES-256-GCM", "Unknown vault format.")
    check(len(secret) == 32, "Invalid custodian key length.")
    metadata = {k: v for k, v in vault.items() if k != "ciphertext"}
    data = AESGCM(secret).decrypt(base64.b64decode(vault["nonce"], validate=True),
                                   base64.b64decode(vault["ciphertext"], validate=True),
                                   canonical(metadata))
    answers = parse(data)
    validate_key(answers, valid_ids(vault["ids"]))
    check(digest(canonical(answers)) == vault["commitment"], "Key commitment mismatch.")
    return answers


def seal(ids_path, credits, public, private, existing=None):
    """For new studies, select slots independently with the OS random generator."""
    ids, manifest_sha = public_bank(ids_path, credits)
    check(not public.exists() and not private.exists(), "Use fresh vault and secret paths.")
    check(public.parent.resolve() != private.parent.resolve(),
          "Keep the secret in a separate, private directory outside the project.")
    choices = existing if existing is not None else {i: secrets.choice(SLOTS) for i in ids}
    validate_key(choices, ids)
    plaintext = canonical(choices)
    key, nonce = AESGCM.generate_key(bit_length=256), secrets.token_bytes(12)
    info = {"format": FORMAT, "cipher": "AES-256-GCM", "ids": ids,
            "purpose": "demonstration" if existing is not None else "study",
            "credits_sha256": manifest_sha, "commitment": digest(plaintext),
            "nonce": base64.b64encode(nonce).decode("ascii")}
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, canonical(info))
    vault = dict(info, ciphertext=base64.b64encode(ciphertext).decode("ascii"))
    check(unseal(vault, key) == choices, "In-memory vault verification failed.")
    store(private, key, private=True)
    store(public, canonical(vault))
    check(unseal(parse(public.read_bytes()), private.read_bytes()) == choices,
          "On-disk vault verification failed.")
    print("Verified 200 sealed assignments. Public commitment:", info["commitment"])


def validate_locks(vault, raw_plan, raw_responses, raw_judging):
    plan, responses, judging = map(parse, (raw_plan, raw_responses, raw_judging))
    check(isinstance(plan, list) and len(plan) == 400, "Incomplete plan.")
    check(responses["plan_sha256"] == digest(raw_plan), "Frozen plan hash mismatch.")
    check(responses["commitment"] == vault["commitment"], "Wrong study commitment.")
    check(judging["responses_sha256"] == digest(raw_responses), "Frozen responses hash mismatch.")
    rows, ranks = responses["rows"], judging["ranks"]
    check(isinstance(rows, list) and len(rows) == 400, "Need 400 delivered trials.")
    check(isinstance(ranks, dict) and len(ranks) == 400, "Need 400 locked rankings.")
    ids = valid_ids(vault["ids"])
    expected = {(i, name) for i in ids for name in ("Nora", "Emma")}
    check({(p["id"], p["persona"]) for p in plan} == expected,
          "Each target must be presented to each persona exactly once.")
    modes = {p["id"]: p["mode"] for p in plan}
    check(Counter(modes.values()) == {"Analyze": 100, "Intuitive": 100},
          "Expected 100 matched trials in each mode.")
    check({p["alias"] for p in plan} == set(ranks), "Judge aliases do not match.")
    for seq, (p, r) in enumerate(zip(plan, rows), 1):
        check(type(p["seq"]) is int and type(r["seq"]) is int and p["seq"] == r["seq"] == seq,
              "Missing or out-of-order response.")
        check(isinstance(p["alias"], str) and p["alias"].strip() and p["mode"] == modes[p["id"]]
              and isinstance(p["display"], str) and sorted(p["display"]) == list(SLOTS),
              "Invalid assignment or display order.")
        check(r["status"] in ("response", "refusal", "silence")
              and isinstance(r["source"], str) and r["source"].strip()
              and isinstance(r["response"], str)
              and (r["status"] != "response" or r["response"].strip()),
              "Unrun, undelivered or unsourced response.")
        rank = ranks[p["alias"]]
        check(isinstance(rank, str) and sorted(rank) == list("12345"),
              "Need a complete five-position rank for each alias.")
    return digest(raw_judging)


def reveal(args):
    vault = parse(args.vault.read_bytes())
    frozen = validate_locks(vault, args.plan.read_bytes(), args.responses.read_bytes(),
                            args.judging.read_bytes())
    # Validation runs before the private key is accessed.
    choices = unseal(vault, args.secret.read_bytes())
    store(args.out, canonical(choices), private=True)
    print("Validated 400 responses and rankings. Judging file SHA-256:", frozen)
    print("Wrote answer map. Public commitment:", vault["commitment"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for command, extras in [("create", ("ids", "credits")),
                            ("reveal", ("plan", "responses", "judging", "out"))]:
        sub = actions.add_parser(command)
        for name in ("vault", "secret", *extras):
            sub.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if args.action == "create":
        seal(args.ids, args.credits, args.vault, args.secret)
    else:
        reveal(args)


if __name__ == "__main__":
    try:
        main()
    except InvalidTag:
        sys.exit("Vault authentication failed. Check the public file and custodian key.")
    except (OSError, ValueError, KeyError, TypeError, IndexError, csv.Error) as exc:
        # Avoid echoing malformed input, private paths, or response contents.
        sys.exit(f"Operation failed ({type(exc).__name__}). Check file access, integrity and completeness.")
