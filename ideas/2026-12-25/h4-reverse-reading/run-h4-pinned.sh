#!/usr/bin/env bash
# run-h4-pinned.sh — تشغيل H4 جوه البيئة المثبتة (ENV-h4.md).
# الاستخدام:  bash ideas/2026-12-25/h4-reverse-reading/run-h4-pinned.sh
set -euo pipefail

REPO="${H4_REPO:-$(cd "$(dirname "$0")/../../.." && pwd)}"
OUT="${H4_OUT:-/tmp/h4-pinned}"
PROTO_SRC="$REPO/ideas/2026-12-25/h4-reverse-reading/PROTOCOL-h4.md"
PROTO_DST="/downloads/PROTOCOL-h4.md"
EXPECT="e996843d04049cdb9f74fafcd7d14984db10e89c4c03d00e73bde4cb57d447d4"

echo "== فحص البيئة =="
python3 - <<'PY'
import sys
import numpy
ok_py = sys.version_info[:3] == (3, 10, 12)
ok_np = numpy.__version__ in ("1.26.4", "2.2.6")
print(f"python {sys.version.split()[0]}  numpy {numpy.__version__}  -> "
      f"{'داخل القيد' if ok_py and ok_np else 'بره القيد'}")
if not (ok_py and ok_np):
    raise SystemExit("البيئة بره القيد المسجل في ENV-h4.md — الهاش مش حجة بره القيد")
PY

export PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export H4_REPO="$REPO" H4_OUT="$OUT"
mkdir -p "$OUT" /downloads
cp "$PROTO_SRC" "$PROTO_DST"

echo "== prepare =="
python3 "$REPO/ideas/2026-12-25/h4-reverse-reading/h4_reverse.py" --prepare
echo "== null 0..9999 =="
python3 "$REPO/ideas/2026-12-25/h4-reverse-reading/h4_reverse.py" --null 0 9999
echo "== finalize =="
python3 "$REPO/ideas/2026-12-25/h4-reverse-reading/h4_reverse.py" --finalize

GOT="$(sha256sum "$OUT/result.json" | cut -d' ' -f1)"
echo "result.json sha256 = $GOT"
if [ "$GOT" = "$EXPECT" ]; then
  echo "مطابق للمنشور: $EXPECT"
else
  echo "مختلف عن المنشور. المتوقع $EXPECT" >&2
  exit 1
fi
