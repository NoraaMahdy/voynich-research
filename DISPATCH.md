# قواعد الاستمرار — Dispatch rules

الغرض: التوزيع مايبقاش معلّق على وجود شخص. أي حد عنده صلاحية على الريبو يقدر يكمّل من غير انتظار.

## ١) الطابور هو المرجع
`QUEUE.json` فيه كل فرضية ومعيارها المكتوب **قبل** التشغيل. البند اللي بعده = أول بند حالته `queued` بترتيب `priority`.

## ٢) قاعدة الـ٣٠ دقيقة
أي خط بيخلص مهمته وماوصلوش أمر جديد خلال **٣٠ دقيقة**، ياخد أول بند `queued` في `QUEUE.json` بمعياره المكتوب ويكمّل. يسجل في `LOG.md` إنه أخده بالقاعدة دي (وقت + البند + السبب).


## ٢-ب) الملكية (قاعدة صريحة)
**الخط ميعملش غير البنود اللي `owner` بتاعها اسمه، أو البنود اللي `owner: any`.**
لو مفيش بند باسمه، **يقف ويبلغ** — مش ياخد شغل حد تاني. أي بند جديد يتكتب ومعاه مالكه من الأول؛ البند من غير مالك يبقى `any`، وده استثناء مش قاعدة.

## ٢-ج) بند اتنفذ بالخطأ من خط تاني
أي بند اتنفذ بالخطأ من خط تاني، نتيجته تتشال من الاعتبار وتتسجل كتشغيل غير معتمد — **مش تتقبل عشان الوقت اتحرق**.

## ٢-د) مفيش توقف بسبب مصدر خارجي
**مفيش بند يتوقف بسبب إن مصدر برّه مقفول أو مستني رد.** المصدر المقفول = طريق تاني أو بناء، مش توقف. لو مفيش بديل بعد بحث مسجّل، البند يتقفل بحالة «مفيش نسخة/مصدر متاح بعد البحث في N مصدر» — مش «مستني».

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


## ٧) بوابة الأرقام (Number Gate) — إلزامية على كل الخطوط
أي رقم بيتبعت لنورا أو بيتسجل كبند مقفول، لازم معاه **تلاتة**:
1. **هاش ملف الدخل** اللي الرقم اتحسب منه (sha256).
2. **أمر إعادة التشغيل** من الريبو نفسه: السكربت ومساره والباراميترات.
3. **تأكيد تشغيل تاني من كلون نضيف** بيطلع نفس الأرقام.

اللي ما يستوفيش التلاتة **ما يتبعتش كرقم**: يتقال كسؤال، أو يتسجل «غير متحقق»، أو يستنى.

**ليه:** النهاردة رقم اتبعت لنورا قبل التحقق، والتصحيح بعده لخبطها، وقالت إن ده حصل أكتر من مرة. البوابة دي منع تكرار، مش إجراء شكلي.

**قاعدة مساعدة:** أي بند في `register_items` فيه أرقام بلا هاش دخل = **ناقص**، وبيتعلم كده.

---

# Dispatch rules (English)

**1. The queue is the reference.** `QUEUE.json` holds every hypothesis with its criterion written before the run. The next item = the first `queued` entry by `priority`.

**2. The 30-minute rule.** Any lane that finishes its task and receives no new order within **30 minutes** takes the first `queued` item in `QUEUE.json` under its written criterion and continues. It records in `LOG.md` that it took the item under this rule (time, item, reason).


**2b. Ownership.** A lane works **only** items whose `owner` is its own name, or items with `owner: any`. If it has no item of its own, it **stops and reports** — it does not take another lane's work. Every new item is written with its owner from the start; an item with no owner becomes `any`, which is an exception, not the rule.

**2c. Work done by the wrong lane.** If an item was run by a lane that does not own it, its result is removed from consideration and recorded as an unapproved run — it is **not** accepted because the time was already spent.

**2d. No stopping on an external source.** No item halts because an outside source is closed or a reply is pending. A closed source means another route or build it — not a stop. If no alternative exists after a recorded search, the item closes as "no copy/source available after searching N sources", not as "waiting".

**3. Forbidden.** Taking a `done` or `pending-replication` item. Re-running a `Failed` item (a re-test is a new item with a new criterion).

**4. Every run requires:** a criterion written and committed before the run (PREREG); a stdlib script; two runs producing identical bytes; a `sha256` for every output.

**5. Every result** goes into `LOG.md` with its time, result and status; the verdict goes into `STATE.json`.

**6. Rescue.** A lane idle for more than **3 hours** (per `last_activity` in `STATE.json`) may be taken by the first free lane — recorded in `LOG.md` with the reason.

**7) The Number Gate — binding on every lane.** Any number sent to Noraa or recorded as a closed item must carry three things: (a) the **sha256 of the input file** it was computed from; (b) the **re-run command** from the repo itself (script path + parameters); (c) **confirmation from a second run on a fresh clone** producing the same numbers. A number that does not meet all three is **not sent as a number**: it is asked as a question, recorded as "unverified", or waits.

**Why:** today a number went to Noraa before verification and the correction after it confused her; she said this had happened more than once. The gate exists to stop the repeat, not as ceremony.

**Corollary:** any `register_items` entry whose numbers carry no input hash is **incomplete** and is marked as such.
