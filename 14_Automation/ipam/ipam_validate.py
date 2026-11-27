#!/usr/bin/env python3
"""Validate the Phase 6 IP, VLAN and VRF plan (test T-23). Exit code 1 on any FAIL.

Rules I01-I12; scope-aware overlap detection (brief §10: "automated validation to identify
duplicate or overlapping prefixes"). Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import ipaddress as ip
import re
import sys
from collections import defaultdict
from pathlib import Path

N = ip.ip_network
A = ip.ip_address
INTERNAL = N("10.0.0.0/8")
LAB = N("172.16.0.0/12")
GUEST = N("192.168.0.0/16")
EXTERNAL = [N("198.51.100.0/24"), N("203.0.113.0/24"), N("192.0.2.0/24"), N("100.64.0.0/10")]
L3_LINKS = {"fabric", "core", "uplink-l3", "dist-l3", "metro", "dci", "dc-attach", "edge", "fw-ha", "isp", "transit",
            "wan-mpls", "wan-inet", "wan-lte", "partner", "branch-ha"}
NEEDS_LO = {"sp", "bl", "sl", "lf", "hm", "hi", "ha", "er", "pe", "df", "pf", "cs", "ds", "br", "ar", "r"}
VLAN_DIGIT = {"USER": 1, "ATM": 2, "CDE": 3, "IOT": 4, "GUEST": 6, "MGMT": 9}

passes: list[str] = []
fails: list[str] = []


def rule(rid, desc, problems):
    if problems:
        fails.append(f"FAIL  {rid} {desc}: " + "; ".join(map(str, problems[:6])) + (f" (+{len(problems) - 6} more)" if len(problems) > 6 else ""))
    else:
        passes.append(f"PASS  {rid} {desc}")


def load(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def net_ok(s: str):
    try:
        return N(s, strict=True)
    except ValueError:
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    a = ap.parse_args()
    d5, d6, d7 = a.repo / "05_IP_Addressing", a.repo / "06_VLAN_and_VRF", a.repo / "07_Physical_Topology" / "inventory"
    blocks, subs, ifs, summ = (load(d5 / f) for f in ("ip_blocks.csv", "subnets.csv", "interfaces.csv", "summaries.csv"))
    vrfs, vlans = load(d6 / "vrfs.csv"), load(d6 / "vlans.csv")
    devs = {r["name"]: r for r in load(d7 / "devices.csv")}
    sites = {r["site"]: r for r in load(d7 / "sites.csv")}
    links = load(d7 / "links.csv")

    # I01 every prefix is a valid network address (no host bits)
    p = [f"block {b['prefix']}" for b in blocks if not net_ok(b["prefix"])]
    p += [f"subnet {s['prefix']}" for s in subs if not net_ok(s["prefix"])]
    p += [f"summary {s['prefix']}" for s in summ if not net_ok(s["prefix"])]
    rule("I01", "every block, subnet and summary is a valid network (no host bits)", p)
    blocks = [b for b in blocks if net_ok(b["prefix"])]
    subs = [s for s in subs if net_ok(s["prefix"])]

    # I02 address-space policy
    p = []
    for s in subs:
        n, sc = N(s["prefix"]), s["scope"]
        if n.overlaps(LAB):
            p.append(f"{s['prefix']} overlaps the lab-reserved 172.16.0.0/12")
        if sc in ("routed", "dc-service", "transport", "oob") and not n.subnet_of(INTERNAL):
            p.append(f"{s['prefix']} ({sc}) outside 10.0.0.0/8")
        if sc == "local" and not n.subnet_of(GUEST):
            p.append(f"{s['prefix']} local scope outside 192.168.0.0/16")
        if sc == "external" and not any(n.subnet_of(e) for e in EXTERNAL):
            p.append(f"{s['prefix']} external but not documentation/RFC 6598 space")
    p += [f"block {b['prefix']} overlaps lab space" for b in blocks if b["scope"] != "lab" and N(b["prefix"]).overlaps(LAB)]
    rule("I02", "RFC 1918 plan in 10/8, guest in 192.168/16, externals in RFC 5737/6598, nothing in lab 172.16/12", p)

    # I03 hierarchy: every block/subnet lies inside its parent
    p = [f"{b['prefix']} not in {b['parent']}" for b in blocks if b["parent"] and not N(b["prefix"]).subnet_of(N(b["parent"]))]
    p += [f"{s['site']} {s['vlan_name']} {s['prefix']} not in {s['parent']}" for s in subs
          if s["parent"] and not N(s["prefix"]).subnet_of(N(s["parent"]))]
    rule("I03", "every block and subnet lies inside its parent block", p)

    # I04 overlaps (scope-aware): routed subnets never overlap; sibling blocks never overlap
    p = []
    routed = sorted([s for s in subs if s["scope"] in ("routed", "dc-service", "transport", "oob", "external")],
                    key=lambda s: (int(N(s["prefix"]).network_address), N(s["prefix"]).prefixlen))
    for x, y in zip(routed, routed[1:]):
        if N(x["prefix"]).overlaps(N(y["prefix"])):
            p.append(f"{x['site']} {x['vlan_name']} {x['prefix']} vs {y['site']} {y['vlan_name']} {y['prefix']}")
    by_level = defaultdict(list)
    for b in blocks:
        if b["level"] in ("region", "site") or (b["level"] == "function" and b["site"]):
            by_level[(b["level"], b["parent"])].append(N(b["prefix"]))
    for key, nets in by_level.items():
        nets.sort(key=lambda n: (int(n.network_address), n.prefixlen))
        for x, y in zip(nets, nets[1:]):
            if x.overlaps(y) and not (x.subnet_of(y) or y.subnet_of(x)):
                p.append(f"{key[0]} blocks {x} vs {y}")
            elif x == y:
                p.append(f"duplicate {key[0]} block {x}")
    rule("I04", "no duplicate or overlapping routed subnets or sibling blocks (guest reuse is local-scope only)", p)

    # I05 gateway, routers, broadcast, DHCP and static ranges
    p = []
    for s in subs:
        n = N(s["prefix"])
        if s["broadcast"] and A(s["broadcast"]) != n.broadcast_address:
            p.append(f"{s['site']} {s['vlan_name']} broadcast {s['broadcast']}")
        if int(s["usable"]) != n.num_addresses - 2 or s["mask"] != str(n.netmask) or s["network"] != str(n.network_address):
            p.append(f"{s['site']} {s['vlan_name']} usable/mask/network fields inconsistent with {n}")
        addrs = [x for x in ([s["gateway"]] + s["router_addrs"].split()) if x]
        for x in addrs:
            if A(x) not in n or A(x) in (n.network_address, n.broadcast_address):
                p.append(f"{s['site']} {s['vlan_name']} gateway/router {x} invalid")
        if len(set(addrs)) != len(addrs):
            p.append(f"{s['site']} {s['vlan_name']} duplicate gateway/router addresses")
        if s["dhcp"] == "yes":
            ds, de = A(s["dhcp_start"]), A(s["dhcp_end"])
            if not (ds in n and de in n and ds <= de) or de >= n.broadcast_address:
                p.append(f"{s['site']} {s['vlan_name']} DHCP range {ds}-{de}")
            if any(ds <= A(x) <= de for x in addrs):
                p.append(f"{s['site']} {s['vlan_name']} DHCP range includes gateway/router")
            if s["static_range"]:
                lo, hi = (A(x) for x in s["static_range"].split("-"))
                if not (hi < ds or lo > de):
                    p.append(f"{s['site']} {s['vlan_name']} DHCP overlaps static range")
    rule("I05", "gateways/routers valid and distinct; mask, network, broadcast and usable count correct; DHCP inside, clear of gateway and statics", p)

    # I06 point-to-point /31 pairs and duplicate interface addresses
    p = []
    by_link = defaultdict(list)
    for i in ifs:
        if i["link_id"] and i["address"].endswith("/31"):
            by_link[(i["link_id"], i["interface"].split(".")[-1] if "." in i["interface"] else "")].append(i)
    for k, pair in by_link.items():
        nets = {ip.ip_interface(i["address"]).network for i in pair}
        if len(pair) % 2 or len(nets) * 2 != len(pair):
            p.append(f"{k} addresses {[i['address'] for i in pair]}")
    seen = defaultdict(list)
    for i in ifs:
        addr = ip.ip_interface(i["address"]).ip
        seen[(i["vrf"], addr)].append(i["device"])
    for (vrf, addr), ds in seen.items():
        if len(ds) > 1:
            same_ip_dr = len(ds) == 2 and {x[:4] for x in ds} == {"dc01", "dc02"} and ds[0][5:] == ds[1][5:]
            local_guest = vrf == "GUEST"
            if not (same_ip_dr or local_guest):
                p.append(f"{addr} ({vrf}) on {ds}")
    rule("I06", "every /31 link has two ends in one /31; no duplicate addresses (except same-IP DR and local guest)", p)

    # I07 loopbacks for every routing device, unique
    lo = defaultdict(list)
    for i in ifs:
        if i["interface"] == "lo":
            lo[i["device"]].append(i["address"])
    p = [n for n, d in devs.items() if d["role"] in NEEDS_LO and not lo.get(n)]
    allv = [x for v in lo.values() for x in v]
    p += [f"duplicate loopback {x}" for x in set(allv) if allv.count(x) > 1]
    rule("I07", "every routing device has a unique /32 loopback", p)

    # I08 summaries: every routed subnet is covered by a summary advertised by its site, and each
    #     site summary is inside a region/hub summary of the same VRF; summaries of different VRFs never overlap
    p = []
    s_by_site = defaultdict(list)
    for s in summ:
        s_by_site[s["advertised_by"].split()[0].replace("-ar01", "")].append(s)
    for s in subs:
        if s["scope"] != "routed" or s["site"] in ("x-inet",):
            continue
        site_s = [N(x["prefix"]) for x in s_by_site.get(s["site"], []) if x["vrf"] == s["vrf"]]
        if not any(N(s["prefix"]).subnet_of(x) for x in site_s):
            p.append(f"{s['site']} {s['vlan_name']} {s['prefix']} not covered by a {s['site']} summary")
    hub = [s for s in summ if s["advertised_by"] == "WAN hubs"]
    for s in summ:
        if s["toward"] in ("WAN hubs", "ATM hubs"):
            if not any(N(s["prefix"]).subnet_of(N(h["prefix"])) and h["vrf"] == s["vrf"] for h in hub):
                p.append(f"{s['advertised_by']} {s['vrf']} {s['prefix']} outside every hub summary")
    tops = [s for s in summ if s["advertised_by"] == "WAN hubs" or s["toward"] != "WAN hubs"]
    for i, x in enumerate(tops):
        for y in tops[i + 1:]:
            if x["vrf"] != y["vrf"] and N(x["prefix"]).overlaps(N(y["prefix"])):
                p.append(f"{x['vrf']} {x['prefix']} overlaps {y['vrf']} {y['prefix']}")
    rule("I08", "summaries cover every routed subnet, nest site -> region, and never overlap across VRFs", p)

    # I09 DEC-020 consistency: site code -> slot -> prefix -> ASN
    p = []
    for code, st in sites.items():
        if st["site_type"].startswith("branch") or st["site_type"] == "atm-offsite":
            r, slot = int(code[1]), int(code[2:])
            limit = 1024 if st["site_type"].startswith("branch") else 4096
            if slot >= limit:
                p.append(f"{code} slot {slot} >= {limit}")
            if st["site_type"].startswith("branch"):
                want = N(f"{A(int(N('10.64.0.0/11').network_address) + (r - 1) * 2 ** 19 + slot * 512)}/23")
                got = [N(b["prefix"]) for b in blocks if b["site"] == code and b["vrf"] == "USER"]
                if got != [want]:
                    p.append(f"{code} USER block {got} != {want}")
            for n, d in devs.items():
                if d["site"] == code and d["role"] in ("br", "ar") and d["asn"] != str(4200000000 + int(code[1:])):
                    p.append(f"{n} ASN {d['asn']}")
    rule("I09", "site code, address slot and ASN agree (DEC-020); slots within capacity", p)

    # I10 VLAN / VRF / VNI conventions (DEC-024)
    p = []
    for v in vlans:
        vid = int(v["vlan"])
        if v["scope"] == "branch" and v["vrf"] in VLAN_DIGIT and vid // 10 != VLAN_DIGIT[v["vrf"]]:
            p.append(f"branch VLAN {vid} {v['name']} not in the {v['vrf']} range")
        if v["scope"] == "branch" and v["vrf"] and not v["name"].startswith(v["vrf"]):
            p.append(f"VLAN {vid} name {v['name']} does not start with {v['vrf']}")
        if v["scope"] == "dc" and int(v["l2vni"]) != 10000 + vid:
            p.append(f"DC VLAN {vid} L2VNI {v['l2vni']}")
        if v["scope"] == "hq-block" and 1000 <= vid < 1900 and not re.fullmatch(rf"HQ-AS{(vid - 1000) // 10:02d}-\w+", v["name"]):
            p.append(f"HQ VLAN {vid} {v['name']} does not match its access switch")
    ids = [(v["scope"], v["vlan"]) for v in vlans]
    p += [f"duplicate VLAN {k}" for k in set(ids) if ids.count(k) > 1]
    for v in vrfs:
        if v["l3vni"] and int(v["l3vni"]) != 50000 + int(v["id"]):
            p.append(f"VRF {v['vrf']} L3VNI {v['l3vni']}")
    rts = [v["rt"] for v in vrfs if v["rt"]]
    p += [f"duplicate RT {r}" for r in set(rts) if rts.count(r) > 1]
    rule("I10", "VLAN IDs/names follow the convention; L2VNI = 10000+VLAN; L3VNI = 50000+VRF id; unique RTs", p)

    # I11 every server/endpoint has an address inside a subnet, not a gateway/network/broadcast
    p = []
    gws = {(s["site"], A(x)) for s in subs for x in [s["gateway"]] + s["router_addrs"].split() if x}
    for n, d in devs.items():
        if d["role"] in ("sv", "jh", "ep"):
            mine = [i for i in ifs if i["device"] == n and not i["interface"].startswith(("lo", "oob"))]
            if not mine:
                p.append(f"{n} has no address")
                continue
            for i in mine:
                ifc = ip.ip_interface(i["address"])
                if ifc.ip in (ifc.network.network_address, ifc.network.broadcast_address):
                    p.append(f"{n} {ifc}")
                if any(g == ifc.ip for (_, g) in gws):
                    p.append(f"{n} uses a gateway address {ifc.ip}")
    rule("I11", "every server, jump host and endpoint has a valid host address (not network/broadcast/gateway)", p)

    # I12 every Layer 3 link has addresses on both ends
    have = {(i["link_id"], i["device"]) for i in ifs if i["link_id"]}
    p = [f"{L['link_id']} {L['type']} {L['a']}-{L['b']}" for L in links
         if L["type"] in L3_LINKS and not ((L["link_id"], L["a"]) in have and (L["link_id"], L["b"]) in have)]
    rule("I12", "every Layer 3 link in links.csv is addressed at both ends", p)

    print(f"# IP plan validation (T-23): {len(blocks)} blocks, {len(subs)} subnets, {len(ifs)} interface addresses, "
          f"{len(summ)} summaries, {len(vlans)} VLANs, {len(vrfs)} VRFs")
    for line in passes + fails:
        print(line)
    print(f"# result: {len(passes)} PASS, {len(fails)} FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
