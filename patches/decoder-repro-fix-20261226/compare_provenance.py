"""Run one language comparison and write the parameters next to the number.

`voynichlab compare` writes the score but not the settings that produced it, so a
number cannot be traced back to a run. This wrapper calls the same function
(fit_language_mapping) unchanged and adds a `provenance` block to
comparison_<iso>.json: steps, seed, max_source_symbols, n-gram weights, the holdout
rule, sha256 of the glyph sequence and every corpus file, the Python and code
version, the exact command, and the result of an optional repeat run.

Determinism requirement: voynichlab/compare.py must sort the JS keys (commit
18636de). With set order the float sum varies per process and the annealing path
can diverge.

Usage:
  python prepared/compare_provenance.py --language-id kat --corpora prepared/corpora \
      --glyph-sequences prepared/glyph_sequences.csv --output runs/kat --steps 2000 --repeat 2
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voynichlab.compare import fit_language_mapping  # noqa: E402

TEXT_SUFFIXES = {".txt", ".text", ".tsv"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def code_version() -> dict:
    info = {"package_version": None, "git_commit": None, "git_dirty": None}
    try:
        sys.path.insert(0, str(ROOT))
        from voynichlab import __version__  # type: ignore
        info["package_version"] = __version__
    except Exception:
        pass
    try:
        info["git_commit"] = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                            capture_output=True, text=True, check=True).stdout.strip()
        info["git_dirty"] = bool(subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"],
                                                capture_output=True, text=True, check=True).stdout.strip())
    except Exception:
        pass
    return info


def corpus_files(root: Path, language_id: str) -> list[Path]:
    for candidate in (root / language_id, root / language_id.replace(":", "_")):
        if candidate.exists():
            return sorted(p for p in candidate.rglob("*") if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES)
    return []


NUMERIC = ("training_js_divergence", "held_out_js_divergence",
           "random_untrained_mapping_baseline_mean")


def run_once(language_id: str, paths: list[Path], glyphs: Path, out: Path,
             steps: int, seed: int, max_symbols: int) -> dict:
    return fit_language_mapping(language_id, paths, glyphs, out, steps=steps,
                                max_source_symbols=max_symbols, seed=seed)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--language-id", required=True)
    parser.add_argument("--corpora", default="prepared/corpora")
    parser.add_argument("--glyph-sequences", default="prepared/glyph_sequences.csv")
    parser.add_argument("--output", required=True)
    parser.add_argument("--steps", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--max-source-symbols", type=int, default=128)
    parser.add_argument("--repeat", type=int, default=1, help="run this many times and require identical numbers")
    args = parser.parse_args()

    corpora = Path(args.corpora).resolve()
    glyphs = Path(args.glyph_sequences).resolve()
    paths = corpus_files(corpora, args.language_id)
    if not paths:
        raise SystemExit(f"no corpus files under {corpora / args.language_id}")
    out = Path(args.output).resolve()
    out.mkdir(parents=True, exist_ok=True)

    first = run_once(args.language_id, paths, glyphs, out, args.steps, args.seed, args.max_source_symbols)
    repeats = []
    for index in range(2, max(2, args.repeat + 1)):
        extra = run_once(args.language_id, paths, glyphs, out / f"_repeat{index}",
                         args.steps, args.seed, args.max_source_symbols)
        repeats.append({key: extra[key] for key in NUMERIC})

    identical = all(all(r[key] == first[key] for key in NUMERIC) for r in repeats)
    report_path = out / f"comparison_{args.language_id.replace(':', '_')}.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["provenance"] = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "command": " ".join(["python"] + [str(Path(p)) for p in sys.argv]),
        "steps": args.steps,
        "seed": args.seed,
        "max_source_symbols": args.max_source_symbols,
        "ngram_weights": {1: 0.15, 2: 0.35, 3: 0.50},
        "ngram_max_unique": 20000,
        "holdout_rule": "sorted page ids, every 5th page held out",
        "glyph_sequences": {"path": str(glyphs), "sha256": sha256(glyphs)},
        "corpora": [{"path": str(p), "sha256": sha256(p)} for p in paths],
        "python": platform.python_version(),
        "platform": platform.platform(),
        "code": code_version(),
        "repeat_runs": len(repeats),
        "repeat_identical": identical,
        "determinism_note": "requires sorted JS keys in voynichlab/compare.py (commit 18636de); "
                            "with set order the float sum and the annealing path vary per process",
    }
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"language_id": args.language_id, "steps": args.steps, "seed": args.seed,
                      "held_out_js_divergence": first["held_out_js_divergence"],
                      "training_js_divergence": first["training_js_divergence"],
                      "repeat_identical": identical, "report": str(report_path)}, ensure_ascii=False))
    if repeats and not identical:
        raise SystemExit("repeat run produced a different number: not reproducible")


if __name__ == "__main__":
    main()
