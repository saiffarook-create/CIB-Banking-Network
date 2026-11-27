#!/usr/bin/env python3
"""Extract outline and page text from a reference PDF for private review.

Output goes to a working directory OUTSIDE the repository: third-party standards
are copyrighted, so only analysis and references are committed, never their text.

Usage: pdf_extract.py <pdf> <outdir> [--pages 1-20]
"""
import argparse
import hashlib
from pathlib import Path

from pypdf import PdfReader


def walk(outline, reader, depth=0, out=None):
    out = [] if out is None else out
    for item in outline:
        if isinstance(item, list):
            walk(item, reader, depth + 1, out)
        else:
            try:
                page = reader.get_destination_page_number(item) + 1
            except Exception:  # noqa: BLE001 - malformed destinations are skipped
                page = "?"
            out.append(f"{'  ' * depth}{item.title}  (p.{page})")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", type=Path)
    ap.add_argument("outdir", type=Path)
    ap.add_argument("--pages", default="")
    a = ap.parse_args()
    a.outdir.mkdir(parents=True, exist_ok=True)
    data = a.pdf.read_bytes()
    reader = PdfReader(a.pdf)
    if reader.is_encrypted:
        reader.decrypt("")
        p = int(reader.trailer["/Encrypt"].get_object()["/P"]) & 0xFFFFFFFF
        if not p & (1 << 4):  # bit 5: copy or extract text and graphics
            raise SystemExit(f"REFUSED: {a.pdf.name} forbids text extraction "
                             f"(/P={p:#x}). Read it in a viewer instead.")
    meta = reader.metadata or {}
    lines = [f"file: {a.pdf.name}", f"sha256: {hashlib.sha256(data).hexdigest()}",
             f"pages: {len(reader.pages)}"]
    lines += [f"meta {k}: {v}" for k, v in meta.items()]
    lines += ["--- outline ---"] + walk(reader.outline, reader)
    (a.outdir / "outline.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:6]), f"\noutline entries: {len(lines) - 6}")
    if a.pages:
        lo, hi = (int(x) for x in a.pages.split("-"))
        hi = min(hi, len(reader.pages))
        with (a.outdir / f"text_p{lo}-{hi}.txt").open("w", encoding="utf-8") as fh:
            for i in range(lo - 1, hi):
                fh.write(f"\n===== page {i + 1} =====\n")
                fh.write(reader.pages[i].extract_text() or "")
        print(f"wrote text for pages {lo}-{hi}")


if __name__ == "__main__":
    main()
