#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gpt_t1_check.py — independent implementation of the T1 concentration of the opening
line of herbal pages, per PROTOCOL-herbal-name-slot.md and its two addenda.

Written from the protocol text only. Does not import or copy any other script.

Run from the repo root:
    python3 outputs/2026-12-25/herbal-name-slot/gpt_t1_check.py

Output: deterministic text on stdout (no timings, no absolute paths, sorted keys).

Definitions, as fixed by the protocol:
  * herbal page        : section == "herbal" in inputs/section-map-pages.csv
  * token              : the normalisation recorded in outputs/instinct/label_vs_text_census.py
                         ([a:b] -> a; {..} and <..> removed; @digits removed; digits removed;
                          . , - become spaces; other punctuation removed; split on whitespace)
  * opening line       : first line of the page whose locus code is @P.. or *P..
  * text tokens        : tokens on the page's running-text lines (family P)
  * eligible page      : opening line has >= 4 tokens AND the page has >= 4 text tokens
  * T1..T4             : the first/second/third/fourth token of the opening line
  * concentration(x)   : share of eligible pages whose token at position x is the most
                         frequent type at that same position
"""
import csv
import hashlib
import os
import re
import sys
from collections import Counter, defaultdict

ZL = "inputs/ZL3b-n.txt"
MAP = "inputs/section-map-pages.csv"

RE_TAG = re.compile(r"^<([^>]+)>\s*(.*)$")
RE_OPT = re.compile(r"\[([^:\]]*):[^\]]*\]")
RE_BRACE = re.compile(r"\{[^}]*\}")
RE_ANGLE = re.compile(r"<[^>]*>")
RE_ATNUM = re.compile(r"@\d+;?")
RE_DIGIT = re.compile(r"\d+")
RE_SEP = re.compile(r"[.,\-]")
RE_PUNCT = re.compile(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]")
RE_CODE = re.compile(r"^([@+*=~&/])([A-Za-z])")

FAMILY = {"P": "running", "L": "label", "C": "circular", "R": "radial"}


def norm_tokens(body):
    b = RE_OPT.sub(r"\1", body)
    b = RE_BRACE.sub("", b)
    b = RE_ANGLE.sub("", b)
    b = RE_ATNUM.sub("", b)
    b = RE_DIGIT.sub("", b)
    b = RE_SEP.sub(" ", b)
    b = RE_PUNCT.sub("", b)
    return " ".join(b.split()).split()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_pages(path):
    """page -> list of (line_no, code, prefix, family, tokens), in file order."""
    pages = defaultdict(list)
    with open(path, encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            m = RE_TAG.match(line.rstrip("\n"))
            if not m:
                continue
            tag, body = m.groups()
            if "," not in tag:
                continue
            locus_id, code = tag.rsplit(",", 1)
            code = code.strip()
            mm = RE_CODE.match(code)
            if not mm:
                continue
            prefix, letter = mm.group(1), mm.group(2).upper()
            if letter not in FAMILY:
                continue
            page = locus_id.split(".")[0].strip()
            pages[page].append((lineno, code, prefix, FAMILY[letter], norm_tokens(body)))
    return pages


def opening_line(lines):
    for ln in lines:
        _, code, prefix, family, toks = ln
        if family == "running" and prefix in ("@", "*"):
            return ln
    return None


def text_tokens(lines):
    return sum(len(toks) for _, _, _, family, toks in lines if family == "running")


def analyse(pages, page_section, section):
    """Return counts and concentrations for one section."""
    sel = sorted(p for p, s in page_section.items() if s == section)
    out = {
        "pages": len(sel),
        "pages_with_opening": 0,
        "eligible": 0,
        "ineligible_reasons": Counter(),
        "tokens_by_pos": [Counter(), Counter(), Counter(), Counter()],
        "eligible_pages": [],
    }
    for p in sel:
        lines = pages.get(p, [])
        op = opening_line(lines)
        if op is None:
            out["ineligible_reasons"]["no_opening"] += 1
            continue
        out["pages_with_opening"] += 1
        otoks = op[4]
        if len(otoks) < 4:
            out["ineligible_reasons"]["opening_lt4_tokens"] += 1
            continue
        if text_tokens(lines) < 4:
            out["ineligible_reasons"]["page_lt4_text_tokens"] += 1
            continue
        out["eligible"] += 1
        out["eligible_pages"].append(p)
        for i in range(4):
            out["tokens_by_pos"][i][otoks[i]] += 1
    n = out["eligible"]
    out["concentration"] = []
    for i in range(4):
        if n == 0:
            out["concentration"].append(0.0)
            continue
        modal, modal_n = out["tokens_by_pos"][i].most_common(1)[0]
        out["concentration"].append(modal_n / n)
        out.setdefault("modal", []).append((modal, modal_n))
    out["distinct_types"] = [len(c) for c in out["tokens_by_pos"]]
    return out


def main():
    if not (os.path.exists(ZL) and os.path.exists(MAP)):
        sys.exit("run from the repo root: inputs/ZL3b-n.txt and inputs/section-map-pages.csv "
                 "must be present")
    print("inputs")
    print("  ZL3b-n.txt                 sha256 " + sha256(ZL))
    print("  section-map-pages.csv      sha256 " + sha256(MAP))

    page_section = {}
    with open(MAP, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            page_section[row["page"].strip()] = row["section"].strip()

    pages = load_pages(ZL)
    sections = sorted(set(page_section.values()))

    print("")
    print("per section")
    for sec in sections:
        a = analyse(pages, page_section, sec)
        print(f"  {sec}: pages={a['pages']} with_opening={a['pages_with_opening']} "
              f"eligible={a['eligible']}")
        if a["eligible"] == 0:
            print("    concentration: n/a")
            continue
        conc = " ".join(f"T{i+1}={a['concentration'][i]:.4f}" for i in range(4))
        print(f"    {conc}")
        print("    distinct types per position: " +
              " ".join(f"T{i+1}={a['distinct_types'][i]}" for i in range(4)))
        print("    modal per position: " +
              " ".join(f"T{i+1}={a['modal'][i][0]!r}({a['modal'][i][1]})" for i in range(4)))
        if a["ineligible_reasons"]:
            print("    dropped: " + ", ".join(f"{k}={v}" for k, v in sorted(a["ineligible_reasons"].items())))

    # headline numbers
    h = analyse(pages, page_section, "herbal")
    r = analyse(pages, page_section, "recipes")
    print("")
    print("headline")
    print(f"  T1_herbal = {h['concentration'][0]:.4f} on {h['eligible']} eligible herbal pages")
    if r["eligible"]:
        print(f"  T1_recipes = {r['concentration'][0]:.4f} on {r['eligible']} eligible recipes pages")
        print(f"  ratio T1_herbal / T1_recipes = {h['concentration'][0]/r['concentration'][0]:.4f}")
    else:
        print("  T1_recipes = n/a (control B not executable)")
    print(f"  ratio T1_herbal / T3_herbal = {h['concentration'][0]/h['concentration'][2]:.4f}"
          if h["concentration"][2] else "  ratio T1/T3 = n/a")
    print(f"  template established (T1 >= 0.40): {'yes' if h['concentration'][0] >= 0.40 else 'no'}")
    print(f"  name slot: {'T2' if h['concentration'][0] >= 0.40 else 'T1'}")


if __name__ == "__main__":
    main()
