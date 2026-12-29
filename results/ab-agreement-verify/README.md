# ab-agreement-verify — كيف تشغّل التحقق من كلون نضيف

الملفات في المجلد ده هي نفسها اللي اتحقق منها، والصور الأربع اللي السكربت بيقراها بقت جواه في `inputs/` عشان الفرع يبقى مكتفي بذاته.

## الأمر الواحد

من جذر المستودع بعد كلون نضيف للفرع `letters-ab-diagnosis-verify-20261229`:

```bash
cd letters-a-20261228 && python3 ../results/ab-agreement-verify/ab_verify.py letters.csv letters-b.csv --imgdir ../results/ab-agreement-verify/inputs --json /tmp/ab-verify-out.json
```

بيطبع نفس الأرقام المنشورة (662 زوج، 198 اتفاق، 0.2991) ويكتب الـJSON في `/tmp/ab-verify-out.json`.

**مهم:** لازم يتشغّل من جوّه `letters-a-20261228/`، لأن السكربت بيقرا `boxes.csv` من مجلد العمل الحالي لبناء حدود الأسطر. لو شغّلته من جذر المستودع بيرمي `ValueError: v cannot be empty`.

## الصور الأربع في `inputs/`

| الملف | sha256 |
|---|---|
| `inputs/f21r.jpg` | `0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88` |
| `inputs/f39r.jpg` | `c86b9bc0182e1385136465d92ce9c43f31320bfab55d7b2e87e1ea81a7330bf0` |
| `inputs/f55v.jpg` | `0e9b1dac025cad189bc7258f41fb8cafc6fcff70f9c4e5bb4f85c9bb79ad5a80` |
| `inputs/f5v.jpg` | `c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40` |

الأربعة منسوخة حرفيًا من الفرع `protocol-boxes-20261228` (رأسه `86d620e`)، المسار `ideas/2026-12-28/heldout-20-lines-boxes/`، والهاشات مطابقة للأسطر اللي في `HASHES.txt`.

## اللي مش جزء من التحقق

`VERIFY-ab-agreement-2026-12-29.md` هو التقرير الأصلي، وهاشه مسجّل في `HASHES.txt` (مع `ab_verify.py` و`ab-verify.json`). الملف ده (README) إضافة تنظيمية بس: بيقول إزاي تشغّل التحقق من كلون نضيف، وهو **مش** جزء من التحقق نفسه ومش داخل في أي هاش مسجّل.
