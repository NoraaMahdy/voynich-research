# التحقق من الخط الأصلي — V4 دفعة 4 من 5 (718–957، 239 لغة)
التاريخ: 2026-12-26. البدء seq1209. القفل LOCK-verify.md sha256 e99a500052544affec68c4c14fdaeb7da97487f2d498006ec9bf31c2d2e21cda.
المدخل REGISTRY-BATCH4-result.csv sha256 315d5ee7989f0e38c9f4bbea08e05c42fe067969068115a1459da1e84c6e1d4d، والسكربت verify_v4_4.py sha256 7959f3f053948ef35be8af615667c60d0e6acc6b043cef2b8a8ac1160c6f9e89 (17295 بايت)، نسخة من verify_v3.py متعدلة لbatch4 واسم الخرج بس.
- A: 217 — نثر متصل ≥200 كلمة بالخط الأصلي/العملي الموثق.
- B: 19 — خط أصلي/عملي لكن جمل مدونة (ruc من UD) أو عينة <200 كلمة: nav, tly, nup, nya, ann, oci, soe, pam, pag, pcg, pnt, yea, ruc, snl, sag, shn, sna, snd, sin.
- C: 0 — مفيش عينة نقحرة/خط مخالف للموثق في الشريحة دي.
- pending-fetch-failed: 3: tdb (عينة DCAD قصيرة 16 كلمة)، fuc (المصدر المسجل Leipzig بس، الطريق مش منفذ في السكربت)، snk (عينة DCAD قصيرة 12 كلمة وLeipzig مش منفذ) — بلا درجة وبلا حذف، والسبب في صف كل لغة.
- عينات فعلية: 236/239، لكل عينة رابط وحجم بايت/كلمات وsha256 وخط مكتشف من يونيكود في CSV.
- مصادر العينات: DCAD-2000: 168، bible_ebible: 35، wikimedia: 29، GlotCC: 3، ud-treebanks: 1، بلا عينة: 3.
- الخطوط المكتشفة (الأعلى في كل عينة): Latn: 205، Arab: 7، Deva: 6، Mymr: 5، Cyrl: 4، Thai: 3، Ethi: 2، Mlym: 2، Laoo: 1، Orya: 1، Grek: 1، Sinh: 1، بلا حروف: 1.
- الخط الموثق من Wikidata P282 لـ80 لغة من 239؛ غيابه مسجل في الصف، وCLDR لم يُستخدم دليلًا.
- VERIFY-V4-4-result.csv: 150552 بايت، sha256 da88f087be932768bf384241db7d720d729f064778047224da8151368984cae2.
