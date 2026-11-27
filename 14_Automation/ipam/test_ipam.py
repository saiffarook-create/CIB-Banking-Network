#!/usr/bin/env python3
"""Mutation tests for ipam_validate.py: each injected fault must trip its rule; the clean copy must pass."""
from __future__ import annotations

import csv
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VALIDATOR = Path(__file__).with_name("ipam_validate.py")
PARTS = ["05_IP_Addressing", "06_VLAN_and_VRF", "07_Physical_Topology/inventory"]


def rows(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def save(p: Path, rs: list[dict]) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rs[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rs)


def edit(root: Path, rel: str, match, change=None, delete=False, append=None) -> None:
    p = root / rel
    rs = rows(p)
    hit = [r for r in rs if match(r)]
    assert hit or append, f"no row matched in {rel}"
    if append:
        new = dict(hit[0]) if hit else dict(rs[0])
        new.update(append)
        rs.append(new)
    elif delete:
        rs = [r for r in rs if not match(r)]
    else:
        for r in hit[:1]:
            r.update(change)
    save(p, rs)


S, I, B, V, SM = ("05_IP_Addressing/subnets.csv", "05_IP_Addressing/interfaces.csv", "05_IP_Addressing/ip_blocks.csv",
                  "06_VLAN_and_VRF/vlans.csv", "05_IP_Addressing/summaries.csv")
teller = lambda r: r["site"] == "b1001" and r["vlan_name"] == "USER-TELLER"  # noqa: E731
MUTATIONS = [
    ("clean copy", None, None),
    ("M01 duplicate prefix at another branch", "I04", lambda t: edit(t, S, teller, append={"site": "b1002"})),
    ("M02 gateway outside its subnet", "I05", lambda t: edit(t, S, teller, {"gateway": "10.64.9.1"})),
    ("M03 DHCP range includes the gateway", "I05", lambda t: edit(t, S, teller, {"dhcp_start": "10.64.2.129"})),
    ("M04 wrong broadcast address", "I05", lambda t: edit(t, S, teller, {"broadcast": "10.64.2.190"})),
    ("M05 /31 ends in different /31s", "I06", lambda t: edit(t, I, lambda r: r["device"] == "dc01-sp01" and r["address"].endswith("/31"),
                                                               {"address": "10.16.1.200/31"})),
    ("M06 loopback reused on another router", "I07", lambda t: edit(t, I, lambda r: r["device"] == "b1002-br01" and r["interface"] == "lo",
                                                                    {"address": "10.104.0.17/32"})),
    ("M07 site block not derived from site-id", "I09", lambda t: edit(t, B, lambda r: r["site"] == "b1003" and r["vrf"] == "USER",
                                                                      {"prefix": "10.64.20.0/23"})),
    ("M08 VLAN outside its VRF range", "I10", lambda t: edit(t, V, lambda r: r["scope"] == "branch" and r["vlan"] == "20",
                                                             {"vrf": "USER", "name": "USER-ATM"})),
    ("M09 subnet inside the lab range", "I02", lambda t: edit(t, S, teller, {"prefix": "172.20.20.0/26", "parent": ""})),
    ("M10 routing device without loopback", "I07", lambda t: edit(t, I, lambda r: r["device"] == "dc01-hm01" and r["interface"] == "lo",
                                                                  delete=True)),
    ("M11 site summary missing", "I08", lambda t: edit(t, SM, lambda r: r["advertised_by"] == "b1001 routers" and r["vrf"] == "USER",
                                                       delete=True)),
    ("M12 L3 link left unaddressed", "I12", lambda t: edit(t, I, lambda r: r["link_id"] == "L0001", delete=True)),
    ("M13 prefix with host bits", "I01", lambda t: edit(t, S, teller, {"prefix": "10.64.2.129/26"})),
    ("M14 wrong usable-host count", "I05", lambda t: edit(t, S, teller, {"usable": "64"})),
]


def main() -> int:
    ok = bad = 0
    for label, expect, mutate in MUTATIONS:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for part in PARTS:
                shutil.copytree(REPO / part, root / part)
            if mutate:
                mutate(root)
            p = subprocess.run([sys.executable, "-I", str(VALIDATOR), "--repo", str(root)], capture_output=True, text=True)
        failed = set(re.findall(r"^FAIL  (\w+)", p.stdout, flags=re.M))
        if "Traceback" in p.stderr:
            failed.add("CRASH")
        good = (p.returncode == 0 and not failed) if expect is None else (p.returncode == 1 and expect in failed and "CRASH" not in failed)
        ok, bad = (ok + 1, bad) if good else (ok, bad + 1)
        print(f"{'PASS' if good else 'FAIL'}  {label:42s} expected {expect or 'no FAIL':7s} got {sorted(failed) or 'no FAIL'}")
    print(f"# mutation tests: {ok} PASS, {bad} FAIL")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
