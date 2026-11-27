#!/usr/bin/env python3
"""Build and validate the requirements traceability matrix (RTM).

Reads the markdown requirement tables in 02_Business_Requirements/ and checks:
  * IDs are unique (BR, TR, T)
  * every TR traces to BRs that exist
  * every BR is covered by at least one TR
  * every test a TR names exists in the test catalogue ("REVIEW" = design review)
  * lab and validation-level values come from the allowed sets
It then writes Requirements_Traceability_Matrix.csv (one row per BR-TR pair).

Exit code: 0 = no FAIL (warnings allowed), 1 = at least one FAIL.
Standard library only; Python 3.10+.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

BR_ROW = re.compile(r"^\|\s*(BR-\d{2})\s*\|")
TR_ROW = re.compile(r"^\|\s*(TR-[A-Z]+-\d{2})\s*\|")
T_ROW = re.compile(r"^\|\s*(T-\d{2})\s*\|")
ALLOWED_LABS = {"LAB1", "LAB2", "LAB3", "LAB4", "LAB5", "LAB6", "ALL", "DOC"}
ALLOWED_LEVELS = {"EMU", "SIM", "DOC", "n/a"}
# Catalogue tests that legitimately have no TR (reason recorded in the TR document).
UNREFERENCED_OK = {"T-17"}


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse(path: Path, row: re.Pattern) -> list[list[str]]:
    return [cells(l) for l in path.read_text(encoding="utf-8").splitlines() if row.match(l)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    args = ap.parse_args()
    req_dir = args.repo / "02_Business_Requirements"
    brs = parse(req_dir / "Business_Requirements.md", BR_ROW)
    trd = req_dir / "Technical_Requirements.md"
    trs = parse(trd, TR_ROW)
    tests = parse(trd, T_ROW)

    fails: list[str] = []
    warns: list[str] = []

    def unique(kind: str, ids: list[str]) -> None:
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            fails.append(f"duplicate {kind} IDs: {', '.join(dup)}")

    br_ids = [r[0] for r in brs]
    tr_ids = [r[0] for r in trs]
    t_ids = [r[0] for r in tests]
    unique("BR", br_ids)
    unique("TR", tr_ids)
    unique("test", t_ids)
    br_prio = {r[0]: r[3] for r in brs}

    covered: set[str] = set()
    used_tests: set[str] = set()
    pairs: list[dict[str, str]] = []
    for r in trs:
        if len(r) != 7:
            fails.append(f"{r[0]}: expected 7 columns, found {len(r)}")
            continue
        tr_id, text, traces, stds, verify, lab, level = r
        refs = [t.strip() for t in traces.split(",") if t.strip()]
        for ref in refs:
            if ref not in br_prio:
                fails.append(f"{tr_id}: traces to unknown {ref}")
            covered.add(ref)
        tlist = [t.strip() for t in verify.split(",") if t.strip()]
        for t in tlist:
            if t != "REVIEW" and t not in t_ids:
                fails.append(f"{tr_id}: unknown test {t}")
            used_tests.add(t)
        if lab not in ALLOWED_LABS:
            fails.append(f"{tr_id}: lab '{lab}' not in {sorted(ALLOWED_LABS)}")
        level_parts = {level} if level == "n/a" else set(level.split("/"))
        if not level_parts <= ALLOWED_LEVELS:
            fails.append(f"{tr_id}: level '{level}' not allowed")
        for ref in refs:
            pairs.append({"BR_ID": ref, "BR_Priority": br_prio.get(ref, "?"), "TR_ID": tr_id,
                          "Tests": " ".join(tlist), "Lab": lab, "Level": level,
                          "Standards": stds, "TR_Text": text})

    for b in br_ids:
        if b not in covered:
            fails.append(f"{b} ({br_prio[b]}) is not covered by any TR")
    for t in t_ids:
        if t not in used_tests and t not in UNREFERENCED_OK:
            warns.append(f"{t} is in the catalogue but no TR uses it")

    out = req_dir / "Requirements_Traceability_Matrix.csv"
    pairs.sort(key=lambda p: (p["BR_ID"], p["TR_ID"]))
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pairs[0].keys()) if pairs else ["BR_ID"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(pairs)

    print(f"BRs: {len(br_ids)}  TRs: {len(tr_ids)}  tests: {len(t_ids)}  BR-TR links: {len(pairs)}")
    print(f"BR coverage: {len(set(br_ids) & covered)}/{len(br_ids)}")
    print(f"tests used: {len(used_tests - {'REVIEW'})}/{len(t_ids)} (allowed unreferenced: {sorted(UNREFERENCED_OK)})")
    for f in fails:
        print(f"FAIL  {f}")
    for wmsg in warns:
        print(f"WARN  {wmsg}")
    print(f"wrote {out.relative_to(args.repo)}")
    print("RESULT:", "FAIL" if fails else "PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
