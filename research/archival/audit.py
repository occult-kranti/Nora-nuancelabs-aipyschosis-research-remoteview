"""Validate a hand-coded archival table and reproduce its descriptive counts.

Run from any directory with Python 3.9 or newer. No input besides the companion
CSV. The program does not fetch recordings or make independent judgments.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().with_name("episodes.csv")
DESCRIPTIONS = ("NR1", "NR2", "EM1")
COMPARATOR = "EM2"
EPISODES = DESCRIPTIONS + (COMPARATOR, "RP1")
FEEDBACK = ("initial", "encouraged", "informed")
LINKS = {"associated", "affirmed", "unresolved", "reused", "redirected", "named"}


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def read_data(path):
    with path.open(encoding="utf-8", newline="") as src:
        reader = csv.DictReader(src)
        require(reader.fieldnames == "episode unit locator speaker kind feedback link corresponds_to observation".split(),
                "Unexpected header")
        rows = list(reader)
    require(set(r["episode"] for r in rows) == set(EPISODES), "Incorrect episode set")
    units, last_time, matched = {}, -1, set()
    feedback_count = Counter()
    for r in rows:
        uid, ep, kind = r["unit"], r["episode"], r["kind"]
        require(None not in r and all(v for k, v in r.items() if k != "corresponds_to"), f"Malformed row {uid}")
        require(uid not in units, f"Duplicate unit {uid}")
        if ep.startswith("NR"):
            require(re.fullmatch(r"[0-9]{2}:[0-5][0-9]", r["locator"]), uid)
            mm, ss = map(int, r["locator"].split(":"))
            t = 60 * mm + ss
            require(t >= last_time, f"Out of order at {uid}")
            last_time = t
        if kind == "answer":
            require(r["speaker"] == "persona" and ep != "RP1", uid)
            require(r["feedback"] in FEEDBACK and r["link"] in LINKS, uid)
            require((feedback_count[ep] == 0) == (r["feedback"] == "initial"), f"Check feedback before {uid}")
        else:
            require((r["feedback"], r["link"]) == ("na", "na"), uid)
        if kind == "feedback":
            require(r["speaker"] == "caller", uid)
            feedback_count[ep] += 1
        ref = r["corresponds_to"]
        require((kind == "retelling") == bool(ref), f"Check correspondence at {uid}")
        if ref:
            require(ep == "RP1" and ref in units and units[ref]["episode"].startswith("NR"), uid)
            require(ref not in matched, f"Repeated retelling source {ref}")
            matched.add(ref)
        units[uid] = r
    return rows


def analyze(rows):
    answers = [r for r in rows if r["kind"] == "answer"]
    groups = {ep: [r for r in answers if r["episode"] == ep] for ep in DESCRIPTIONS + (COMPARATOR,)}
    descriptive = [r for ep in DESCRIPTIONS for r in groups[ep]]
    def linked(phase, codes):
        return sorted({r["episode"] for r in descriptive if r["feedback"] in phase and r["link"] in codes})

    mapped = {r["corresponds_to"] for r in rows if r["kind"] == "retelling"}
    nora = [r for r in rows if r["episode"].startswith("NR")]
    first = [r for r in nora if r["episode"] == "NR1"]
    def coverage(items, weak=True):
        retained = [r["unit"] for r in items if r["unit"] in mapped and (weak or r["unit"] != "N02")]
        return {"selected": len(items), "represented": len(retained), "units": retained}

    positions = [i for i, r in enumerate(groups[COMPARATOR], start=1) if r["link"] == "named"]
    return {
        "source_rows": dict(Counter(r["episode"] for r in rows)),
        "answer_groups_by_feedback": {ep: dict(Counter(r["feedback"] for r in seq))
                                      for ep, seq in groups.items()},
        "descriptive_episodes": len(DESCRIPTIONS),
        "episodes_with_a_new_caller_linked_detail": {
            "initial_only": linked(["initial"], {"affirmed", "associated"}),
            "any_stage": linked(FEEDBACK, {"affirmed", "associated"}),
            "initial_or_encouraged": linked(["initial", "encouraged"], {"affirmed", "associated"}),
        },
        "nora_referent_check": {
            "description_groups": len(groups["NR1"] + groups["NR2"]),
            "associated_but_not_named": sum(r["link"] == "associated" for ep in ("NR1", "NR2") for r in groups[ep]),
            "named": sum(r["link"] == "named" for ep in ("NR1", "NR2") for r in groups[ep]),
        },
        "sport_comparator": {"proposals": len(groups[COMPARATOR]), "accepted_positions": positions},
        "repost_mapping": {
            "both_episodes": coverage(nora), "without_loose_uncertainty_match": coverage(nora, False),
            "first_episode_including_recount": coverage(first),
            "first_episode_before_second": coverage([r for r in first if r["kind"] != "recount"]),
            "second_episode": coverage([r for r in nora if r["episode"] == "NR2"]),
        },
    }


if __name__ == "__main__":
    print(json.dumps(analyze(read_data(DATA)), indent=2))
