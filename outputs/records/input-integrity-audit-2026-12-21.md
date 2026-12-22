# تدقيق مدخلات مسار records — 2026-12-21

## نطاق الفحص

- المستودع: `NoraaMahdy/voynich-research`
- فرع مصدر الملفات: `plans/2026-12-21`
- مرجع الكوميت المفحوص: `dcf36d8fc57d4bf501a84ae18f609d760fea5970`
- فرع حفظ هذا التقرير: `records/v3.1-outputs-2026-12-21`
- النطاق: جلب الملفات كما هي من GitHub بترميز Base64، فك الترميز إلى بايتات، ثم حساب SHA-256 على البايتات المفكوكة. لم يُشغّل أي اختبار أو خط أنابيب.

## المدخلات المطابقة

جميع الأحجام والبصمات أدناه محسوبة من البايتات التي جُلبت من الفرع المحدد، ومطابقة لقيم MANIFEST.json:

| الملف | الحجم بالبايت | SHA-256 المحسوب | المطابقة |
|---|---:|---|---|
| `bps1-package.json` | 2129 | `abdd01baa1c58ff502deb427cb9920b320bdd20930adb0068a3759ce3dc96b7c` | مطابق |
| `calibration-manifest.json` | 1211 | `7121c73ea6bcbb32c21bf572c2ed867fdf36e05ce3eb4224ae0fd569553c14ce` | مطابق |
| `calibration/index-fixture.csv` | 463 | `84f8ac440bfe9cac18f8924af12a44f8ecae284edd5c3c617140c1e5ea9f1719` | مطابق |
| `calibration/ledger-fixture.csv` | 2097 | `f71392c91a0c2407d4e4b187ea9ebb2c004c0aa9fba7b78aae915663923c821c` | مطابق |
| `calibration/manuscript-entries-shuffled.txt` | 196338 | `db1a9516b9deb33adc362bbd4f6eb35e7e2fbe5c62f58fe8f9fa88b300cec941` | مطابق |
| `calibration/manuscript-words-shuffled.txt` | 196338 | `6eb208d94be2cf13a2175dbb1cd1bab9e9333d219c6dd80835b0de8802457549` | مطابق |
| `calibration/numeric-ledger.txt` | 1144 | `727306267e95e1ed1625e29c81dc6f21f5622d1373baaaaa63a4d4b1224a8a9a` | مطابق |
| `calibration/numeric-table.txt` | 1644 | `27cb9f043510aad41357f9d8990b62006a166fb058585abda573e9087992883e` | مطابق |
| `controls-manifest.json` | 12493 | `8e2d5cd8b18d22d41a0dce230ddfceb2b02fa10c98b2ab387ac94dc422a0a858` | مطابق |
| `positive-control-manifest.json` | 924 | `205e6b3fc6d5d069e93b141e36bc59ef9330c55ed46714b12586c28360bbc95d` | مطابق |
| `positive-control/make_positive_control.py` | 2241 | `32bcd3d5aa5b33cdbb1d494c7623c459116396302e9e227b91d738ce50432e95` | مطابق |
| `positive-control/positive-control-record-20261221.csv` | 13359 | `3441f0c1b1d6ab8f58fd7c1b9a31c4ae64167553d1b1088466a4715ff4e8992c` | مطابق |
| `reference-counts.json` | 465 | `89bd8be75c9dd0c6baec2f643de85da8639c92ef8a7ed5887714df8ecf73693f` | مطابق |
| `v22-section6.md` | 2130 | `666ebea4096a53c9a79ee93ddfa14b075f618eaa5a5dcad88e544888161c378a` | مطابق |
| `ZL3b-n.txt` | 411671 | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` | مطابق |
| `dante_clean_v1.txt` | 504406 | `45dc87abfc338b8d25056777e77d835ddcd8a35d99049701beaffcfca219f3a8` | مطابق |

## MANIFEST وBPS package المرفوعان

حُسبت البصمتان من الملفين المرفوعين في جلسة المحادثة، كما حُسبتا كذلك من نسختيهما في فرع الخطط:

| الملف | الحجم بالبايت | SHA-256 المحسوب |
|---|---:|---|
| `MANIFEST.json` | 2547 | `fd3e43bdc20e4636fb1e1f22e6cf0afd1a7875ecbe5b147cccf2986452498cb6` |
| `bps1-package.json` | 2129 | `abdd01baa1c58ff502deb427cb9920b320bdd20930adb0068a3759ce3dc96b7c` |

تتطابق بصمة MANIFEST مع المرجع المعلن، كما تتطابق بصمة حزمة BPS-1 مع القيمة المعلنة فيها.

## الملفان غير الموجودين

لم يُعثر على الملفين التاليين في الشجرة المفحوصة لفرع `plans/2026-12-21`، ولا في فرع `records/v3.1-outputs-2026-12-21` وقت الفحص:

| الملف | الحجم المرجعي بالبايت | SHA-256 المرجعي | الحالة |
|---|---:|---|---|
| `reserved15-summary.json` | 2034 | `711f1ef09b88d8159b43d2b53f9274b5d9ab68ac043bd55fb46b8efabd14e3a6` | غير موجود في الشجرة المفحوصة |
| `reserved15.csv` | 115935 | `c11aded89011c831ddb8d7629f158dda4e5b37f4bbec521cf300724150844ff6` | غير موجود في الشجرة المفحوصة |

لم أتمكن من تحديد موقع آخر لهذين الملفين ضمن المراجع التي فُحصت؛ لا أتعامل معهما كملفين متاحين.

## تحقق إضافي للـschema

| الملف | الحجم بالبايت | SHA-256 المحسوب |
|---|---:|---|
| `specs/bps1-schema-v5.json` | 8020 | `33d94ca82f86e64a6ebb69ee62f9f04e2ec6d50af062f4d231b76318b8dd4076` |

## حدود التقرير

هذا تقرير جرد ومطابقة بايتات للمدخلات فقط. لا يشغّل pipeline، ولا يعيد إجراء تجربة 21 ديسمبر، ولا يستهلك مجموعة محجوزة، ولا يصدر حكمًا على المسار.
