# حزمة رفع التحقق من الخط الأصلي V1–V4 — جاهزة دفعة واحدة
التاريخ: 2026-12-26 مساءً. المصدر: workspace/goals/noraa-mahdy-s-agents/hidden_files/language-inventory-20261226/verify-script/

## المجاميع المتحقق منها حسابيًا وبالصفوف
- V1 (91): A35 B21 C31 pending4 — CSV فيه 91 صف بيانات.
- V2 (78): A60 B12 C5 pending1 — CSV فيه 78 صف بيانات.
- V3 (944): A840 B94 C5 pending5 — CSV المجمّع فيه 944 صف بيانات.
- V4 (1,196): A1,073 B104 C10 pending9 — خمس دفعات 240+239+239+239+239 صف بيانات.
- الكل: A2,008 — B231 — C51 — pending19 — والمجموع 2,309 بالضبط، وعدد صفوف CSV يغلق على الرقم نفسه.

## حدود مسجلة لا تُخفى عند الرفع
- أغلب pending مصدرها المسجل Leipzig وطريقه غير منفذ في السكربت، أو عينة DCAD قصيرة جدًا، أو UD بلا رابط مستودع — بلا درجة وبلا حذف.
- tbk في V4-1 درجتها A على خط مصدر النص والموثق Tagbanwa ومحتاجة مراجعة، وملحوظة apc/nan في V4-3 مسجلة.
- B لبعض اللغات سببها قصر العينة المجلوبة لا قصر نص اللغة.
- tdd في V4-5: عينة 79 كلمة بحروف Tai Le ظاهرة، وdetected_scripts فارغ لأن قائمة بادئات يونيكود لا تشمل Tai Le، ودرجتها B كما هي.

## ملفات الرفع وبصماتها sha256
- LOCK-verify.md — e99a500052544affec68c4c14fdaeb7da97487f2d498006ec9bf31c2d2e21cda
- VERIFY-V1.md — b6a9c435ffbb838298342fc88003391cb0689f46f5f6a4c0b0717b3b0d7c6c7f
- VERIFY-V1-result.csv — 9a4d4dc359a99f84f941f9de142c8a5a7309f681a663f1084445daa589cfe76a
- VERIFY-V2.md — cf3702c1d26d6184b73cf221da92e7c2cea3bd08fd230df8499a6416f4d0c024
- VERIFY-V2-result.csv — d1e70935c1d241d95ff1118598db0dc20615c1ece376f87d67e7816a3f9ff37d
- VERIFY-V3-1.md — 7623857d2774f8c24aadb7dbc35b28a3282397db748082ed9fbc6226134ae8a8
- VERIFY-V3-2.md — 07640cafbd0644e4a64236473240da6d76003c8de8edb2c9abbbe7162cfc23a6
- VERIFY-V3-3.md — 474ef96adaeeb04d5f3f9e3eba600c5811fd2743ef04c2a7ea7f9196ce04a2ce
- VERIFY-V3-4.md — 9ebd059fcd198cca1b961e702610c5803176357006c2fdd50d6412c7ae3f4a1a
- VERIFY-V3-result.csv — 958e55b44ef74c94bfed94c2fd7bd65cf931cc3fb17a34b84deca87ad9483527
- VERIFY-V4-1.md — 9b35dfb7729ea1d861bd5b8ab1d52626df3535eb78e078f6345dca9d4d25daf1
- VERIFY-V4-1-result.csv — ed5a69fe223efc897f4ed2125a3e837216ee17422697080db7d5c194cd2d3e8d
- VERIFY-V4-2.md — 9890c9dd0bd1b1dc042b091f8f78c75af118d39675b1e10328b7eeda83cdf93e
- VERIFY-V4-2-result.csv — c1645c16b0760fde1c6ec29d046a6c2d789754bb5baaea803e9a9fc9c5c61b92
- VERIFY-V4-3.md — df323d66c64d3897670d00a06586d8c5bec789a450e19cb55f9799dc761bb0a9
- VERIFY-V4-3-result.csv — 7bdf3f80cf93cb6155da954d31debaddb02fb7a94e759bcabe44867c0ecbd6dc
- VERIFY-V4-4.md — 5fcc8fe7ab3c23ff0329718d7e209d434f9abd94ab1794365ce4205e45a8051a
- VERIFY-V4-4-result.csv — da88f087be932768bf384241db7d720d729f064778047224da8151368984cae2
- VERIFY-V4-5.md — c05be22f9dd9d4f055c62e5604e34bc22584b3d2e114461edfd2a248a4f51973
- VERIFY-V4-5-957-1196-result.csv — 458842d63e45fbd7e2f357675ebacc4d130914f35bed5263930acb77c05f11de

## خطوة الرفع
الرفع على فرع باسم Muse في NoraaMahdy/voynich-research، دفعة واحدة، مع تنبيه واتساب في نفس لحظة بدء الرفع عشان بطاقة الموافقة تظهر وهي باصة، وبعدين تأكيد الانتهاء. الرفع نفسه لسه ما اتعملش من الحزمة دي.
