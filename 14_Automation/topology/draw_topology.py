#!/usr/bin/env python3
"""Generate draw.io topology diagrams from the Phase 5 source of truth.

Physical: 07_Physical_Topology/diagrams/PHY-<site>.drawio (one per representative site)
Logical : 08_Logical_Topology/diagrams/LOG-wan-overlay.drawio, LOG-hq-routing.drawio,
          LOG-routing-domains.drawio
Generated files are not edited by hand: change the templates and regenerate.
"""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from html import escape
from pathlib import Path

W, H, GX, ROWH, GGAP, TOP, LEFT = 140, 62, 26, 165, 70, 100, 30
LSTYLE = {  # link/adjacency type: (colour, width, dashed)
    "fabric": ("#2e7d32", 2, 0), "core": ("#1f5fa8", 3, 0), "uplink-l3": ("#1f5fa8", 2, 0), "dist-l3": ("#1f5fa8", 2, 0),
    "access-uplink": ("#5b8def", 2, 0), "dc-attach": ("#34495e", 2, 0), "fw-ha": ("#b03a2e", 2, 1),
    "edge": ("#d9822b", 2, 0), "server": ("#7f8c8d", 1, 0), "lan": ("#95a5a6", 1, 0), "lan-uplink": ("#5b8def", 2, 0),
    "branch-ha": ("#b03a2e", 2, 1), "wan-mpls": ("#1f5fa8", 3, 0), "wan-inet": ("#d9822b", 3, 0),
    "wan-lte": ("#8e44ad", 3, 1), "isp": ("#666666", 3, 0), "partner": ("#8e44ad", 2, 0), "metro": ("#2e7d32", 3, 0),
    "dci": ("#2e7d32", 4, 0), "transit": ("#666666", 2, 0),
    "mpls transport": ("#1f5fa8", 2, 0), "inet transport": ("#d9822b", 2, 0), "lte transport": ("#8e44ad", 2, 1),
    "ospf": ("#1f5fa8", 2, 0), "ebgp": ("#34495e", 2, 0), "fhrp": ("#b03a2e", 2, 1),
}
FILL = {  # role family: (fill, stroke)
    "core": ("#e8f0fb", "#1f5fa8"), "fabric": ("#e9f5ec", "#2e7d32"), "wan": ("#e8f0fb", "#1f5fa8"),
    "edge": ("#fdf1e6", "#d9822b"), "fw": ("#fdecea", "#b03a2e"), "partner": ("#f4ecf7", "#8e44ad"),
    "branch": ("#fdf3e7", "#b26a00"), "host": ("#f7f7f7", "#7f8c8d"), "mgmt": ("#eeeeee", "#666666"),
    "ext": ("#f5f5f5", "#999999"),
}
FAMILY = {"cs": "core", "ds": "core", "as": "core", "sp": "fabric", "bl": "fabric", "sl": "fabric", "lf": "fabric",
          "hm": "wan", "hi": "wan", "ha": "wan", "er": "edge", "pf": "fw", "df": "fw", "pe": "partner", "ob": "mgmt",
          "br": "branch", "sw": "branch", "ar": "branch", "sv": "host", "jh": "host", "ep": "host", "r": "ext"}
LAYOUT = {  # site type -> role -> (row, group); "remote" = devices of other sites
    # DC columns: 0 inter-site peers | 1 WAN hubs + carrier | 2 border leaves, perimeter FW, edge routers, ISPs |
    # 3 partner edge + partners | 4 spines, service leaves, DC firewalls | 5 server leaves + servers.
    # External peers are placed in row 4 under the column of the local device they connect to.
    "dc": {"sp": (0, 4), "bl": (1, 2), "sl": (1, 4), "lf": (1, 5), "hm": (2, 1), "hi": (2, 1), "ha": (2, 1),
           "pf": (2, 2), "pe": (2, 3), "df": (2, 4), "er": (3, 2), "sv": (3, 5), "jh": (3, 5),
           "remote": (0, 0), "ob": (5, 4)},
    "hq": {"remote": (0, 0), "cs": (1, 0), "ds": (2, 0), "as": (3, 0), "ep": (4, 0), "ob": (5, 0)},
    "branch": {"remote": (0, 0), "br": (1, 0), "sw": (2, 0), "ep": (3, 0)},
    "atm-offsite": {"remote": (0, 0), "ar": (1, 0), "ep": (2, 0)},
}


def load(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class Doc:
    def __init__(self, title: str, subtitle: str):
        self.cells: list[str] = []
        self.n = 0
        self.pos: dict[str, tuple[float, float]] = {}
        self.pairs: dict[frozenset, int] = defaultdict(int)
        self.cells.append(
            f'<mxCell id="title" value="&lt;b&gt;{escape(title)}&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size:11px&quot;&gt;{escape(subtitle)}&lt;/font&gt;" '
            f'style="text;html=1;align=left;verticalAlign=top;fontSize=16;" vertex="1" parent="1">'
            f'<mxGeometry x="{LEFT}" y="15" width="1400" height="60" as="geometry"/></mxCell>')

    def node(self, cid: str, label: str, x: float, y: float, fam: str, remote: bool = False) -> None:
        self.pos[cid] = (x, y)
        f, s = FILL["ext"] if remote else FILL[fam]
        dash = "dashed=1;" if remote else ""
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label)}" style="rounded=1;whiteSpace=wrap;html=1;fontSize=10;'
            f'fillColor={f};strokeColor={s};{dash}" vertex="1" parent="1">'
            f'<mxGeometry x="{x:.0f}" y="{y:.0f}" width="{W}" height="{H}" as="geometry"/></mxCell>')

    def edge(self, src: str, dst: str, ltype: str, mid: str = "", ends: tuple[str, str] = ("", ""),
             dashed: int | None = None) -> None:
        self.n += 1
        eid = f"e-{self.n}"
        c, w, d = LSTYLE.get(ltype, ("#333333", 1, 0))
        d = d if dashed is None else dashed
        k = self.pairs[frozenset((src, dst))]
        self.pairs[frozenset((src, dst))] += 1
        pts = []
        if src in self.pos and dst in self.pos:
            (x1, y1), (x2, y2) = self.pos[src], self.pos[dst]
            if abs(y1 - y2) < 1:                      # same row: route as a U below the row, nested per parallel link
                depth = y1 + H + 34 + 26 * k
                pts = [(x1 + W / 2, depth), (x2 + W / 2, depth)]
            elif k:                                   # parallel links between rows: bow them apart
                mx, my = (x1 + x2) / 2 + W / 2, (y1 + y2) / 2 + H / 2
                pts = [(mx + 30 * k, my)]
        geo = ('<mxGeometry relative="1" as="geometry"><Array as="points">'
               + "".join(f'<mxPoint x="{px:.0f}" y="{py:.0f}"/>' for px, py in pts)
               + '</Array></mxGeometry>') if pts else '<mxGeometry relative="1" as="geometry"/>'
        self.cells.append(
            f'<mxCell id="{eid}" value="{escape(mid)}" style="endArrow=none;html=1;strokeColor={c};strokeWidth={w};'
            f'dashed={d};fontSize=9;labelBackgroundColor=#ffffff;" edge="1" parent="1" source="{src}" target="{dst}">'
            f'{geo}</mxCell>')
        for i, (txt, pos) in enumerate(zip(ends, (-0.78, 0.78))):
            if txt:
                self.cells.append(
                    f'<mxCell id="{eid}-p{i}" value="{escape(txt)}" style="edgeLabel;html=1;fontSize=8;fontColor=#555555;'
                    f'labelBackgroundColor=#ffffff;" vertex="1" connectable="0" parent="{eid}">'
                    f'<mxGeometry x="{pos}" relative="1" as="geometry"><mxPoint as="offset"/></mxGeometry></mxCell>')

    def note(self, text: str, x: float, y: float, w: float = 900) -> None:
        self.n += 1
        self.cells.append(
            f'<mxCell id="note-{self.n}" value="{escape(text)}" style="text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;'
            f'fontSize=10;fontStyle=2;" vertex="1" parent="1"><mxGeometry x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="40" as="geometry"/></mxCell>')

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        body = "\n        ".join(self.cells)
        path.write_text(
            '<mxfile host="drawio" version="32.7.4">\n  <diagram id="d" name="Page-1">\n'
            '    <mxGraphModel grid="1" gridSize="10" guides="1" page="0" math="0" shadow="0">\n'
            '      <root>\n        <mxCell id="0"/>\n        <mxCell id="1" parent="0"/>\n        '
            f'{body}\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n', encoding="utf-8")


def place(items: list[tuple[str, int, int]]) -> dict[str, tuple[float, float]]:
    """items: (id, row, group) -> top-left coordinates; groups are columns, rows centred inside a group."""
    cells = defaultdict(list)
    for i, r, g in items:
        cells[(r, g)].append(i)
    groups = sorted({g for _, _, g in items})
    gw = {g: max(len(v) for (r, gg), v in cells.items() if gg == g) * (W + GX) for g in groups}
    gx, x = {}, LEFT
    for g in groups:
        gx[g] = x
        x += gw[g] + GGAP
    rows = sorted({r for _, r, _ in items})
    ry = {r: TOP + k * ROWH for k, r in enumerate(rows)}
    pos = {}
    for (r, g), ids in cells.items():
        span = len(ids) * (W + GX) - GX
        x0 = gx[g] + (gw[g] - GX - span) / 2
        for k, i in enumerate(ids):
            pos[i] = (x0 + k * (W + GX), ry[r])
    return pos


def label(d: dict, remote: bool = False) -> str:
    asn = f" · AS {d['asn']}" if d["asn"] else ""
    first = f"<b>{d['name']}</b>"
    if remote:
        return f"{first}<br><i>{d['role_desc']}</i><br>(other site)"
    note = f"<br><i>{d['note']}</i>" if d["note"] and d["role"] in ("ep", "sv", "jh") else ""
    return f"{first}<br>{d['role_desc'].split(' (')[0]}{note}<br><font color='#666666'>{d['level']}{asn}</font>"


def physical(repo: Path, sites: dict, devs: dict, links: list[dict]) -> list[Path]:
    out = []
    for code, s in sites.items():
        st = s["site_type"]
        lay = LAYOUT["branch" if st.startswith("branch") else st] if st != "external" else None
        if lay is None:
            continue
        local = [n for n, d in devs.items() if d["site"] == code]
        lk = [L for L in links if L["type"] != "oob" and (devs[L["a"]]["site"] == code or devs[L["b"]]["site"] == code)]
        order = {n: i for i, n in enumerate(local)}
        first_nb = {}
        for L in lk:
            for x, y in ((L["a"], L["b"]), (L["b"], L["a"])):
                if devs[x]["site"] != code and y in order:
                    first_nb[x] = min(first_nb.get(x, 10 ** 6), order[y])
        # remote peers sorted by the position of the local device they attach to: no crossed circuits
        remote = sorted(first_nb, key=lambda x: (first_nb[x], x))

        def rpos(n: str) -> tuple[int, int]:
            if st != "dc" or not devs[n]["site"].startswith("x-"):
                return lay["remote"]
            if devs[n]["site"] in ("x-ispa", "x-ispb"):   # shared by hubs and edge routers: own column between them
                return 4, 1.5
            nb = next(y for L in lk if n in (L["a"], L["b"]) for y in (L["a"], L["b"]) if devs[y]["site"] == code)
            return 4, lay[devs[nb]["role"]][1]
        items = [(n, *lay[devs[n]["role"]]) for n in local] + [(n, *rpos(n)) for n in remote]
        pos = place(items)
        doc = Doc(f"PHY-{code}: {s['description']} (physical)",
                  "Generated from 07_Physical_Topology/inventory by 14_Automation/topology/draw_topology.py - do not edit by hand. "
                  "Ports are emulation names (ethN). OOB links to the ob01 switch are omitted for clarity (see links.csv). "
                  "Fictional reference design, not CIB's network.")
        for n in local + remote:
            doc.node(f"dev-{n}", label(devs[n], n in remote), *pos[n], FAMILY[devs[n]["role"]], n in remote)
        groups = defaultdict(list)
        for L in lk:
            groups[(L["a"], L["b"])].append(L)
        for (a, b), ls in groups.items():
            t = ls[0]["type"]
            k = len(ls)
            mid = (f"{k}x {ls[0]['speed']} LACP" if ls[0]["bundle"] else f"{k}x {ls[0]['speed']}") if k > 1 else ls[0]["speed"]
            if t in ("wan-mpls", "wan-inet", "wan-lte", "isp", "partner", "metro", "dci"):
                mid = f"{t} {mid}"
            doc.edge(f"dev-{a}", f"dev-{b}", t, mid, (",".join(L["a_port"] for L in ls), ",".join(L["b_port"] for L in ls)))
        ymax = max(y for _, y in pos.values()) + H + 30
        doc.note("Colours: green = DC fabric/DCI/metro · blue = campus L3 and MPLS · light blue = L2 uplinks · orange = Internet/edge · "
                 "purple = LTE/partner · grey = ISP/transit/servers · red dashed = HA. Grey dashed boxes are devices at other sites.",
                 LEFT, ymax, 1100)
        f = repo / "07_Physical_Topology" / "diagrams" / f"PHY-{code}.drawio"
        doc.save(f)
        out.append(f)
    return out


def logical(repo: Path, devs: dict, adjs: list[dict]) -> list[Path]:
    out = []
    ddir = repo / "08_Logical_Topology" / "diagrams"
    # 1) WAN overlay: hubs over branch/ATM routers
    ov = [A for A in adjs if A["type"] == "ipsec+ebgp+evpn"]
    hrank = {"hm": 0, "hi": 1, "ha": 2}
    hubs = sorted({A["b"] for A in ov}, key=lambda h: (devs[h]["site"], hrank[devs[h]["role"]]))
    vias = defaultdict(set)
    for A in ov:
        vias[A["a"]].add(A["via"])
    rts = sorted({A["a"] for A in ov}, key=lambda r: (devs[r]["role"] == "ar", "mpls transport" not in vias[r], r))
    pos = place([(h, 0, i // 3) for i, h in enumerate(hubs)] + [(r, 1, 0.5) for r in rts])
    doc = Doc("LOG-wan-overlay: IPsec + eBGP + EVPN type-5 tunnels (logical)",
              "One tunnel per transport per DC; BFD on every session. Solid = PDC (preferred), dashed = DRDC (standby). "
              "Blue = MPLS, orange = Internet, purple = LTE. Hub iBGP mesh (AS 65000) not drawn. Generated from adjacencies.csv.")
    for n in hubs + rts:
        doc.node(f"dev-{n}", label(devs[n]), *pos[n], FAMILY[devs[n]["role"]])
    for A in ov:
        doc.edge(f"dev-{A['a']}", f"dev-{A['b']}", A["via"], "", dashed=0 if "preferred" in A["note"] else 1)
    f = ddir / "LOG-wan-overlay.drawio"; doc.save(f); out.append(f)
    # 2) HQ routing: OSPF areas, FHRP, metro eBGP
    hq = [A for A in adjs if A["a"].startswith("hq01") and A["type"] in ("ospf", "ebgp", "fhrp")]
    nodes = sorted({x for A in hq for x in (A["a"], A["b"])})
    lay = {"cs": 1, "ds": 2}
    pos = place([(n, lay.get(devs[n]["role"], 0), 0) for n in nodes])
    doc = Doc("LOG-hq-routing: OSPF multi-area, FHRP and metro eBGP (logical)",
              "OSPF area 0 = core and core-distribution links; area 1 = distribution block 1 (totally stubby). One OSPF instance per "
              "VRF (USER, IOT, MGMT). No redistribution: the HQ border originates default + aggregates into OSPF (DEC-016).")
    for n in nodes:
        doc.node(f"dev-{n}", label(devs[n], devs[n]["site"] != "hq01"), *pos[n], FAMILY[devs[n]["role"]], devs[n]["site"] != "hq01")
    for A in hq:
        doc.edge(f"dev-{A['a']}", f"dev-{A['b']}", A["type"], f"{A['type'].upper()} {A['via']}")
    f = ddir / "LOG-hq-routing.drawio"; doc.save(f); out.append(f)
    # 3) Routing domains: an AS-level graph is clearer as a generated table than as a diagram
    asn_of = {n: d["asn"] for n, d in devs.items() if d["asn"]}
    members = defaultdict(list)
    for n, asn in asn_of.items():
        members[asn].append(n)
    agg = defaultdict(int)
    for A in adjs:
        x, y = asn_of.get(A["a"]), asn_of.get(A["b"])
        if x and y and "bgp" in A["type"]:
            kind = "IPsec overlay (eBGP+EVPN)" if "ipsec" in A["type"] else "iBGP" if x == y else "eBGP"
            agg[(min(x, y, key=int), max(x, y, key=int), kind)] += 1
    lines = ["# AS relationships (generated)", "",
             "Generated by `14_Automation/topology/draw_topology.py` from `devices.csv` and `adjacencies.csv`. Do not edit by hand.",
             "ASNs are DEC-016 placeholders (RFC 6996 private, RFC 5398 documentation).", "",
             "## Autonomous systems", "", "| AS | Sites | Roles | Devices |", "|---|---|---|---|"]
    for asn in sorted(members, key=int):
        m = sorted(members[asn])
        lines.append(f"| {asn} | {', '.join(sorted({devs[n]['site'] for n in m}))} | "
                     f"{'; '.join(sorted({devs[n]['role_desc'].split(' (')[0] for n in m}))} | {len(m)} |")
    lines += ["", "## BGP relationships (sessions per AS pair)", "", "| AS | AS | Relationship | Sessions |", "|---|---|---|---|"]
    for (x, y, kind), cnt in sorted(agg.items(), key=lambda kv: (int(kv[0][0]), int(kv[0][1]), kv[0][2])):
        lines.append(f"| {x} | {y} | {kind} | {cnt} |")
    f = repo / "08_Logical_Topology" / "AS_relationships.md"
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out.append(f)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    a = ap.parse_args()
    inv = a.repo / "07_Physical_Topology" / "inventory"
    sites = {r["site"]: r for r in load(inv / "sites.csv")}
    devs = {r["name"]: r for r in load(inv / "devices.csv")}
    links = load(inv / "links.csv")
    adjs = load(a.repo / "08_Logical_Topology" / "adjacencies.csv")
    files = physical(a.repo, sites, devs, links) + logical(a.repo, devs, adjs)
    for f in files:
        print(f"wrote {f.relative_to(a.repo)}")


if __name__ == "__main__":
    main()
