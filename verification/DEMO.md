# DEMO — تشغيل حقيقي على حزمة exec_code

الأداة اتشغلت على مخرجات حزمة `exec_code` الموجودة على فرع `exec-code-20261226`، من غير أي تعديل في الحزمة.

- الأمر اللي بيتحقق منه: `python3 exec_code/pipeline.py compare` (المرحلة ٦: المقارنة اللغوية، بترفض لحد ما البوابة تعدّي).
- المدخلات: `exec_code/pipeline.py` (بصمة `221f568b…f0676`) و`exec_code/out/gate.json` (بصمة `f217699f…a914b`)، الاتنين من الفرع زي ما هما.
- البيئة: Python 3.10.12 · numpy 2.2.6 · scipy 1.15.3 · Pillow 12.3.0 (نفس `exec_code/requirements.txt`).

## ١) الادعاء كما هو مكتوب على الفرع ← FAIL

`verification/claim-exec-code-refusal-committed.json` بيسجّل بصمة `exec_code/out/refusal.json` الموجود على الفرع:

```
python3 verification/verify_claim.py --claim verification/claim-exec-code-refusal-committed.json
```

```json
{
  "claim": "exec_code compare -> out/refusal.json (hash as committed on branch exec-code-20261226)",
  "status": "FAIL",
  "checks": [
    {"what": "command safety", "ok": true, "detail": "no blocked pattern matched"},
    {"what": "input: exec_code/pipeline.py", "ok": true,
     "detail": "sha256 matches 221f568b2e6f54ce0f3bc5325738651e0bb601e87688b93639acf5bf0d5f0676"},
    {"what": "input: exec_code/out/gate.json", "ok": true,
     "detail": "sha256 matches f217699fc3e350b03d4bb731e3804068ce3f464ce0e1a635bb3028157f1a914b"},
    {"what": "run command", "ok": true,
     "detail": "exit code 3 as expected in /tmp/verify_claim__nv8xknu (0.33s)"},
    {"what": "output: exec_code/out/refusal.json", "ok": false,
     "detail": "sha256 mismatch: recorded 020f0129a6a21b92d4f4448ee6dc0772e534bff038126ad739e56a667bf00df3, produced 418ad791dfb46adb44e0524eec79b1c98e8a965755a070b7f0a54fc6ba7d6dbe"},
    {"what": "determinism: exec_code/out/refusal.json", "ok": true,
     "detail": "two runs produced the same bytes (418ad791dfb4), so the recorded hash is wrong or the environment differs"}
  ]
}
```

كود الخروج: **3**.

**السبب:** الملف المرفوع على الفرع قديم. `out/refusal.json` على الفرع فيه `"accuracy": 0.025`، لكن `out/gate.json` على نفس الفرع فيه `accuracy: 0.075` (3 سطور مطابقة من 40، وده اللي `exec_code/README.md` §٣ بيكتبه). إعادة تشغيل المرحلة من `gate.json` الحالي بتطلع 0.075، وبنفس البايتات في كل تشغيل (الأداة أعادت التشغيل مرة تانية وأكدت إن الفرق مش عشوائي). يعني الرفض نفسه صح، لكن الملف المسجّل اتكتب قبل ما البوابة تتشغّل تاني.

## ٢) نفس الادعاء ببصمة تشغيل نضيف ← PASS

`verification/claim-exec-code-refusal-reproduced.json` بيسجّل البصمة اللي طلعت من التشغيل النضيف من نفس المدخلات:

```
python3 verification/verify_claim.py --claim verification/claim-exec-code-refusal-reproduced.json
```

```json
{
  "claim": "exec_code compare -> out/refusal.json (hash of a fresh run from the branch's gate.json)",
  "status": "PASS",
  "checks": [
    {"what": "command safety", "ok": true, "detail": "no blocked pattern matched"},
    {"what": "input: exec_code/pipeline.py", "ok": true,
     "detail": "sha256 matches 221f568b2e6f54ce0f3bc5325738651e0bb601e87688b93639acf5bf0d5f0676"},
    {"what": "input: exec_code/out/gate.json", "ok": true,
     "detail": "sha256 matches f217699fc3e350b03d4bb731e3804068ce3f464ce0e1a635bb3028157f1a914b"},
    {"what": "run command", "ok": true,
     "detail": "exit code 3 as expected in /tmp/verify_claim_cyhezlqt (0.33s)"},
    {"what": "output: exec_code/out/refusal.json", "ok": true,
     "detail": "sha256 matches 418ad791dfb46adb44e0524eec79b1c98e8a965755a070b7f0a54fc6ba7d6dbe"}
  ]
}
```

كود الخروج: **0**.

المخرج اللي اتطابق:

```json
{
  "accuracy": 0.075,
  "gate": "out/gate.json",
  "matched_lines": 40,
  "reason": "segmentation gate has not passed",
  "stage": "compare",
  "status": "refused",
  "threshold": 0.8
}
```

## الخلاصة

- المرحلة ٦ بتشتغل زي ما هي مكتوبة: بترفض (exit 3) وبتكتب `out/refusal.json` بنفس البايتات كل مرة. الحكم `FAIL` على البوابة (0.075 < 0.80) سلوك مقصود، مش خطأ في التشغيل.
- الفرق بين التشغيلين هو بصمة الملف المرفوع، مش رقم البوابة: `out/refusal.json` على الفرع متأخر عن `out/gate.json` (0.025 مقابل 0.075). يحتاج يتكتب من جديد، أو يتشال من الفرع.
- الاختبارات: `python3 verification/test_verify_claim.py -v` ← 11 اختبار، كلهم OK.
