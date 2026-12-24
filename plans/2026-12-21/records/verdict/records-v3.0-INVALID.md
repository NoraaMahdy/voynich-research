> **تحذير: نتيجة غير صالحة — لا تُقتبس.** السبب: تغطية المعايرة 0.0 بالبناء + ٩٦ عدم تطابق نقل ⇒ INVALID، والتشغيلة مش محسوبة. (المصدر: `reviews/internal-work-audit.md` §٤ — سطر إضافة: Instinct، ٢٤ ديسمبر ٢٠٢٦)


# Records path — run of 2026-12-20 (v3.0): INVALID

Executor: Muse. Script sys-records-1-run.py, 21962 bytes, sha256 before run 21a3bb83073f8338dbcdc7bf96bcca9f48f863c7741c318c3669ff04f10ab182.
One run consumed, no verdict. Not counted against MAX_PIPELINE_RUNS for v3.1 (supervisor ruling 2026-12-21 00:59).

Labels reported by the executor: A1 فشل, A2 فشل, A3 فشل, K1 fired.

Numbers that matched the reference exactly: 3690 lines / 32396 words / 146741 units / 114345 pairs / |A|=31; split 2200/943/547 lines and 19341/8273/4782 words; membership hashes 417c7dba… / a703a8a0… / 0ac0864a…; BPS-1 e109803e…; schema 33d94ca8…; controls 278010 rotations; DELTA 0.

Why INVALID, not a result:
1. K1 fired on the calibration documents: index and ledger coverage 0.0. Verified independently — with near-unique values per slot, a held-out entry's values are never in the learn-set 80% inventory, so coverage is 0 by construction of the definition.
2. 96 mismatches: 95 control hashes (serialized per manuscript line instead of one word per line) plus the spec PDF transfer artifact. The serialization fix is one line; verified by regenerating all 100 controls from the canonical generator: 0 mismatches, 278010 rotations.
3. The manuscript has no closed slot at all (80% inventory 141-187 values against a threshold of 30), so the v3.0 degenerate clause forced coverage 0 and S1 unmet.

Consequence: decisions 36 and 37 written; v3.1 issued (spec/sys-records-v3.1-amendment.md).
