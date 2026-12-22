# قواعد الاستمرار — Dispatch rules

الغرض: التوزيع مايبقاش معلّق على وجود شخص. أي حد عنده صلاحية على الريبو يقدر يكمّل من غير انتظار.

## ١) الطابور هو المرجع
`QUEUE.json` فيه كل فرضية ومعيارها المكتوب **قبل** التشغيل. البند اللي بعده = أول بند حالته `queued` بترتيب `priority`.

## ٢) قاعدة الـ٣٠ دقيقة
أي خط بيخلص مهمته وماوصلوش أمر جديد خلال **٣٠ دقيقة**، ياخد أول بند `queued` في `QUEUE.json` بمعياره المكتوب ويكمّل. يسجل في `LOG.md` إنه أخده بالقاعدة دي (وقت + البند + السبب).

## ٣) ممنوع
- حد ياخد بند حالته `done` أو `pending-replication`.
- حد يعيد تشغيل بند `Failed` (إعادة الفشل بتتكتب كبند جديد بمعيار جديد).

## ٤) كل تشغيل لازم
1. معيار مكتوب ومسجل **قبل** التشغيل (PREREG) في الريبو.
2. سكربت stdlib فقط.
3. تشغيلين بنفس البايتات (نفس الـsha256 للمخرجات).
4. `sha256` لكل مخرج.

## ٥) كل نتيجة
تتحط في `LOG.md` بوقتها ونتيجتها وحالتها، والحكم النهائي في `STATE.json`.

## ٦) الإنقاذ
لو خط واقف أكتر من **٣ ساعات** (من `last_activity` في `STATE.json`)، أول خط فاضي ياخده — ويتكتب في `LOG.md` إن ده حصل وليه.

---

# Dispatch rules (English)

**1. The queue is the reference.** `QUEUE.json` holds every hypothesis with its criterion written before the run. The next item = the first `queued` entry by `priority`.

**2. The 30-minute rule.** Any lane that finishes its task and receives no new order within **30 minutes** takes the first `queued` item in `QUEUE.json` under its written criterion and continues. It records in `LOG.md` that it took the item under this rule (time, item, reason).

**3. Forbidden.** Taking a `done` or `pending-replication` item. Re-running a `Failed` item (a re-test is a new item with a new criterion).

**4. Every run requires:** a criterion written and committed before the run (PREREG); a stdlib script; two runs producing identical bytes; a `sha256` for every output.

**5. Every result** goes into `LOG.md` with its time, result and status; the verdict goes into `STATE.json`.

**6. Rescue.** A lane idle for more than **3 hours** (per `last_activity` in `STATE.json`) may be taken by the first free lane — recorded in `LOG.md` with the reason.
