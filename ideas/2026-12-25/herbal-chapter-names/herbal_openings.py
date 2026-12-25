#!/usr/bin/env python3
"""herbal_openings.py — جرد افتتاحيات الشابترات الهيربالية (جرد وصفي فقط، بلا حكم).

الخطوة ١ من خطة الاسم. بتطلّع جدول: كل صفحة هيربالية، أول سطر متن فيها، وأول ٣ كلمات فيه.
مفيش إحصائية ومفيش حكم في السكربت ده.

  python3 ideas/2026-12-25/herbal-chapter-names/herbal_openings.py --md-out OUT.md --json-out OUT.json

المدخلات: inputs/ZL3b-n.txt + inputs/section-map-pages.csv
تعريف التوكن: نفس قواعد outputs/instinct/label_vs_text_census.py (نفس تعريف الإحصاء المرجعي).
"""
import argparse, csv, hashlib, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ZL = os.path.join(REPO, "inputs", "ZL3b-n.txt")
SEC = os.path.join(REPO, "inputs", "section-map-pages.csv")


def norm(body):
    b = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    b = re.sub(r"\{[^}]*\}", "", b)
    b = re.sub(r"<[^>]*>", "", b)
    b = re.sub(r"@\d+;?", "", b)
    b = re.sub(r"\d+", "", b)
    b = re.sub(r"[.,\-]", " ", b)
    b = re.sub(r"[!?;:'\"()\[\]{}%$&*+=_/\\|~^#]", "", b)
    return " ".join(b.split()).split()


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md-out", default=None)
    ap.add_argument("--json-out", default=None)
    a = ap.parse_args()

    rows = list(csv.DictReader(open(SEC, encoding="utf-8")))
    order = {}
    herbal = []
    for i, r in enumerate(rows):
        if r["section"] == "herbal":
            herbal.append(r["page"])
            order[r["page"]] = i

    prose = {}          # page -> list of (locus, code, tokens)
    for line in open(ZL, encoding="utf-8", errors="replace"):
        m = re.match(r"^<([^>]+)>\s*(.*)$", line.rstrip("\n"))
        if not m:
            continue
        tag, body = m.groups()
        parts = tag.split(",")
        if len(parts) < 2:
            continue
        page = parts[0].split(".")[0]
        code = parts[1]
        if len(code) < 2 or code[1] != "P":
            continue
        prose.setdefault(page, []).append((parts[0], code, norm(body)))

    out = []
    for page in herbal:
        lines = prose.get(page, [])
        opening = next((l for l in lines if l[1][:1] in ("@", "*")), None)
        out.append(dict(
            page=page,
            map_order=order[page],
            opening_locus=opening[0] if opening else None,
            opening_code=opening[1] if opening else None,
            first_tokens=opening[2][:3] if opening else [],
            prose_lines=len(lines),
            prose_tokens=sum(len(l[2]) for l in lines),
        ))

    payload = dict(
        inputs={"ZL3b-n.txt": sha(ZL), "section-map-pages.csv": sha(SEC)},
        herbal_pages=len(herbal),
        pages_with_opening=sum(1 for r in out if r["opening_locus"]),
        pages_without_opening=[r["page"] for r in out if not r["opening_locus"]],
        rows=out,
    )
    if a.json_out:
        json.dump(payload, open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = ["# افتتاحيات الشابترات الهيربالية — جرد وصفي (بلا حكم)", "",
          f"- صفحات هيربالية: {payload['herbal_pages']} · منها بسطر متن افتتاحي: {payload['pages_with_opening']}",
          "", "| # | الصفحة | السطر | الكود | أول ٣ كلمات | أسطر المتن | توكنات المتن |", "|---|---|---|---|---|---|---|"]
    for r in out:
        md.append(f"| {r['map_order']} | {r['page']} | {r['opening_locus'] or '—'} | {r['opening_code'] or '—'} | "
                  f"{' '.join(r['first_tokens']) or '—'} | {r['prose_lines']} | {r['prose_tokens']} |")
    text = "\n".join(md) + "\n"
    if a.md_out:
        open(a.md_out, "w", encoding="utf-8").write(text)
    print(f"herbal pages {payload['herbal_pages']}, with opening {payload['pages_with_opening']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
