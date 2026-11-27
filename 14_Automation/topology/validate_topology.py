#!/usr/bin/env python3
"""Validate the Phase 5 source of truth and the generated topology diagrams.

Rules (R = data, D = diagrams). Exit code 1 on any FAIL. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

NAME = re.compile(r"^(?:(hq\d{2}|dc\d{2}|b[1-4]\d{3}|a[1-4]\d{5})-(cs|ds|as|sp|bl|sl|lf|hm|hi|ha|er|pf|df|pe|ob|br|sw|ar|sv|jh|ep)\d{2}"
                  r"|x-(mpls|inet|lte|ispa|ispb|ebc|card|swnet|svcp)-(r|ep)\d{2})$")
REQUIRED_SITES = {"hq": 1, "dc": 2, "branch-large": 1, "branch-standard": 1, "branch-small": 1, "atm-offsite": 1}
NET_ROLES = {"cs", "ds", "as", "sp", "bl", "sl", "lf", "hm", "hi", "ha", "er", "pf", "df", "pe"}
LEAVES = {"bl", "sl", "lf"}
WAN = {"wan-mpls", "wan-inet", "wan-lte"}
FRR_MIB = 21          # measured per FRR node (Phase 2, V-09)
LAB_BUDGET_MIB = 10 * 1024   # TR-LAB-01

fails: list[str] = []
passes: list[str] = []


def rule(rid: str, desc: str, problems: list[str]) -> None:
    if problems:
        fails.append(f"FAIL  {rid} {desc}: " + "; ".join(problems[:8]) + (f" (+{len(problems) - 8} more)" if len(problems) > 8 else ""))
    else:
        passes.append(f"PASS  {rid} {desc}")


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    a = ap.parse_args()
    inv = a.repo / "07_Physical_Topology" / "inventory"
    sites = {r["site"]: r for r in load(inv / "sites.csv")}
    devs = {r["name"]: r for r in load(inv / "devices.csv")}
    links = load(inv / "links.csv")
    adjs = load(a.repo / "08_Logical_Topology" / "adjacencies.csv")
    # Dangling references are reported by R03 and set aside, so later rules never crash on them.
    links_all = links
    links = [L for L in links_all if L["a"] in devs and L["b"] in devs]
    adjs_all = adjs
    adjs = [A for A in adjs_all if A["a"] in devs and A["b"] in devs]
    role = {n: d["role"] for n, d in devs.items()}
    site = {n: d["site"] for n, d in devs.items()}
    nbrs: dict[str, list[tuple[str, dict]]] = defaultdict(list)
    for L in links:
        nbrs[L["a"]].append((L["b"], L))
        nbrs[L["b"]].append((L["a"], L))

    # R01 naming
    p = []
    for n, d in devs.items():
        m = NAME.match(n)
        if not m:
            p.append(f"{n} does not match the convention")
            continue
        if n.rsplit("-", 1)[0] != d["site"]:
            p.append(f"{n} site column {d['site']}")
        r = m.group(2) or m.group(4)
        if r != d["role"]:
            p.append(f"{n} role column {d['role']} vs name {r}")
    rule("R01", "device names follow DEC-020 and match site/role columns", p)

    # R02 uniqueness and contiguous ports
    used = Counter((L["a"], L["a_port"]) for L in links_all) + Counter((L["b"], L["b_port"]) for L in links_all)
    p = [f"{d}:{pt} used {c}x" for (d, pt), c in used.items() if c > 1]
    ports = defaultdict(set)
    for (d, pt) in used:
        ports[d].add(int(pt[3:]))
    p += [f"{d} ports not contiguous" for d, s in ports.items() if s != set(range(1, len(s) + 1))]
    rule("R02", "every port used once; ports contiguous eth1..N", p)

    # R03 endpoints exist, no self links, known types, ports named ethN
    types = {"fabric", "core", "uplink-l3", "dist-l3", "access-uplink", "dc-attach", "fw-ha", "edge", "server", "oob",
             "lan", "lan-uplink", "branch-ha", "isp", "partner", "metro", "dci", "transit"} | WAN
    p = [f"{A['adj_id']} unknown {A[e]}" for A in adjs_all for e in ("a", "b") if A[e] not in devs]
    for L in links_all:
        for e in ("a", "b"):
            if L[e] not in devs:
                p.append(f"{L['link_id']} unknown {L[e]}")
            if not re.fullmatch(r"eth\d+", L[f"{e}_port"]):
                p.append(f"{L['link_id']} bad port {L[f'{e}_port']}")
        if L["a"] == L["b"]:
            p.append(f"{L['link_id']} self link")
        if L["type"] not in types:
            p.append(f"{L['link_id']} type {L['type']}")
    rule("R03", "links and adjacencies reference real devices; valid link types and port names", p)

    # R04 required site types (TR-GEN-04)
    have = Counter(s["site_type"] for s in sites.values())
    rule("R04", "every HLD site type is represented (TR-GEN-04)",
         [f"{t}: {have[t]} < {c}" for t, c in REQUIRED_SITES.items() if have[t] < c])

    # R05 leaf/spine fabric shape
    p = []
    for n, r in role.items():
        if r in LEAVES:
            sp = {m for m, L in nbrs[n] if L["type"] == "fabric" and role[m] == "sp" and site[m] == site[n]}
            if len(sp) != 2:
                p.append(f"{n} to {len(sp)} spines")
        if r == "sp":
            bad = [m for m, L in nbrs[n] if L["type"] != "oob" and role[m] not in LEAVES]
            if bad:
                p.append(f"{n} links to non-leaf {bad}")
    rule("R05", "every leaf has exactly 2 spines; spines connect only to leaves", p)

    # R06 dual-homed servers
    p = []
    for n, r in role.items():
        if r in ("sv", "jh"):
            lf = {m for m, L in nbrs[n] if role[m] == "lf"}
            if len(lf) < 2:
                p.append(f"{n} on {len(lf)} leaf")
    rule("R06", "every server and jump host is dual-homed to two leaves", p)

    # R07 access switches: two bundles to two distribution switches, >= 2 members each
    p = []
    for n, r in role.items():
        if r == "as":
            per = Counter(m for m, L in nbrs[n] if L["type"] == "access-uplink" and role[m] == "ds")
            if len(per) != 2 or min(per.values()) < 2:
                p.append(f"{n} uplinks {dict(per)}")
    rule("R07", "access switches dual-homed with LACP bundles (>= 2 members) to 2 distribution switches", p)

    # R08 WAN diversity at every branch / ATM site; large branch: one transport per router
    p = []
    for code, s in sites.items():
        if s["site_type"].startswith("branch") or s["site_type"] == "atm-offsite":
            wl = [(L["type"], m) for n in devs if site[n] == code for m, L in nbrs[n] if L["type"] in WAN]
            if len({t for t, _ in wl}) < 2 or len({m for _, m in wl}) < 2:
                p.append(f"{code} transports {wl}")
            if s["site_type"] == "branch-large":
                rts = [n for n in devs if site[n] == code and role[n] == "br"]
                per = {r: [L["type"] for _, L in nbrs[r] if L["type"] in WAN] for r in rts}
                if len(rts) != 2 or any(len(v) != 1 for v in per.values()) or len({v[0] for v in per.values()}) != 2:
                    p.append(f"{code} router transports {per}")
    rule("R08", "every branch/ATM site has 2 different transports on 2 different providers", p)

    # R09 ISP diversity per DC
    p = []
    for code, s in sites.items():
        if s["site_type"] == "dc":
            isp = {(n, m) for n in devs if site[n] == code and role[n] == "er" for m, L in nbrs[n] if L["type"] == "isp"}
            if len({n for n, _ in isp}) < 2 or len({m for _, m in isp}) < 2:
                p.append(f"{code} {sorted(isp)}")
    rule("R09", "every DC reaches 2 ISPs through 2 edge routers", p)

    # R10 OOB coverage for HQ/DC network devices
    p = [n for n, r in role.items() if r in NET_ROLES and sites[site[n]]["site_type"] in ("hq", "dc")
         and not any(L["type"] == "oob" for _, L in nbrs[n])]
    rule("R10", "every HQ/DC network device has an out-of-band link (TR-OPS-04)", p)

    # R11 firewall HA
    p = [n for n, r in role.items() if r in ("pf", "df")
         and not any(L["type"] == "fw-ha" and role[m] == r for m, L in nbrs[n])]
    rule("R11", "every firewall has an HA link to its peer", p)

    # R12 DCI and R13 metro
    dci = [L for L in links if L["type"] == "dci"]
    rule("R12", "DCI uses >= 2 links on distinct border leaves at each end",
         [] if len(dci) >= 2 and len({L["a"] for L in dci}) >= 2 and len({L["b"] for L in dci}) >= 2 else [f"{len(dci)} DCI links"])
    met = [L for L in links if L["type"] == "metro"]
    rule("R13", "HQ has metro links to both DCs from different core switches",
         [] if {site[L["b"]] for L in met} == {"dc01", "dc02"} and len({L["a"] for L in met}) == 2 else [str([(L["a"], L["b"]) for L in met])])

    # R14 hubs dual-attached
    p = []
    for n, r in role.items():
        if r in ("hm", "hi", "ha"):
            bl = {m for m, L in nbrs[n] if role[m] == "bl"}
            if len(bl) != 2:
                p.append(f"{n} on {len(bl)} border leaves")
    for code, s in sites.items():
        if s["site_type"] == "dc":
            have_r = {role[n] for n in devs if site[n] == code}
            p += [f"{code} lacks {r}" for r in ("hm", "hi", "ha") if r not in have_r]
    rule("R14", "every DC has MPLS, Internet and ATM hubs, each on 2 border leaves", p)

    # R15 no switch-to-switch links that would form Layer 2 loops
    p = [L["link_id"] for L in links if role[L["a"]] == role[L["b"]] and role[L["a"]] in ("as", "sw")]
    rule("R15", "no access-to-access or branch switch-to-switch links (loop-free L2)", p)

    # R16 overlay: every branch/ATM router has a tunnel to both DCs on every transport it has
    p = []
    tun = defaultdict(set)
    for A in adjs:
        if A["type"] == "ipsec+ebgp+evpn":
            tun[A["a"]].add((A["via"], site[A["b"]]))
    for n, r in role.items():
        if r in ("br", "ar"):
            for _, L in nbrs[n]:
                if L["type"] in WAN:
                    want = {(f"{L['type'][4:]} transport", "dc01"), (f"{L['type'][4:]} transport", "dc02")}
                    if not want <= tun[n]:
                        p.append(f"{n} {L['type']} missing {want - tun[n]}")
    rule("R16", "every WAN transport of every branch/ATM router has tunnels to both DCs", p)

    # R17 BGP sanity: ASN present; eBGP joins different ASNs; iBGP joins equal ASNs
    p = []
    for A in adjs:
        t = A["type"]
        if "bgp" not in t:
            continue
        x, y = devs[A["a"]]["asn"], devs[A["b"]]["asn"]
        if not x or not y:
            p.append(f"{A['adj_id']} {A['a']}/{A['b']} missing ASN")
        elif "ebgp" in t and x == y:
            p.append(f"{A['adj_id']} eBGP inside AS {x}")
        elif t.startswith("ibgp") and x != y:
            p.append(f"{A['adj_id']} iBGP across {x}/{y}")
    rule("R17", "every BGP adjacency has ASNs; eBGP between different, iBGP within the same AS", p)

    # R18 lab sizing (TR-LAB-01)
    p, sizing = [], []
    for lab in [f"LAB{i}" for i in range(1, 7)]:
        nodes = [n for n, d in devs.items() if lab in d["labs"].split(";")]
        mib = len(nodes) * FRR_MIB
        sizing.append(f"      {lab}: {len(nodes):3d} nodes  ~{mib} MiB (at {FRR_MIB} MiB/node)")
        if not nodes:
            p.append(f"{lab} empty")
        if mib > LAB_BUDGET_MIB:
            p.append(f"{lab} {mib} MiB > budget")
    rule("R18", "every lab has nodes and fits the 10 GB WSL budget (TR-LAB-01)", p)

    # D: diagrams
    dfiles = sorted((a.repo / "07_Physical_Topology" / "diagrams").glob("PHY-*.drawio")) + \
        sorted((a.repo / "08_Logical_Topology" / "diagrams").glob("LOG-*.drawio"))
    pd1, pd2, pd3 = [], [], []
    link_pairs = {frozenset((L["a"], L["b"])) for L in links if L["type"] != "oob"}
    adj_pairs = {frozenset((A["a"], A["b"])) for A in adjs}
    for f in dfiles:
        root = ET.parse(f).getroot()
        cells = root.iter("mxCell")
        vid, edges = {}, []
        for c in cells:
            cid = c.get("id", "")
            if cid.startswith("dev-"):
                n = cid[4:]
                vid[cid] = n
                if n not in devs:
                    pd1.append(f"{f.name}: {n} not in inventory")
                elif n not in (c.get("value") or ""):
                    pd1.append(f"{f.name}: label of {n} lacks its name")
            if c.get("edge") == "1":
                edges.append((c.get("source"), c.get("target")))
        drawn = set(vid.values())
        epairs = {frozenset((vid[s], vid[t])) for s, t in edges if s in vid and t in vid}
        if f.name.startswith("PHY-"):
            code = f.stem[4:]
            missing = [n for n in devs if site[n] == code and n not in drawn]
            if missing:
                pd2.append(f"{f.name}: missing {missing}")
            want = {pr for pr in link_pairs if pr <= drawn and any(site[x] == code for x in pr)}
            if epairs != want:
                pd3.append(f"{f.name}: extra {sorted(map(sorted, epairs - want))[:3]} missing {sorted(map(sorted, want - epairs))[:3]}")
        else:
            extra = epairs - adj_pairs
            if extra:
                pd3.append(f"{f.name}: edges not in adjacencies.csv {sorted(map(sorted, extra))[:3]}")
    if dfiles:
        rule("D01", f"every device drawn exists in the inventory and is labelled ({len(dfiles)} diagrams)", pd1)
        rule("D02", "every physical site diagram shows every device of its site", pd2)
        rule("D03", "diagram edges equal the links (physical) / are real adjacencies (logical)", pd3)

    print(f"# topology validation: {len(sites)} sites, {len(devs)} devices, {len(links)} links, {len(adjs)} adjacencies")
    for line in passes + fails:
        print(line)
    print("# lab sizing"); print("\n".join(sizing))
    print(f"# result: {len(passes)} PASS, {len(fails)} FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
