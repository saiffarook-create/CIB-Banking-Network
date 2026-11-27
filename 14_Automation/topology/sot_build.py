#!/usr/bin/env python3
"""Phase 5 source of truth: build the reference-design topology from site templates.

Writes (repo-relative):
  07_Physical_Topology/inventory/sites.csv
  07_Physical_Topology/inventory/devices.csv
  07_Physical_Topology/inventory/links.csv
  08_Logical_Topology/adjacencies.csv
and prints the capacity figures derived from DEC-009.

Ports are allocated deterministically (eth1, eth2, ... in template order), so the same
templates always produce the same cabling. Interface names are the emulation names
(containerlab ethN); Packet Tracer port mapping is documented per lab in Phase 7.
Everything here is a fictional reference design (BR-01). Standard library only.
"""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

FRR = "FRR 10.7.1 (quay.io/frrouting/frr:10.7.1)"
PT = "Cisco Packet Tracer 9.0.0.810"
HOST = "Linux host (FRR 10.7.1 image, as in PF-01)"
NFT = "Linux nftables on FRR 10.7.1 image (NGFW features DOC)"

# role: description, production hardware class [A], lab platform, expected validation level
ROLES = {
    "cs": ("Core switch (L3, HQ border)", "L3 core switch, 100G", f"{FRR}; {PT}", "EMU/SIM"),
    "ds": ("Distribution switch (L3 boundary, FHRP)", "L3 distribution switch, 40/100G", f"{FRR}; {PT}", "EMU/SIM"),
    "as": ("Access switch (L2, 802.1X)", "PoE access switch, 48x1G + 4x10G", f"{PT}; Linux bridge", "SIM/EMU"),
    "sp": ("DC spine", "Fabric switch, 32x100G", FRR, "EMU"),
    "bl": ("DC border leaf", "Leaf, 48x25G + 8x100G", FRR, "EMU"),
    "sl": ("DC service leaf (firewall attachment)", "Leaf, 48x25G + 8x100G", FRR, "EMU"),
    "lf": ("DC server leaf", "Leaf, 48x25G + 8x100G", FRR, "EMU"),
    "hm": ("WAN hub, MPLS transport", "WAN aggregation router, IPsec offload", FRR, "EMU"),
    "hi": ("WAN hub, Internet transport (branches)", "WAN aggregation router, IPsec offload", FRR, "EMU"),
    "ha": ("WAN hub, off-site ATMs (DEC-022)", "WAN aggregation router, IPsec offload", FRR, "EMU"),
    "er": ("Internet edge router", "Edge router, Internet BGP tables", FRR, "EMU"),
    "pf": ("Perimeter firewall (HA pair)", "NGFW appliance", NFT, "EMU/DOC"),
    "df": ("DC firewall cluster node (inter-VRF)", "NGFW appliance", NFT, "EMU/DOC"),
    "pe": ("Partner edge router (NAT)", "Router with NAT", FRR, "EMU"),
    "ob": ("OOB switch + console server", "1G management switch, console server", "containerlab management network", "DOC"),
    "br": ("Branch router (WAN, IPsec, zone firewall)", "Branch services router", FRR, "EMU"),
    "sw": ("Branch access switch (2-member stack)", "PoE access switch stack", f"{PT}; Linux bridge", "SIM/EMU"),
    "ar": ("Off-site ATM router", "Industrial LTE/broadband router", FRR, "EMU"),
    "sv": ("Server / service endpoint", "Server, dual 25G", HOST, "EMU"),
    "jh": ("Jump host (MFA)", "Hardened jump server", HOST, "EMU"),
    "ep": ("Endpoint (test client)", "Endpoint", HOST, "EMU"),
    "r": ("External network (emulated)", "Third-party network", FRR, "EMU"),
}

# link type: default speed [A]
LTYPES = {
    "fabric": "100G", "core": "100G", "uplink-l3": "40G", "dist-l3": "40G", "access-uplink": "10G",
    "dc-attach": "25G", "fw-ha": "10G", "edge": "10G", "server": "25G", "oob": "1G", "lan": "1G",
    "lan-uplink": "10G", "branch-ha": "1G", "wan-mpls": "", "wan-inet": "", "wan-lte": "",
    "isp": "10G", "partner": "1G", "metro": "10G", "dci": "100G", "transit": "100G",
}
BRANCH_VRFS = "USER, ATM, CDE, IOT, MGMT"
HQ_VRFS = "USER, IOT, MGMT"


class SoT:
    def __init__(self) -> None:
        self.sites: dict[str, dict] = {}
        self.devices: dict[str, dict] = {}
        self.links: list[dict] = []
        self.port: dict[str, int] = defaultdict(int)

    def site(self, code: str, stype: str, region: str = "", site_id: str = "", desc: str = "") -> None:
        self.sites[code] = dict(site=code, site_type=stype, region=region, site_id=site_id, description=desc)

    def dev(self, name: str, role: str, labs: str, asn: str = "", note: str = "") -> None:
        site = name.rsplit("-", 1)[0]
        desc, hw, plat, lvl = ROLES[role]
        self.devices[name] = dict(name=name, site=site, site_type=self.sites[site]["site_type"], role=role,
                                  role_desc=desc, hw_class=hw, lab_platform=plat, level=lvl, asn=asn,
                                  labs=labs, note=note)

    def link(self, a: str, b: str, ltype: str, speed: str = "", bundle: str = "", note: str = "") -> None:
        for n in (a, b):
            if n not in self.devices:
                raise SystemExit(f"link {a} - {b}: unknown device {n}")
        self.port[a] += 1
        self.port[b] += 1
        self.links.append(dict(link_id=f"L{len(self.links) + 1:04d}", a=a, a_port=f"eth{self.port[a]}",
                               b=b, b_port=f"eth{self.port[b]}", type=ltype, speed=speed or LTYPES[ltype],
                               bundle=bundle, note=note))


def externals(s: SoT) -> None:
    for org, desc, asn, labs in [
        ("mpls", "MPLS carrier (provider core)", 64499, "LAB2;LAB6"),
        ("inet", "Internet / broadband providers", 64500, "LAB2;LAB3;LAB6"),
        ("lte", "LTE/5G operator", 64501, "LAB2;LAB3;LAB6"),
        ("ispa", "ISP A (DC transit)", 64497, "LAB2;LAB6"),
        ("ispb", "ISP B (DC transit)", 64498, "LAB2;LAB6"),
        ("ebc", "EBC national payment rails", 64502, "LAB5;LAB6"),
        ("card", "Card network", 64503, "LAB5;LAB6"),
        ("swnet", "SWIFT network", 64504, "LAB5;LAB6"),
        ("svcp", "Service provider", 64505, "LAB5;LAB6"),
    ]:
        s.site(f"x-{org}", "external", desc=desc)
        s.dev(f"x-{org}-r01", "r", labs, asn=str(asn), note=desc)
    s.dev("x-inet-ep01", "ep", "LAB3;LAB6", note="Internet test host (guest and digital-channel tests)")
    for o in ("ispa", "ispb", "lte"):
        s.link(f"x-{o}-r01", "x-inet-r01", "transit")
    s.link("x-inet-ep01", "x-inet-r01", "lan")


def hq(s: SoT) -> None:
    s.site("hq01", "hq", region="1", site_id="1", desc="Head office campus (one representative distribution block)")
    lab = "LAB1;LAB6"
    for n in ("cs01", "cs02"):
        s.dev(f"hq01-{n}", "cs", lab, asn="65300")
    for n in ("ds01", "ds02", "as01", "as02"):
        s.dev(f"hq01-{n}", n[:2], lab)
    s.dev("hq01-ob01", "ob", "")
    s.dev("hq01-ep01", "ep", lab, note="Staff PC (USER)")
    s.dev("hq01-ep02", "ep", lab, note="IP camera (IOT)")
    s.dev("hq01-ep03", "ep", lab, note="NOC/SOC console (MGMT)")
    s.link("hq01-cs01", "hq01-cs02", "core")
    for d in ("ds01", "ds02"):
        for c in ("cs01", "cs02"):
            s.link(f"hq01-{d}", f"hq01-{c}", "uplink-l3")
    s.link("hq01-ds01", "hq01-ds02", "dist-l3", note="L3 interconnect: keeps the access 'V' loop-free")
    for a in ("as01", "as02"):
        for d in ("ds01", "ds02"):
            for _ in (1, 2):
                s.link(f"hq01-{a}", f"hq01-{d}", "access-uplink", bundle=f"{a}-{d}", note="LACP member")
    s.link("hq01-ep01", "hq01-as01", "lan")
    s.link("hq01-ep02", "hq01-as02", "lan")
    s.link("hq01-ep03", "hq01-as02", "lan")
    for d in ("cs01", "cs02", "ds01", "ds02", "as01", "as02"):
        s.link("hq01-ob01", f"hq01-{d}", "oob")


def dc(s: SoT, n: int) -> None:
    site = f"dc0{n}"
    base = 65010 + 100 * n                      # 65110 (PDC) / 65210 (DRDC), DEC-016
    s.site(site, "dc", region="1", site_id=str(n + 1),
           desc="Primary data centre (PDC)" if n == 1 else "DR data centre (DRDC)")
    fab = "LAB4;LAB6"
    for d, role, asn in [("sp01", "sp", base), ("sp02", "sp", base), ("bl01", "bl", base + 1), ("bl02", "bl", base + 1),
                         ("sl01", "sl", base + 2), ("sl02", "sl", base + 2), ("lf01", "lf", base + 3), ("lf02", "lf", base + 3)]:
        s.dev(f"{site}-{d}", role, fab, asn=str(asn))
    for d in ("hm01", "hi01", "ha01"):
        s.dev(f"{site}-{d}", d[:2], "LAB2;LAB6", asn="65000", note="preferred" if n == 1 else "standby")
    for d in ("er01", "er02"):
        s.dev(f"{site}-{d}", "er", "LAB2;LAB5;LAB6", asn="64496")
    for d, asn in (("df01", base + 5), ("df02", base + 5), ("pf01", base + 6), ("pf02", base + 6)):
        s.dev(f"{site}-{d}", d[:2], "LAB5;LAB6", asn=str(asn))
    s.dev(f"{site}-pe01", "pe", "LAB5;LAB6", asn=str(base + 4))
    s.dev(f"{site}-ob01", "ob", "")
    servers = [("sv01", "PROD application server", "LAB4;LAB6"), ("sv02", "ATM host (ATM)", "LAB3;LAB4;LAB6"),
               ("sv03", "Card system (CDE)", "LAB5;LAB6"), ("sv04", "SWIFT messaging interface (SWIFT)", "LAB5;LAB6"),
               ("sv05", "MGMT services: AAA, NTP, syslog/SIEM, NMS, backup", "LAB5;LAB6"),
               ("sv06", "DMZ web front end (DMZ)", "LAB5;LAB6"), ("jh01", "SWIFT operator jump server", "LAB5;LAB6"),
               ("jh02", "SWIFT administrator jump server", "LAB5;LAB6"), ("jh03", "Network admin jump host (MGMT)", "LAB5;LAB6")]
    for d, note, labs in servers:
        s.dev(f"{site}-{d}", d[:2], labs, note=note)
    p = lambda d: f"{site}-{d}"  # noqa: E731
    for leaf in ("bl01", "bl02", "sl01", "sl02", "lf01", "lf02"):
        for sp in ("sp01", "sp02"):
            s.link(p(leaf), p(sp), "fabric")
    for h in ("hm01", "hi01", "ha01"):
        for b in ("bl01", "bl02"):
            s.link(p(h), p(b), "dc-attach")
    s.link(p("er01"), p("er02"), "edge", note="iBGP")
    for e in ("er01", "er02"):
        for f in ("pf01", "pf02"):
            s.link(p(e), p(f), "edge")
    s.link(p("pf01"), p("pf02"), "fw-ha")
    for f in ("pf01", "pf02"):
        for b in ("bl01", "bl02"):
            s.link(p(f), p(b), "dc-attach")
    for b in ("bl01", "bl02"):
        s.link(p("pe01"), p(b), "dc-attach")
    for f in ("df01", "df02"):
        for l in ("sl01", "sl02"):
            s.link(p(f), p(l), "dc-attach")
    s.link(p("df01"), p("df02"), "fw-ha")
    for d, _, _ in servers:
        for l in ("lf01", "lf02"):
            s.link(p(d), p(l), "server")
    # external circuits (ISP diversity: the two DCs cross-connect the hub Internet circuits)
    s.link(p("er01"), "x-ispa-r01", "isp")
    s.link(p("er02"), "x-ispb-r01", "isp")
    s.link(p("hm01"), "x-mpls-r01", "wan-mpls", "10G")
    s.link(p("hi01"), "x-ispa-r01" if n == 1 else "x-ispb-r01", "wan-inet", "10G")
    s.link(p("ha01"), "x-ispb-r01" if n == 1 else "x-ispa-r01", "wan-inet", "10G")
    for org in ("ebc", "card", "swnet", "svcp"):
        s.link(p("pe01"), f"x-{org}-r01", "partner")
    for d in ("sp01", "sp02", "bl01", "bl02", "sl01", "sl02", "lf01", "lf02", "hm01", "hi01", "ha01",
              "er01", "er02", "pf01", "pf02", "df01", "df02", "pe01"):
        s.link(p("ob01"), p(d), "oob")


def branch(s: SoT, code: str, tier: str, labs: str) -> None:
    site_id = int(code[1:])
    asn = str(4200000000 + site_id)
    s.site(code, f"branch-{tier}", region=code[1], site_id=str(site_id), desc=f"{tier.capitalize()} branch (representative)")
    p = lambda d: f"{code}-{d}"  # noqa: E731
    if tier == "large":
        s.dev(p("br01"), "br", labs, asn=asn, note="MPLS transport")
        s.dev(p("br02"), "br", labs, asn=asn, note="Internet transport")
        s.dev(p("sw01"), "sw", labs)
        eps = [("ep01", "Teller PC (USER)"), ("ep02", "Staff PC (USER)"), ("ep03", "ATM (ATM)"),
               ("ep04", "Payment terminal (CDE)"), ("ep05", "CCTV camera (IOT)"), ("ep06", "Guest Wi-Fi client (GUEST)")]
        for d, note in eps:
            s.dev(p(d), "ep", labs, note=note)
        s.link(p("br01"), p("br02"), "branch-ha", note="iBGP + FHRP")
        s.link(p("sw01"), p("br01"), "lan-uplink")
        s.link(p("sw01"), p("br02"), "lan-uplink")
        for d, _ in eps:
            s.link(p(d), p("sw01"), "lan")
        s.link(p("br01"), "x-mpls-r01", "wan-mpls", "100M")
        s.link(p("br02"), "x-inet-r01", "wan-inet", "200M", note="DIA")
    elif tier == "standard":
        s.dev(p("br01"), "br", labs, asn=asn)
        s.dev(p("sw01"), "sw", labs)
        eps = [("ep01", "Teller PC (USER)"), ("ep02", "ATM (ATM)")]
        for d, note in eps:
            s.dev(p(d), "ep", labs, note=note)
        s.link(p("sw01"), p("br01"), "lan-uplink")
        for d, _ in eps:
            s.link(p(d), p("sw01"), "lan")
        s.link(p("br01"), "x-mpls-r01", "wan-mpls", "50M")
        s.link(p("br01"), "x-inet-r01", "wan-inet", "100M", note="broadband")
    else:  # small
        s.dev(p("br01"), "br", labs, asn=asn, note="integrated switch ports")
        eps = [("ep01", "Teller PC (USER)"), ("ep02", "CCTV camera (IOT)")]
        for d, note in eps:
            s.dev(p(d), "ep", labs, note=note)
        for d, _ in eps:
            s.link(p(d), p("br01"), "lan")
        s.link(p("br01"), "x-inet-r01", "wan-inet", "100M", note="broadband")
        s.link(p("br01"), "x-lte-r01", "wan-lte", "50M")


def atm(s: SoT, code: str) -> None:
    site_id = int(code[1:])
    s.site(code, "atm-offsite", region=code[1], site_id=str(site_id), desc="Off-site ATM (representative)")
    s.dev(f"{code}-ar01", "ar", "LAB3;LAB6", asn=str(4200000000 + site_id))
    s.dev(f"{code}-ep01", "ep", "LAB3;LAB6", note="ATM (ATM)")
    s.link(f"{code}-ep01", f"{code}-ar01", "lan")
    s.link(f"{code}-ar01", "x-lte-r01", "wan-lte", "20M")
    s.link(f"{code}-ar01", "x-inet-r01", "wan-inet", "50M", note="broadband, second operator")


def adjacencies(s: SoT) -> list[dict]:
    rows: list[dict] = []

    def add(a, b, typ, via="", vrfs="", note=""):
        rows.append(dict(adj_id=f"A{len(rows) + 1:04d}", a=a, b=b, type=typ, via=via, vrfs=vrfs, note=note))

    role = lambda n: s.devices[n]["role"]  # noqa: E731
    for L in s.links:
        a, b, t = L["a"], L["b"], L["type"]
        ra, rb = role(a), role(b)
        if t == "fabric":
            add(a, b, "ebgp+evpn", "fabric underlay", "all DC VRFs (L3VNI)", "BFD 300 ms x 3")
        elif t in ("core", "uplink-l3"):
            add(a, b, "ospf", "area 0", HQ_VRFS, "one OSPF instance per VRF (VRF-lite)")
        elif t == "dist-l3":
            add(a, b, "ospf", "area 1 (block 1, totally stubby)", HQ_VRFS)
        elif t == "metro":
            add(a, b, "ebgp", "metro (encrypted)", HQ_VRFS, "HQ as super-branch")
        elif t == "dci":
            add(a, b, "ebgp+evpn", "DCI (encrypted, type-5 only)", "all DC VRFs", "no L2 stretch")
        elif t == "dc-attach":
            if {ra, rb} & {"hm", "hi", "ha"}:
                add(a, b, "ebgp", "hub to border leaf", BRANCH_VRFS)
            elif "pe" in (ra, rb):
                add(a, b, "ebgp", "partner edge to border leaf", "PARTNER")
            elif "pf" in (ra, rb):
                add(a, b, "ebgp", "perimeter firewall to border leaf", "DMZ")
            else:
                add(a, b, "ebgp", "DC firewall to service leaf", "all internal VRFs", "inter-VRF via firewall")
        elif t == "edge":
            add(a, b, "ibgp" if ra == rb == "er" else "static", "Internet edge", "INET/DMZ")
        elif t == "fw-ha":
            add(a, b, "fw-ha", "state synchronisation")
        elif t == "isp":
            add(a, b, "ebgp", "ISP transit", "INET")
        elif t == "transit":
            add(a, b, "ebgp", "Internet core", "INET")
        elif t == "partner":
            add(a, b, "ebgp", "partner circuit", "PARTNER", "static where the partner has no BGP")
        elif t == "branch-ha":
            add(a, b, "ibgp+fhrp", "branch router pair", BRANCH_VRFS)
        elif t in ("wan-mpls", "wan-inet", "wan-lte"):
            add(a, b, "ebgp" if t == "wan-mpls" else "static-default", "transport underlay", "front-door (INET)")
    add("hq01-ds01", "hq01-ds02", "fhrp", "via access switches", HQ_VRFS, "active gateway aligned with STP root")
    hubs = [f"dc0{n}-{h}" for n in (1, 2) for h in ("hm01", "hi01", "ha01")]
    for i, h1 in enumerate(hubs):
        for h2 in hubs[i + 1:]:
            add(h1, h2, "ibgp", "AS 65000 over fabric/DCI", BRANCH_VRFS)
    # overlay: one IPsec tunnel per transport per DC; EVPN type-5 inside; BFD
    for L in s.links:
        if L["type"] not in ("wan-mpls", "wan-inet", "wan-lte"):
            continue
        r = L["a"] if role(L["a"]) in ("br", "ar") else L["b"] if role(L["b"]) in ("br", "ar") else None
        if r is None:
            continue
        transport = L["type"][4:]
        hub = "ha01" if role(r) == "ar" else ("hm01" if transport == "mpls" else "hi01")
        vrfs = "ATM, MGMT" if role(r) == "ar" else BRANCH_VRFS
        for n in (1, 2):
            add(r, f"dc0{n}-{hub}", "ipsec+ebgp+evpn", f"{transport} transport", vrfs,
                f"BFD; {'preferred (PDC)' if n == 1 else 'standby (DRDC)'}")
    return rows


def capacity() -> list[str]:
    """Tunnels per hub at DEC-009 design capacity (each tunnel = one eBGP + BFD session)."""
    large, standard, small, atms = 40, 250, 110, 1200
    hm = large + standard                      # MPLS transport of large and standard branches
    hi = large + standard + small * 2          # Internet transport; small branches have 2 Internet-type transports
    ha = atms * 2                              # ATMs: LTE + broadband, both to the ATM hub
    single_hi = hi + ha                        # what one Internet hub would carry without DEC-022
    return [f"capacity (DEC-009): per DC  MPLS hub {hm} tunnels | Internet hub {hi} | ATM hub {ha}",
            f"without a separate ATM hub, one Internet hub per DC would carry {single_hi} tunnels/BGP/BFD sessions"]


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    a = ap.parse_args()
    s = SoT()
    externals(s)
    hq(s)
    dc(s, 1)
    dc(s, 2)
    for i in (1, 2):
        s.link(f"dc01-bl0{i}", f"dc02-bl0{i}", "dci")
    s.link("hq01-cs01", "dc01-bl02", "metro")
    s.link("hq01-cs02", "dc02-bl02", "metro")
    branch(s, "b1001", "large", "LAB3;LAB6")
    branch(s, "b1002", "standard", "LAB2;LAB3")
    branch(s, "b1003", "small", "LAB2;LAB3;LAB6")
    atm(s, "a100001")
    inv = a.repo / "07_Physical_Topology" / "inventory"
    write(inv / "sites.csv", list(s.sites.values()))
    write(inv / "devices.csv", list(s.devices.values()))
    write(inv / "links.csv", s.links)
    adj = adjacencies(s)
    write(a.repo / "08_Logical_Topology" / "adjacencies.csv", adj)
    print(f"sites {len(s.sites)} | devices {len(s.devices)} | links {len(s.links)} | adjacencies {len(adj)}")
    for line in capacity():
        print(line)


if __name__ == "__main__":
    main()
