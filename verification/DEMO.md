# DEMO — تشغيل حقيقي على حزمة exec_code

الأداة اتشغلت على مخرجات حزمة `exec_code` الموجودة على فرع `exec-code-20261226`، من غير أي تعديل في الحزمة.

- الأمر اللي بيتحقق منه: `python3 exec_code/pipeline.py compare` (المرحلة ٦: المقارنة اللغوية، بترفض لحد ما البوابة تعدّي).
- المدخلات: `exec_code/pipeline.py` (بصمة `221f568b…f0676`) و`exec_code/out/gate.json` (بصمة `f217699f…a914b`)، الاتنين من الفرع زي ما هما.
- البيئة: Python 3.10.12 · numpy 2.2.6 · scipy 1.15.3 · Pillow 12.3.0 (نفس `exec_code/requirements.txt`).
- التشغيل من كلون نضيف للفرع نفسه (`git clone --filter=blob:none --sparse --branch verification-harness-20261226`).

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
    {
      "what": "command safety",
      "ok": true,
      "detail": "no blocked pattern matched"
    },
    {
      "what": "isolation",
      "ok": true,
      "detail": "not a sandbox: writes outside the temporary directory are not prevented; the temporary tree and the claim root are compared before and after the run, so such a change is reported after it happened"
    },
    {
      "what": "input: exec_code/pipeline.py",
      "ok": true,
      "detail": "sha256 matches 221f568b2e6f54ce0f3bc5325738651e0bb601e87688b93639acf5bf0d5f0676"
    },
    {
      "what": "input: exec_code/out/gate.json",
      "ok": true,
      "detail": "sha256 matches f217699fc3e350b03d4bb731e3804068ce3f464ce0e1a635bb3028157f1a914b"
    },
    {
      "what": "command policy",
      "ok": true,
      "detail": "runs the script 'exec_code/pipeline.py' from the claim, no inline code"
    },
    {
      "what": "run command",
      "ok": true,
      "detail": "exit code 3 as expected in /tmp/verify_claim_hvt2gn2s (0.33s)"
    },
    {
      "what": "sandbox tree",
      "ok": true,
      "detail": "only the declared outputs changed"
    },
    {
      "what": "claim root unchanged",
      "ok": true,
      "detail": "nothing under the claim root changed"
    },
    {
      "what": "output: exec_code/out/refusal.json",
      "ok": false,
      "detail": "sha256 mismatch: recorded 020f0129a6a21b92d4f4448ee6dc0772e534bff038126ad739e56a667bf00df3, produced 418ad791dfb46adb44e0524eec79b1c98e8a965755a070b7f0a54fc6ba7d6dbe"
    },
    {
      "what": "determinism: exec_code/out/refusal.json",
      "ok": true,
      "detail": "two runs produced the same bytes (418ad791dfb4), so the recorded hash is wrong or the environment differs"
    }
  ]
}
```

كود الخروج: **3**.

**السبب:** الملف المرفوع على الفرع قديم. `out/refusal.json` على الفرع فيه `"accuracy": 0.025`، لكن `out/gate.json` على نفس الفرع فيه `accuracy: 0.075` (٣ سطور مطابقة من ٤٠، وده اللي `exec_code/README.md` §٣ بيكتبه). إعادة تشغيل المرحلة من `gate.json` الحالي بتطلع 0.075، وبنفس البايتات في كل تشغيل (الأداة أعادت التشغيل مرة تانية وأكدت إن الفرق مش عشوائي). يعني الرفض نفسه صح، لكن الملف المسجّل اتكتب قبل ما البوابة تتشغّل تاني.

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
    {
      "what": "command safety",
      "ok": true,
      "detail": "no blocked pattern matched"
    },
    {
      "what": "isolation",
      "ok": true,
      "detail": "not a sandbox: writes outside the temporary directory are not prevented; the temporary tree and the claim root are compared before and after the run, so such a change is reported after it happened"
    },
    {
      "what": "input: exec_code/pipeline.py",
      "ok": true,
      "detail": "sha256 matches 221f568b2e6f54ce0f3bc5325738651e0bb601e87688b93639acf5bf0d5f0676"
    },
    {
      "what": "input: exec_code/out/gate.json",
      "ok": true,
      "detail": "sha256 matches f217699fc3e350b03d4bb731e3804068ce3f464ce0e1a635bb3028157f1a914b"
    },
    {
      "what": "command policy",
      "ok": true,
      "detail": "runs the script 'exec_code/pipeline.py' from the claim, no inline code"
    },
    {
      "what": "run command",
      "ok": true,
      "detail": "exit code 3 as expected in /tmp/verify_claim_6pheu114 (0.34s)"
    },
    {
      "what": "sandbox tree",
      "ok": true,
      "detail": "only the declared outputs changed"
    },
    {
      "what": "claim root unchanged",
      "ok": true,
      "detail": "nothing under the claim root changed"
    },
    {
      "what": "output: exec_code/out/refusal.json",
      "ok": true,
      "detail": "sha256 matches 418ad791dfb46adb44e0524eec79b1c98e8a965755a070b7f0a54fc6ba7d6dbe"
    }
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

## ٣) الثغرات التلاتة بعد الإصلاح

تلات ادعاءات صغيرة، كل واحد بيعمل الثغرة اللي ميوز لقيتها، وكلهم اتشغلوا على نفس نسخة الأداة:

### ٣.١ `root` بيطلع برّه مجلد الادعاء

ادعاء فيه `"root": "../.."` (من `/tmp/vuln` بيحل على `/`):

```
python3 verification/verify_claim.py --claim /tmp/vuln/claim-root-escape.json   # exit 3
```

```json
{
  "claim": "root escape probe",
  "status": "FAIL",
  "checks": [
    {
      "what": "claim shape and paths",
      "ok": false,
      "detail": "root '../..' resolves to /, which is outside the claim directory /tmp/vuln and outside its repository"
    }
  ]
}
```

### ٣.٢ كود مضمّن بيكتب بمسار مطلق

ادعاء أمره `python3 -c "open('/tmp/vuln-escape.txt','w').write('x')"`:

```
python3 verification/verify_claim.py --claim /tmp/vuln/claim-inline-code.json   # exit 3
```

```json
{
  "claim": "inline code probe",
  "status": "FAIL",
  "checks": [
    {
      "what": "command safety",
      "ok": true,
      "detail": "no blocked pattern matched"
    },
    {
      "what": "isolation",
      "ok": true,
      "detail": "not a sandbox: writes outside the temporary directory are not prevented; the temporary tree and the claim root are compared before and after the run, so such a change is reported after it happened"
    },
    {
      "what": "command policy",
      "ok": false,
      "detail": "inline code is not allowed ('-c'): the command must run a script file from the claim"
    }
  ]
}
```

`/tmp/vuln-escape.txt` مش موجود بعد التشغيل، لأن الأمر ما اشتغلش أصلًا.

### ٣.٣ ادعاء من غير أي مخرج

```
python3 verification/verify_claim.py --claim /tmp/vuln/claim-no-outputs.json   # exit 3
```

```json
{
  "claim": "no outputs probe",
  "status": "FAIL",
  "checks": [
    {
      "what": "claim shape and paths",
      "ok": false,
      "detail": "claim has no outputs: there is nothing to verify, so it cannot pass"
    }
  ]
}
```

## الخلاصة

- المرحلة ٦ بتشتغل زي ما هي مكتوبة: بترفض (exit 3) وبتكتب `out/refusal.json` بنفس البايتات كل مرة. الحكم `FAIL` على البوابة (0.075 < 0.80) سلوك مقصود، مش خطأ في التشغيل.
- الفرق بين التشغيلين هو بصمة الملف المرفوع، مش رقم البوابة: `out/refusal.json` على الفرع متأخر عن `out/gate.json` (0.025 مقابل 0.075). يحتاج يتكتب من جديد، أو يتشال من الفرع.
- الاختبارات: `python3 verification/test_verify_claim.py -v` ← **17 اختبار، كلهم OK**، منهم واحد لكل ثغرة من التلاتة.
- الحد الحقيقي: الأداة مش عزل. مش بتمنع كتابة برّه المجلد المؤقت؛ بتكتشف التغيير في شجرة المجلد المؤقت وفي مجلد الادعاء بس، وبعد وقوعه. السطر ده مكتوب في كل مخرج تحت `checks` ← `isolation`.
