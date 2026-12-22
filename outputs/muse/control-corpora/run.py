#!/usr/bin/env python3
"""H5 control corpora: Linear B (DAMOS), Cypriot (IG XV 1 telota), Akkadian (ORACC SAAo C-ATF)."""
import json, re, time, urllib.request, urllib.parse, hashlib, collections, statistics, os
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "raw"); os.makedirs(RAW, exist_ok=True)
UA = {"User-Agent": "muse-h5-control-corpora/1.0 (research; NoraaMahdy/voynich-research)"}
EDITORIAL = {"mut","vac","inf","sup","lat","deest","reliqua","pars","sine","numero","vacat","mutila","inferius","superius"}
SYL = re.compile(r"^[a-z][a-z0-9]*(-[a-z][a-z0-9]*)*$")

def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={**UA, **({"Content-Type":"application/json"} if data else {})})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except Exception:
            if i == 3: raise
            time.sleep(2*(i+1))

def clean_tokens(text):
    out = []
    for tok in re.split(r"\s+", text):
        tok = tok.strip(".,;:[]()<>!?\"'«»|/\\")
        tok = re.sub(r"[\[\]<>]", "", tok)
        if SYL.match(tok) and tok not in EDITORIAL and any(c.isalpha() for c in tok):
            out.append(tok)
    return out

# --- Linear B: DAMOS ---
def linearb():
    path = os.path.join(RAW, "damos-corpus.json")
    d = json.load(open(path))
    docs = d["documents"]
    words = []
    for it in docs: words += clean_tokens(it.get("content") or it.get("transliteration") or "")
    return words, {"documents": len(docs), "source_file_sha256": "eab9ccdfc4324b62f015bccd5e3f917f256cab8c058840842127eadecfbca2d2"}

# --- Cypriot: IG XV 1 telota ---
def cypriot():
    import unicodedata, glob
    words, docs = [], 0
    for p in sorted(glob.glob(os.path.join(RAW, "igxml", "*.xml"))):
        try: root = ET.parse(p).getroot()
        except Exception: continue
        txt = [" ".join(e.itertext()) for e in root.iter()
               if e.tag.rsplit("}",1)[-1] == "div" and e.get("type") == "edition"]
        if not txt: continue
        docs += 1
        t = unicodedata.normalize("NFKD", " ".join(txt).lower())
        t = "".join(c for c in t if not unicodedata.combining(c))
        for tok in re.split(r"\s+", t):
            tok = tok.strip(".,;:[]()<>|/\u2014\u2013-")
            if re.match(r"^[a-z][a-z0-9]*(-[a-z][a-z0-9]*)+$", tok): words.append(tok)
    return words, {"inscriptions_with_edition": docs, "fetched_range": "IG XV 1, 1-420"}

# --- Akkadian: ORACC SAAo C-ATF ---
def akkadian():
    words, files = [], []
    for n in list(range(1, 22)) + ["s2"]:
        name = f"saao-saa{n:02d}.catf" if isinstance(n, int) else "saao-saas2.catf"
        path = os.path.join(RAW, name)
        if not os.path.exists(path):
            try:
                data = get(f"https://raw.githubusercontent.com/oracc/catf/master/{name}")
                open(path, "wb").write(data)
            except Exception as e:
                print("akk skip", name, e); continue
        files.append(name)
        for line in open(path, encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line or line[0] in "&$#@": continue
            line = re.sub(r"^\d+\.\s*", "", line)
            line = re.sub(r"\{[^}]*\}", "", line)          # determinatives
            line = re.sub(r"#.*$", "", line)
            for tok in line.split():
                tok = tok.strip(".,;:[]()<>!?\"'")
                tok = re.sub(r"[\[\]<>#]", "", tok).lower()
                tok = tok.replace("š","sz").replace("ṣ","s,").replace("ṭ","t,")
                tok = re.sub(r"[0-9]+$", "", tok) if "-" not in tok else tok
                if SYL.match(tok) and "-" in tok or (SYL.match(tok) and len(tok) > 2):
                    if not tok.isdigit(): words.append(tok)
    return words, {"catf_files": files}

def stats(words):
    lens = [w.count("-")+1 for w in words]
    inv = collections.Counter(s for w in words for s in w.split("-"))
    dist = collections.Counter(lens)
    return {"words": len(words), "symbols": sum(lens), "inventory": len(inv),
            "mean_word_len_syllables": round(statistics.mean(lens), 4) if lens else None,
            "median_word_len": statistics.median(lens) if lens else None,
            "length_distribution": {str(k): dist[k] for k in sorted(dist)},
            "top_symbols": inv.most_common(15)}

def voynich():
    p = os.path.expanduser("~/workspace/voynich/test13/ZL3b-n.txt")
    words = []
    for line in open(p, encoding="utf-8", errors="replace"):
        if line.startswith("#") or not line.strip(): continue
        line = re.sub(r"^<[^>]*>", "", line)
        line = re.sub(r"[!*?]", "", line)
        for tok in re.split(r"[.,;=]", line):
            tok = re.sub(r"[<>\[\]{}]", "", tok).strip()
            if len(tok) >= 2 and tok.isalpha(): words.append(tok)
    lens = [len(w) for w in words]
    chars = collections.Counter(c for w in words for c in w)
    dist = collections.Counter(lens)
    return {"words": len(words), "symbols_chars": sum(lens), "inventory_chars": len(chars),
            "mean_word_len_chars": round(statistics.mean(lens), 4),
            "median_word_len": statistics.median(lens),
            "length_distribution": {str(k): dist[k] for k in sorted(dist) if k <= 12}}

SOURCES = {
 "linearb": ("DAMOS — Database of Mycenaean at Oslo (F. Aurora, University of Oslo)",
             "https://damos.hf.uio.no via pyaegean release asset https://github.com/ryanpavlicek/pyaegean/releases/download/damos-corpus-v2/damos-corpus.json (decoded from DAMOS public ajax API, generated 2026-06-11)",
             "CC BY-NC-SA 4.0"),
 "cypriot": ("Inscriptiones Graecae XV 1, Berlin-Brandenburg Academy of Sciences and Humanities (telota)",
             "https://telota.bbaw.de/ig/api/xml/IG XV 1, <n> for n=1..420 (EpiDoc XML, edition div)",
             "CC BY 4.0"),
 "akkadian": ("ORACC SAAo (State Archives of Assyria online), C-ATF transliterations, oracc/catf repository",
              "https://raw.githubusercontent.com/oracc/catf/master/saao-saa<nn>.catf ; downloads page https://oracc.museum.upenn.edu/saao/SAAoDownloads/index.html",
              "CC0 / Public Domain (per SAAo Downloads page)"),
}

if __name__ == "__main__":
    import datetime
    today = datetime.date.today().isoformat()
    result = {"date": today, "languages": {}}
    for lang, fn in [("linearb", linearb), ("cypriot", cypriot), ("akkadian", akkadian)]:
        words, extra = fn()
        fname = f"{lang}.txt"
        path = os.path.join(BASE, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(words) + "\n")
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        st = stats(words)
        src, url, lic = SOURCES[lang]
        verdict = "صالح كضابط" if st["words"] >= 1000 else "غير صالح + السبب: عدد كلمات أقل من 1000"
        result["languages"][lang] = {"file": fname, "sha256": sha, "source": src, "url": url,
                                     "license": lic, "download_date": today, **extra, **st, "verdict": verdict}
        print(lang, st["words"], st["inventory"], verdict, flush=True)
    result["voynich_ZL3b"] = voynich()
    json.dump(result, open(os.path.join(BASE, "summary.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(result["voynich_ZL3b"], ensure_ascii=False))
