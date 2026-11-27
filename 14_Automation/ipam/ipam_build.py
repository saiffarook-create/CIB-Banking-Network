#!/usr/bin/env python3
"""Phase 6: generate the IPv4, VLAN, VRF and VNI plan from rules and the Phase 5 inventory.

Hierarchy: VRF first, then region, then site (DEC-023). A site's slot inside every VRF block is
its DEC-020 site sequence, so name -> ASN -> prefix are mechanically consistent.

Reads : 07_Physical_Topology/inventory/{sites,devices,links}.csv
Writes: 05_IP_Addressing/{ip_blocks,subnets,interfaces,summaries}.csv
        06_VLAN_and_VRF/{vrfs,vlans}.csv
Standard library only. Fictional reference design (BR-01).
"""
from __future__ import annotations

import argparse
import csv
import ipaddress as ip
from collections import defaultdict
from pathlib import Path

N = ip.ip_network


def sub(block, plen: int, idx: int) -> ip.IPv4Network:
    """The idx-th aligned /plen inside block (deterministic)."""
    b = N(block) if isinstance(block, str) else block
    size = 2 ** (32 - plen)
    net = N(f"{ip.ip_address(int(b.network_address) + idx * size)}/{plen}")
    if not net.subnet_of(b):
        raise SystemExit(f"{net} outside {b} (idx {idx})")
    return net


def host(net, n: int) -> ip.IPv4Address:
    return ip.ip_address(int(N(net).network_address) + n)


# ---------------------------------------------------------------- VRFs (DEC-024)
VRFS = [  # name, id, carried on WAN, description
    ("USER", 10, "yes", "Staff, tellers, corporate users, voice, printers, corporate Wi-Fi"),
    ("ATM", 20, "yes", "ATMs (branch and off-site) and the ATM host"),
    ("CDE", 30, "yes", "Card data environment: card systems and branch payment terminals"),
    ("IOT", 40, "yes", "CCTV, access control, building systems"),
    ("PROD", 50, "dc-dc", "Internal application servers"),
    ("DMZ", 60, "no", "Internet-facing presentation tier"),
    ("PARTNER", 70, "no", "External parties (payment rails, card networks, SWIFT network, providers)"),
    ("SWIFT", 80, "dc-dc", "SWIFT secure zone"),
    ("MGMT", 90, "yes", "Device management, AAA, NTP, logging, NMS, jump hosts"),
    ("GUEST", 99, "never", "Guest Wi-Fi, local breakout only (front-door, never routed)"),
]
VRF_ID = {v[0]: v[1] for v in VRFS}

# ---------------------------------------------------------------- top-level blocks (DEC-023)
TOP = [  # prefix, level, vrf, scope, name
    ("10.0.0.0/8", "enterprise", "", "routed", "Reference Bank internal space (RFC 1918)"),
    ("10.0.0.0/12", "category", "", "dc-service", "DC shared service subnets: same IP in PDC and DRDC (DEC-014)"),
    ("10.0.0.0/14", "vrf", "PROD", "dc-service", "PROD application subnets"),
    ("10.4.0.0/16", "vrf", "CDE", "dc-service", "CDE card systems"),
    ("10.5.0.0/16", "vrf", "SWIFT", "dc-service", "SWIFT secure zone"),
    ("10.6.0.0/16", "vrf", "DMZ", "dc-service", "DMZ (private side; public side 203.0.113.0/24)"),
    ("10.7.0.0/16", "vrf", "ATM", "dc-service", "ATM host side"),
    ("10.8.0.0/16", "vrf", "PARTNER", "dc-service", "Partner circuits and NAT pools"),
    ("10.9.0.0/16", "vrf", "IOT", "dc-service", "DC-side IOT services (recorders, building management)"),
    ("10.10.0.0/15", "reserved", "", "reserved", "Reserved: future DC service VRFs"),
    ("10.12.0.0/14", "reserved", "", "reserved", "Reserved: future DC service VRFs"),
    ("10.16.0.0/13", "category", "", "routed", "DC infrastructure and management, unique per DC"),
    ("10.24.0.0/13", "category", "", "routed", "Inter-site links (DCI, metro) and future DC / cloud"),
    ("10.24.0.0/24", "function", "", "routed", "DCI underlay /31s"),
    ("10.24.1.0/24", "function", "", "routed", "HQ metro per-VRF /31s"),
    ("10.32.0.0/12", "category", "", "routed", "Head-office campuses (hq01 = 10.32.0.0/16)"),
    ("10.48.0.0/12", "reserved", "", "reserved", "Reserved"),
    ("10.64.0.0/11", "vrf", "USER", "routed", "Branch USER: region /13, site /23"),
    ("10.96.0.0/14", "vrf", "IOT", "routed", "Branch IOT: region /16, site /26"),
    ("10.100.0.0/15", "vrf", "MGMT", "routed", "Branch MGMT: region /17, site /27"),
    ("10.102.0.0/16", "vrf", "ATM", "routed", "Branch ATM: region /18, site /28"),
    ("10.103.0.0/16", "vrf", "CDE", "routed", "Branch CDE: region /18, site /28"),
    ("10.104.0.0/16", "vrf", "INFRA", "routed", "Branch underlay (loopbacks, HA link): region /18, site /28"),
    ("10.105.0.0/16", "transport", "", "transport", "MPLS PE-CE /31s (front door, in no VRF)"),
    ("10.106.0.0/15", "vrf", "ATM", "routed", "Off-site ATM: region /17, ATM /29"),
    ("10.108.0.0/18", "vrf", "INFRA", "routed", "Off-site ATM underlay loopbacks: region /20, /32"),
    ("10.109.0.0/18", "vrf", "MGMT", "routed", "Off-site ATM management loopbacks: region /20, /32"),
    ("10.110.0.0/15", "reserved", "", "reserved", "Reserved: branch growth"),
    ("10.112.0.0/12", "reserved", "", "reserved", "Reserved: branch growth"),
    ("10.128.0.0/9", "reserved", "", "reserved", "Reserved: cloud, acquisitions, renumbering buffer"),
    ("172.16.0.0/12", "lab", "", "lab", "Lab platform only (WSL, Docker, Hyper-V NAT, containerlab); never in the bank plan (TR-IP-03)"),
    ("192.168.0.0/16", "category", "GUEST", "local", "Guest, front-door only: HQ 192.168.0.0/20; every branch reuses 192.168.100.0/24"),
    ("198.51.100.0/24", "external", "", "external", "RFC 5737: provider-assigned Internet addresses (ISP links, hub and branch circuits)"),
    ("203.0.113.0/24", "external", "", "public", "RFC 5737: the bank's public services prefix (DEC-017)"),
    ("192.0.2.0/24", "external", "", "external", "RFC 5737: Internet core, transit and test hosts (lab)"),
    ("100.64.0.0/24", "external", "", "external", "RFC 6598 shared space: LTE operator CGNAT (lab)"),
]

# branch VRF blocks: vrf -> (base, region prefix length, site prefix length); 1,024 slots per region
BR_VRF = {"USER": ("10.64.0.0/11", 13, 23), "IOT": ("10.96.0.0/14", 16, 26), "MGMT": ("10.100.0.0/15", 17, 27),
          "ATM": ("10.102.0.0/16", 18, 28), "CDE": ("10.103.0.0/16", 18, 28), "INFRA": ("10.104.0.0/16", 18, 28)}
# off-site ATM blocks: 4,096 slots per region
OA_VRF = {"ATM": ("10.106.0.0/15", 17, 29), "INFRA": ("10.108.0.0/18", 20, 32), "MGMT": ("10.109.0.0/18", 20, 32)}

# branch VLAN template (DEC-024): vlan, name, vrf, where in the site block, tiers
BR_VLANS = [
    (13, "USER-WIFI", "USER", (25, 0), "large standard small"),
    (10, "USER-TELLER", "USER", (26, 2), "large standard small"),
    (11, "USER-STAFF", "USER", (26, 3), "large standard small"),
    (14, "USER-VOICE", "USER", (26, 4), "large standard small"),
    (12, "USER-CORP", "USER", (27, 10), "large"),
    (15, "USER-PRINT", "USER", (28, 22), "large standard small"),
    (20, "ATM", "ATM", (28, 0), "large standard small"),
    (30, "CDE-POS", "CDE", (28, 0), "large standard"),
    (40, "IOT-CCTV", "IOT", (27, 0), "large standard small"),
    (41, "IOT-BMS", "IOT", (27, 1), "large standard"),
    (90, "MGMT", "MGMT", (28, 0), "large standard small"),
]
DHCP_VLANS = {"USER-WIFI", "USER-TELLER", "USER-STAFF", "USER-VOICE", "USER-CORP"}
# DC VLANs / L2VNIs for shared service subnets (same in both DCs)
DC_SVC = [  # vlan, name, vrf, subnet
    (100, "PROD-APP", "PROD", "10.0.0.0/24"), (200, "CDE-CARD", "CDE", "10.4.0.0/24"),
    (250, "SWIFT-MSG", "SWIFT", "10.5.0.0/26"), (251, "SWIFT-JUMP", "SWIFT", "10.5.0.64/27"),
    (300, "DMZ-WEB", "DMZ", "10.6.0.0/24"), (350, "ATM-HOST", "ATM", "10.7.0.0/24"), (450, "IOT-NVR", "IOT", "10.9.0.0/24"),
]
HOST_MAP = {  # device -> (vlan name, host offset); servers and endpoints
    "sv01": ("PROD-APP", 11), "sv02": ("ATM-HOST", 11), "sv03": ("CDE-CARD", 11), "sv04": ("SWIFT-MSG", 11),
    "sv05": ("MGMT-SVC", 11), "sv06": ("DMZ-WEB", 11), "jh01": ("SWIFT-JUMP", 11), "jh02": ("SWIFT-JUMP", 12),
    "jh03": ("MGMT-SVC", 12),
}
BR_EP = {"Teller": "USER-TELLER", "Staff": "USER-STAFF", "ATM": "ATM", "Payment": "CDE-POS", "CCTV": "IOT-CCTV",
         "Guest": "GUEST"}
LINK_VRFS = {"hm": "USER ATM CDE IOT MGMT", "hi": "USER ATM CDE IOT MGMT", "ha": "ATM MGMT", "pf": "DMZ", "pe": "PARTNER",
             "df": "USER ATM CDE IOT PROD DMZ PARTNER SWIFT MGMT"}
HQ_VRFS = ["USER", "IOT", "MGMT"]


def load(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def write(p: Path, rows: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


class Pool:
    """Sequential /plen allocator inside one block."""

    def __init__(self, block: str):
        self.block, self.i = N(block), defaultdict(int)

    def take(self, plen: int) -> ip.IPv4Network:
        n = sub(self.block, plen, self.i[plen])
        self.i[plen] += 1
        return n


class Plan:
    def __init__(self, devs: dict, sites: dict):
        self.devs, self.sites = devs, sites
        self.blocks: list[dict] = []
        self.subnets: list[dict] = []
        self.ifs: list[dict] = []
        self.summ: list[dict] = []
        self.vlans: list[dict] = []
        self.gw: dict[tuple[str, str], str] = {}     # (site, vlan name) -> subnet

    # -- records
    def block(self, prefix, level, vrf, scope, name, site="", region="", parent=""):
        self.blocks.append(dict(prefix=str(prefix), level=level, vrf=vrf, scope=scope, site=site, region=region,
                                parent=str(parent), name=name))

    def subnet(self, site, vrf, vlan, name, net, gw_mode, dhcp, scope="routed", parent="", purpose=""):
        net = N(net)
        bc = net.broadcast_address if net.prefixlen < 31 else ""
        gw, routers = "", ""
        if gw_mode == "vip":
            gw, routers = host(net, 1), f"{host(net, 2)} {host(net, 3)}"
        elif gw_mode in ("router", "anycast"):
            gw = host(net, 1)
        ds, de = ("", "")
        if dhcp:
            ds, de = host(net, 21), ip.ip_address(int(net.broadcast_address) - 1)
        relay = "10.16.8.11 10.20.8.11" if dhcp and vrf != "GUEST" else ("local" if dhcp else "")
        self.subnets.append(dict(site=site, vrf=vrf, vlan=vlan, vlan_name=name, prefix=str(net), network=str(net.network_address),
                                 mask=str(net.netmask), prefixlen=net.prefixlen, broadcast=str(bc), gateway=str(gw),
                                 router_addrs=routers, gw_mode=gw_mode, first_host=str(host(net, 1)),
                                 last_host=str(ip.ip_address(int(net.broadcast_address) - 1)), usable=net.num_addresses - 2,
                                 dhcp="yes" if dhcp else "no", dhcp_start=str(ds), dhcp_end=str(de), dhcp_servers=relay,
                                 static_range=self.static_range(net, gw_mode),
                                 scope=scope, parent=str(parent), purpose=purpose))
        self.gw[(site, name)] = str(net)

    @staticmethod
    def static_range(net, gw_mode: str) -> str:
        """Static block (DEC-025): after the gateway (.1) and FHRP routers (.2/.3 in VIP mode), up to .20;
        whole remaining range for /28-/29; none for /30 and smaller."""
        if net.prefixlen > 29 or gw_mode == "none":
            return ""
        first = 4 if gw_mode == "vip" else 2
        last = min(20, net.num_addresses - 2)
        return f"{host(net, first)}-{host(net, last)}"

    def iface(self, dev, ifname, vrf, addr, peer="", peer_if="", link="", purpose=""):
        self.ifs.append(dict(device=dev, interface=ifname, vrf=vrf, address=str(addr), peer=peer, peer_interface=peer_if,
                             link_id=link, purpose=purpose))

    def summary(self, by, vrf, prefix, toward, covers):
        self.summ.append(dict(advertised_by=by, vrf=vrf, prefix=str(prefix), toward=toward, covers=covers))


def build(repo: Path) -> Plan:
    inv = repo / "07_Physical_Topology" / "inventory"
    sites = {r["site"]: r for r in load(inv / "sites.csv")}
    devs = {r["name"]: r for r in load(inv / "devices.csv")}
    links = load(inv / "links.csv")
    P = Plan(devs, sites)
    for t in TOP:
        P.block(t[0], t[1], t[2], t[3], t[4])

    # ---- VRF region blocks (all 4 regions, so summaries exist before branches do)
    for vrf, (base, rp, _) in BR_VRF.items():
        for r in range(1, 5):
            P.block(sub(base, rp, r - 1), "region", vrf, "routed", f"Branch {vrf} region {r}", region=str(r), parent=base)
    for vrf, (base, rp, _) in OA_VRF.items():
        for r in range(1, 5):
            P.block(sub(base, rp, r - 1), "region", vrf, "routed", f"Off-site ATM {vrf} region {r}", region=str(r), parent=base)

    # ---- data centres
    dc_base = {"dc01": N("10.16.0.0/14"), "dc02": N("10.20.0.0/14")}
    pools = {}
    for dc, D in dc_base.items():
        P.block(D, "site", "", "routed", f"{dc} infrastructure", site=dc, parent="10.16.0.0/13")
        for idx, plen, nm in [(0, 24, "loopbacks"), (1, 24, "fabric /31s"), (1, 23, "VRF hand-off /31s"), (4, 24, "edge /31s"),
                              (5, 24, "firewall HA /31s"), (1, 21, "MGMT services aggregate"), (16, 24, "OOB")]:
            P.block(sub(D, plen, idx), "function", "MGMT" if "MGMT" in nm or nm == "OOB" else "", "oob" if nm == "OOB" else "routed",
                    f"{dc} {nm}", site=dc, parent=D)
        pools[dc] = {"lo": Pool(str(sub(D, 24, 0))), "fab": Pool(str(sub(D, 24, 1))), "vrf": Pool(str(sub(D, 23, 1))),
                     "edge": Pool(str(sub(D, 24, 4))), "ha": Pool(str(sub(D, 24, 5)))}
        P.subnet(dc, "MGMT", 900, "MGMT-SVC", sub(D, 24, 8), "anycast", False, parent=sub(D, 21, 1),
                 purpose="AAA, NTP, syslog/SIEM, NMS, DHCP, backup, network jump host")
        P.subnet(dc, "OOB", "", "OOB", sub(D, 24, 16), "router", False, scope="oob", parent=D, purpose="Out-of-band device management")
        P.summary(f"{dc} border leaves", "MGMT", sub(D, 21, 1), "WAN hubs, HQ", f"{dc} MGMT services")
    for vlan, name, vrf, net in DC_SVC:
        P.subnet("dc01+dc02", vrf, vlan, name, net, "anycast", False, scope="dc-service",
                 parent=[t[0] for t in TOP if t[2] == vrf and t[3] == "dc-service"][0], purpose="same IP in both DCs (DEC-014)")
        P.gw[("dc01", name)] = P.gw[("dc02", name)] = net
    P.gw[("dc01", "MGMT-SVC")], P.gw[("dc02", "MGMT-SVC")] = str(sub(dc_base["dc01"], 24, 8)), str(sub(dc_base["dc02"], 24, 8))
    for vrf, pfx in [("PROD", "10.0.0.0/14"), ("CDE", "10.4.0.0/16"), ("ATM", "10.7.0.0/16"), ("IOT", "10.9.0.0/16")]:
        P.summary("active DC border leaves (PDC; DRDC after DR activation)", vrf, pfx, "WAN hubs, HQ", "DC service subnets")
    P.subnet("dc01+dc02", "PARTNER", "", "PARTNER-NAT", "10.8.1.0/24", "none", False, scope="dc-service", parent="10.8.0.0/16",
             purpose="NAT pool presented to partners")

    # ---- head office (one block shown; up to 4 blocks per campus)
    H = N("10.32.0.0/16")
    P.block(H, "site", "", "routed", "hq01 campus", site="hq01", parent="10.32.0.0/12")
    hq_user, hq_iot, hq_mgmt, hq_infra = sub(H, 18, 0), N("10.32.64.0/20"), N("10.32.80.0/20"), N("10.32.96.0/20")
    for blk, vrf, nm in [(hq_user, "USER", "USER"), (hq_iot, "IOT", "IOT"), (hq_mgmt, "MGMT", "MGMT (incl. NOC/SOC)"), (hq_infra, "", "infrastructure")]:
        P.block(blk, "function", vrf, "routed", f"hq01 {nm}", site="hq01", parent=H)
        if vrf:
            P.summary("hq01 core (HQ border)", vrf, blk, "DC border leaves (metro)", f"hq01 {vrf}")
    P.block("192.168.0.0/20", "function", "GUEST", "local", "hq01 guest (wireless, DOC)", site="hq01", parent="192.168.0.0/16")
    hq_pool = {"lo": Pool("10.32.96.0/24"), "p2p": Pool("10.32.97.0/24")}
    P.subnet("hq01", "OOB", "", "OOB", "10.32.100.0/24", "router", False, scope="oob", parent=hq_infra, purpose="Out-of-band device management")
    blockno = 1
    ublk, iblk, mblk = sub(hq_user, 20, blockno - 1), sub(hq_iot, 22, blockno - 1), sub(hq_mgmt, 24, blockno - 1)
    for a in (1, 2):
        acc = sub(ublk, 24, a - 1)
        base = 1000 + 10 * a
        P.subnet("hq01", "USER", base, f"HQ-AS{a:02d}-STAFF", sub(acc, 25, 0), "vip", True, parent=ublk, purpose=f"hq01-as{a:02d} staff")
        P.subnet("hq01", "USER", base + 1, f"HQ-AS{a:02d}-VOICE", sub(acc, 26, 2), "vip", True, parent=ublk, purpose=f"hq01-as{a:02d} IP phones")
        P.subnet("hq01", "IOT", base + 4, f"HQ-AS{a:02d}-IOT", sub(iblk, 27, a - 1), "vip", False, parent=iblk, purpose=f"hq01-as{a:02d} cameras")
        P.subnet("hq01", "MGMT", base + 9, f"HQ-AS{a:02d}-MGMT", sub(mblk, 29, a - 1), "vip", False, parent=mblk, purpose=f"hq01-as{a:02d} switch management")
    P.subnet("hq01", "MGMT", 1028, "HQ-AS02-NOC", sub("10.32.88.0/24", 28, 1), "vip", False, parent=hq_mgmt, purpose="NOC/SOC consoles on hq01-as02")
    P.subnet("hq01", "USER", 1901, "HQ-B1-WIFI", sub(ublk, 22, 3), "vip", True, parent=ublk, purpose="corporate Wi-Fi block 1 (via WLC, DOC)")

    # ---- branches and off-site ATMs
    for code, s in sites.items():
        st = s["site_type"]
        if st.startswith("branch"):
            tier = st.split("-")[1]
            r, slot = int(code[1]), int(code[2:])
            blk = {}
            for vrf, (base, rp, sp) in BR_VRF.items():
                blk[vrf] = sub(sub(base, rp, r - 1), sp, slot)
                P.block(blk[vrf], "site", vrf, "routed", f"{code} {vrf}", site=code, region=str(r), parent=sub(base, rp, r - 1))
            dual = tier == "large"
            for vlan, name, vrf, (plen, idx), tiers in BR_VLANS:
                if tier in tiers.split():
                    P.subnet(code, vrf, vlan, name, sub(blk[vrf], plen, idx), "vip" if dual else "router",
                             name in DHCP_VLANS, parent=blk[vrf], purpose=f"{tier} branch")
            P.subnet(code, "GUEST", 60, "GUEST", "192.168.100.0/24", "router", True, scope="local", parent="192.168.0.0/16",
                     purpose="guest Wi-Fi, local breakout; same prefix at every branch (never routed)")
            rts = sorted(n for n, d in devs.items() if d["site"] == code and d["role"] == "br")
            for i, rt in enumerate(rts):
                P.iface(rt, "lo", "default", f"{host(blk['INFRA'], 1 + i)}/32", purpose="underlay loopback / router-id / VTEP")
                P.iface(rt, "lo-mgmt", "MGMT", f"{host(sub(blk['MGMT'], 28, 1), 1 + i)}/32", purpose="management loopback")
            for vrf in ("USER", "ATM", "CDE", "IOT", "MGMT", "INFRA"):
                if vrf == "CDE" and tier == "small":
                    continue
                P.summary(f"{code} routers", vrf if vrf != "INFRA" else "default", blk[vrf], "WAN hubs", f"{code} {vrf}")
        elif st == "atm-offsite":
            r, slot = int(code[1]), int(code[2:])
            for vrf, (base, rp, sp) in OA_VRF.items():
                b = sub(sub(base, rp, r - 1), sp, slot)
                P.block(b, "site", vrf, "routed", f"{code} {vrf}", site=code, region=str(r), parent=sub(base, rp, r - 1))
                if vrf == "ATM":
                    P.subnet(code, "ATM", 20, "ATM", b, "router", False, parent=sub(base, rp, r - 1), purpose="off-site ATM")
                elif vrf == "INFRA":
                    P.iface(f"{code}-ar01", "lo", "default", f"{b.network_address}/32", purpose="underlay loopback / router-id / VTEP")
                else:
                    P.iface(f"{code}-ar01", "lo-mgmt", "MGMT", f"{b.network_address}/32", purpose="management loopback")
                P.summary(f"{code}-ar01", vrf if vrf != "INFRA" else "default", b, "ATM hubs", f"{code} {vrf}")
    for vrf, (base, rp, _) in list(BR_VRF.items()) + list(OA_VRF.items()):
        for r in (1,):   # representative region; regions 2-4 summarise identically
            P.summary("WAN hubs", vrf if vrf != "INFRA" else "default", sub(base, rp, r - 1), "DC border leaves",
                      f"region {r} {vrf}")

    # ---- loopbacks for DC, HQ and external routers
    lo_order = ["sp01", "sp02", "bl01", "bl02", "sl01", "sl02", "lf01", "lf02", "hm01", "hi01", "ha01", "er01", "er02", "pe01",
                "df01", "df02", "pf01", "pf02"]
    for dc in dc_base:
        for i, d in enumerate(lo_order):
            P.iface(f"{dc}-{d}", "lo", "default", f"{host(sub(dc_base[dc], 24, 0), 1 + i)}/32", purpose="router-id / VTEP")
    for i, d in enumerate(["cs01", "cs02", "ds01", "ds02"]):
        P.iface(f"hq01-{d}", "lo", "default", f"{host('10.32.96.0/24', 1 + i)}/32", purpose="router-id")
    ext = sorted(n for n, d in devs.items() if d["role"] == "r")
    for i, d in enumerate(ext):
        P.iface(d, "lo", "default", f"{host('192.0.2.240/28', 1 + i)}/32", purpose="router-id (external, lab)")

    # ---- link addressing
    tp = {"isp": Pool("198.51.100.0/26"), "wan-inet": Pool("198.51.100.64/26"), "transit": Pool("192.0.2.0/27"),
          "wan-lte": Pool("100.64.0.0/26"), "wan-mpls": Pool("10.105.0.0/24"), "partner": Pool("10.8.0.0/24"),
          "dci": Pool("10.24.0.0/24"), "metro": Pool("10.24.1.0/24")}
    oob_next = defaultdict(lambda: 10)
    role = lambda n: devs[n]["role"]  # noqa: E731
    site = lambda n: devs[n]["site"]  # noqa: E731

    def p2p(L, net, vrf, suffix="", purpose=""):
        a, b = net[0], net[1]
        ia, ib = L["a_port"] + suffix, L["b_port"] + suffix
        P.iface(L["a"], ia, vrf, f"{a}/31", L["b"], ib, L["link_id"], purpose)
        P.iface(L["b"], ib, vrf, f"{b}/31", L["a"], ia, L["link_id"], purpose)

    for L in links:
        t, a, b = L["type"], L["a"], L["b"]
        if t == "fabric":
            p2p(L, pools[site(a)]["fab"].take(31), "default", purpose="fabric underlay")
        elif t in ("core", "uplink-l3", "dist-l3"):
            for v in HQ_VRFS:
                p2p(L, hq_pool["p2p"].take(31), v, f".{VRF_ID[v]}", purpose=f"OSPF {'area 1' if t == 'dist-l3' else 'area 0'}")
        elif t == "metro":
            for v in HQ_VRFS:
                p2p(L, tp["metro"].take(31), v, f".{VRF_ID[v]}", purpose="eBGP metro per VRF")
        elif t == "dci":
            p2p(L, tp["dci"].take(31), "default", purpose="DCI underlay (EVPN type-5 above)")
        elif t == "dc-attach":
            r_ = role(a) if role(a) in LINK_VRFS else role(b)
            for v in LINK_VRFS[r_].split():
                p2p(L, pools[site(a)]["vrf"].take(31), v, f".{VRF_ID[v]}", purpose=f"{v} hand-off")
        elif t == "edge":
            p2p(L, pools[site(a)]["edge"].take(31), "INET", purpose="Internet edge (outside the perimeter firewall)")
        elif t == "fw-ha":
            p2p(L, pools[site(a)]["ha"].take(31), "HA", purpose="firewall state sync (not routed)")
        elif t in tp:
            v = {"isp": "INET", "wan-inet": "INET", "transit": "INET", "wan-lte": "INET", "wan-mpls": "TRANSPORT",
                 "partner": "PARTNER"}.get(t, "default")
            p2p(L, tp[t].take(31), v, purpose=f"{t} circuit")
        elif t == "branch-ha":
            infra = sub(sub(BR_VRF["INFRA"][0], 18, int(site(a)[1]) - 1), 28, int(site(a)[2:]))
            p2p(L, sub(infra, 31, 7), "default", purpose="branch pair underlay (EVPN iBGP)")
        elif t == "oob":
            ob, dev = (a, b) if role(a) == "ob" else (b, a)
            sn = [x for x in P.subnets if x["site"] == site(dev) and x["vlan_name"] == "OOB"][0]
            P.iface(dev, "oob0", "OOB", f"{host(sn['prefix'], oob_next[site(dev)])}/{sn['prefixlen']}", ob, L["b_port"] if ob == b else L["a_port"],
                    L["link_id"], "out-of-band management")
            oob_next[site(dev)] += 1
    for dc in ("dc01", "dc02"):
        P.iface(f"{dc}-ob01", "vlan-oob", "OOB", f"{host(sub(dc_base[dc], 24, 16), 1)}/24", purpose="OOB gateway")
    P.iface("hq01-ob01", "vlan-oob", "OOB", "10.32.100.1/24", purpose="OOB gateway")

    # ---- host addresses (servers, jump hosts, endpoints) and gateway interfaces
    for n, d in devs.items():
        if d["role"] in ("sv", "jh") and n[5:] in HOST_MAP:
            vname, off = HOST_MAP[n[5:]]
            net = N(P.gw[(d["site"], vname)])
            P.iface(n, "eth1/eth2 (bond)", [x for x in P.subnets if x["vlan_name"] == vname][0]["vrf"], f"{host(net, off)}/{net.prefixlen}",
                    purpose=f"{vname} (dual-homed)")
        elif d["role"] == "ep" and not n.startswith("x-"):
            code = d["site"]
            if code == "hq01":
                vname = {"hq01-ep01": "HQ-AS01-STAFF", "hq01-ep02": "HQ-AS02-IOT", "hq01-ep03": "HQ-AS02-NOC"}[n]
            else:
                vname = next(v for k, v in BR_EP.items() if d["note"].startswith(k))
            net = N(P.gw[(code, vname)])
            off = 2 if sites[code]["site_type"] == "atm-offsite" else 4 if vname in ("ATM", "CDE-POS") else 11
            vrf = [x for x in P.subnets if x["site"] == code and x["vlan_name"] == vname][0]["vrf"]
            P.iface(n, "eth1", vrf, f"{host(net, off)}/{net.prefixlen}", purpose=vname)
    # management addresses of Layer 2 switches (first static address of their management subnet)
    for n, d in devs.items():
        if d["role"] == "as":
            a_ = int(n[-2:])
            net = N(P.gw[("hq01", f"HQ-AS{a_:02d}-MGMT")])
            P.iface(n, f"vlan{1000 + 10 * a_ + 9}", "MGMT", f"{host(net, 4)}/{net.prefixlen}", purpose="switch management")
        elif d["role"] == "sw":
            net = N(P.gw[(d["site"], "MGMT")])
            P.iface(n, "vlan90", "MGMT", f"{host(net, 4)}/{net.prefixlen}", purpose="switch management")
    P.iface("x-inet-ep01", "eth1", "INET", "192.0.2.130/26", purpose="Internet test host")
    P.iface("x-inet-r01", "lan0", "INET", "192.0.2.129/26", "x-inet-ep01", "eth1", purpose="Internet test LAN gateway")
    P.subnet("x-inet", "INET", "", "INET-TEST", "192.0.2.128/26", "router", False, scope="external", parent="192.0.2.0/24",
             purpose="Internet test hosts (lab)")

    # ---- VLAN catalogue
    for vlan, name, vrf, (plen, _), tiers in BR_VLANS:
        P.vlans.append(dict(scope="branch", vlan=vlan, name=name, vrf=vrf, l2vni="", subnet_size=f"/{plen}", tiers=tiers,
                            note="site-local; same ID at every branch"))
    P.vlans.append(dict(scope="branch", vlan=60, name="GUEST", vrf="GUEST", l2vni="", subnet_size="/24", tiers="large standard small",
                        note="front-door only; 192.168.100.0/24 reused"))
    for vlan, name in ((998, "NATIVE-UNUSED"), (999, "PARKING")):
        P.vlans.append(dict(scope="all", vlan=vlan, name=name, vrf="", l2vni="", subnet_size="", tiers="",
                            note="native VLAN on trunks (carries nothing)" if vlan == 998 else "unused ports, shut down"))
    for a in range(1, 13):
        for off, fn, vrf in ((0, "STAFF", "USER"), (1, "VOICE", "USER"), (4, "IOT", "IOT"), (8, "NOC", "MGMT"), (9, "MGMT", "MGMT")):
            P.vlans.append(dict(scope="hq-block", vlan=1000 + 10 * a + off, name=f"HQ-AS{a:02d}-{fn}", vrf=vrf, l2vni="",
                                subnet_size="", tiers="", note="one access switch only (loop-free, DEC-012)"))
    for b_ in range(1, 5):
        P.vlans.append(dict(scope="hq-block", vlan=1900 + b_, name=f"HQ-B{b_}-WIFI", vrf="USER", l2vni="", subnet_size="/22",
                            tiers="", note="terminated on WLC (DOC)"))
    for vlan, name, vrf, net in DC_SVC + [(900, "MGMT-SVC", "MGMT", "")]:
        P.vlans.append(dict(scope="dc", vlan=vlan, name=name, vrf=vrf, l2vni=10000 + vlan, subnet_size=f"/{N(net).prefixlen}" if net else "/24",
                            tiers="", note="same in both DCs" if net else "unique subnet per DC"))
    return P


def vrf_rows() -> list[dict]:
    return [dict(vrf=n, id=i, rt=f"65000:{i}" if n != "GUEST" else "", rd="<router loopback>:<id>" if n != "GUEST" else "",
                 l3vni=50000 + i if n != "GUEST" else "", linux_table=1000 + i, on_wan=w, description=d) for n, i, w, d in VRFS]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    a = ap.parse_args()
    P = build(a.repo)
    out = a.repo / "05_IP_Addressing"
    write(out / "ip_blocks.csv", P.blocks)
    write(out / "subnets.csv", P.subnets)
    write(out / "interfaces.csv", P.ifs)
    write(out / "summaries.csv", P.summ)
    write(a.repo / "06_VLAN_and_VRF" / "vrfs.csv", vrf_rows())
    write(a.repo / "06_VLAN_and_VRF" / "vlans.csv", P.vlans)
    print(f"blocks {len(P.blocks)} | subnets {len(P.subnets)} | interface addresses {len(P.ifs)} | summaries {len(P.summ)} | "
          f"vlans {len(P.vlans)} | vrfs {len(VRFS)}")


if __name__ == "__main__":
    main()
