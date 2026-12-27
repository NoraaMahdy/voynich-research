# التحقق من الخط الأصلي — V4 دفعة 3 من 5 (479–718، 239 لغة)
التاريخ: 2026-12-26. البدء Pachat seq1207. القفل LOCK-verify.md (2896 بايت، sha256 e99a500052544affec68c4c14fdaeb7da97487f2d498006ec9bf31c2d2e21cda).
- A: 218 — نثر متصل ≥200 كلمة بالخط الأصلي/العملي الموثق (أو الصينية ≥1000 حرف هاني).
- B: 17 — خط أصلي/عملي لكن عينة متصلة <200 كلمة: lad, lao, lmo, mai, mkz, mal, mar, mve, mzn, cdo, nan, xmf, mdf, udg, unr, muv, mne.
- C: 2 — خط العينة لا يطابق الخط الموثق في Wikidata P282: mdr (عينة Latn والموثق Bugi/Lontara) وmjl (عينة Deva والموثق Takr/Takri).
- pending-fetch-failed: 2: knn وlup — المصدر المسجل الوحيد Leipzig وطريقه غير منفذ في السكربت، بلا درجة وبلا حذف، والسبب في صف كل لغة.
- عينات فعلية: 237/239، لكل عينة رابط وحجم بايت/كلمات وsha256 وخط مكتشف من يونيكود ونسبته في CSV.
- مصادر العينات: DCAD-2000: 181، bible_ebible: 32، wikimedia: 21، GlotCC: 2، ud-treebanks: 1، بلا عينة: 2.
- الخط الموثق من Wikidata P282؛ CLDR لم يُستخدم دليلًا.
- تصحيح قبل النشر وإعادة تشغيل كاملة: كاشف الخط كان يقرأ HANGUL على أنها HAN، وخريطة أسماء Wikidata كانت ناقصة (Arabic alphabet/Hanja/Lao alphabet وغيرها) وخط New Tai Lue غير مكتشف؛ أُصلح الكاشف والخريطة في verify_v4_3.py دون تغيير قواعد الحكم، والتشغيل الأول لم يُنشر.
- السكربت verify_v4_3.py: 18097 بايت، sha256 8a4414f8df4b78543d5a78423aaf1d6e441779ecb137b34272dcb23aa7c879a6.
- النتيجة VERIFY-V4-3-result.csv: 148927 بايت، sha256 7bdf3f80cf93cb6155da954d31debaddb02fb7a94e759bcabe44867c0ecbd6dc.
