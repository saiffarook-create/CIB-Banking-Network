#!/usr/bin/env python3
"""Mutation tests for validate_topology.py: inject known faults into a scratch copy of the
source of truth and assert that the intended rule FAILs (and that the clean copy passes).
A validator that is never seen to fail proves nothing. Standard library only.
"""
from __future__ import annotations

import csv
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VALIDATOR = Path(__file__).with_name("validate_topology.py")
PARTS = ["07_Physical_Topology/inventory", "07_Physical_Topology/diagrams", "08_Logical_Topology"]


def rows(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def save(p: Path, rs: list[dict]) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rs[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rs)


def drop_link(root: Path, pred) -> None:
    p = root / "07_Physical_Topology/inventory/links.csv"
    rs = rows(p)
    for i, r in enumerate(rs):
        if pred(r):
            del rs[i]
            break
    save(p, rs)


def edit_dev(root: Path, dev: str, **kw) -> None:
    p = root / "07_Physical_Topology/inventory/devices.csv"
    rs = rows(p)
    for r in rs:
        if r["name"] == dev:
            r.update(kw)
    save(p, rs)


def add_link(root: Path, a: str, ap: str, b: str, bp: str, t: str) -> None:
    p = root / "07_Physical_Topology/inventory/links.csv"
    rs = rows(p)
    rs.append(dict(rs[0], link_id="L9999", a=a, a_port=ap, b=b, b_port=bp, type=t, bundle="", note="mutation"))
    save(p, rs)


def drop_diagram_edge(root: Path) -> None:
    f = root / "07_Physical_Topology/diagrams/PHY-b1001.drawio"
    t = f.read_text(encoding="utf-8")
    t2 = re.sub(r'<mxCell id="e-1" [^>]*>.*?</mxCell>', "", t, count=1, flags=re.S)
    assert t2 != t, "edge e-1 not found"
    f.write_text(t2, encoding="utf-8")


MUTATIONS = [
    ("clean copy", None, None),
    ("M01 bad device name", "R01", lambda r: edit_dev(r, "b1002-sw01", name="B1002-SWITCH")),
    ("M02 port used twice", "R02", lambda r: add_link(r, "hq01-ep01", "eth1", "hq01-ep02", "eth2", "lan")),
    ("M03 leaf loses a spine link", "R05", lambda r: drop_link(r, lambda x: x["a"] == "dc01-lf02" and x["type"] == "fabric")),
    ("M04 server single-homed", "R06", lambda r: drop_link(r, lambda x: x["a"] == "dc02-sv03" and x["type"] == "server")),
    ("M05 ATM site loses a transport", "R08", lambda r: drop_link(r, lambda x: x["a"] == "a100001-ar01" and x["type"] == "wan-lte")),
    ("M06 firewall HA link removed", "R11", lambda r: drop_link(r, lambda x: x["type"] == "fw-ha" and x["a"] == "dc01-df01")),
    ("M07 firewall ASN removed", "R17", lambda r: edit_dev(r, "dc02-pf01", asn="")),
    ("M08 access switches cross-connected", "R15", lambda r: add_link(r, "hq01-as01", "eth90", "hq01-as02", "eth90", "lan")),
    ("M09 spine OOB link removed", "R10", lambda r: drop_link(r, lambda x: x["type"] == "oob" and x["b"] == "dc01-sp02")),
    ("M10 cable missing from a diagram", "D03", drop_diagram_edge),
]


def run(root: Path) -> tuple[int, set[str]]:
    p = subprocess.run([sys.executable, "-I", str(VALIDATOR), "--repo", str(root)], capture_output=True, text=True)
    failed = set(re.findall(r"^FAIL  (\w+)", p.stdout, flags=re.M))
    if "Traceback" in p.stderr:
        failed.add("CRASH")
    return p.returncode, failed


def main() -> int:
    ok = bad = 0
    for label, expect, mutate in MUTATIONS:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for part in PARTS:
                shutil.copytree(REPO / part, root / part)
            if mutate:
                mutate(root)
            rc, failed = run(root)
        good = (rc == 0 and not failed) if expect is None else (rc == 1 and expect in failed)
        ok, bad = (ok + 1, bad) if good else (ok, bad + 1)
        print(f"{'PASS' if good else 'FAIL'}  {label:38s} expected {expect or 'no FAIL':7s} got {sorted(failed) or 'no FAIL'}")
    print(f"# mutation tests: {ok} PASS, {bad} FAIL")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
