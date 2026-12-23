# بوابة الأرقام — Latin abbreviation (2026-12-23)

المدخلات في `inputs/` بهاشاتها، والسكربتان `run2.py` و`run-decisive.py` بمسارات نسبية `IN = HERE/'inputs'` من غير أي مسار home. [من الشات]
ملحوظة صريحة: أضفت ملفات `lat_vulgate_*.txt` الخمسة إلى `inputs/` لأن السكربتين بيبنوا المفردات اللاتينية منها، ومن غيرها المخرجات مستحيل تطابق؛ الأربعة المطلوبة موجودة كما هي. [من الشات]
أضفت `lock-run2.md` و`lock-decisive.md` جنب السكربتين لأن كل سكربت بيهاش ملف lock بتاعه في summary. [من الشات]

| ملف | sha256 |
|---|---|
| inputs/52units.csv | 5a37c5eb394b60f94d7e7e218e15a0f24c51a9cfbde13f53e8421a79a6c09432 |
| inputs/README-idea01.md | 44f48132caa584e72047482dedcf83ac3629cb42c1f0a8760e3c27fe43ccc801 |
| inputs/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| inputs/cappelli_djvu.txt | cb83086ae8b5b68c963c02020672be19e7d6aa374c4e06241663d870eea57eac |
| inputs/lat_vulgate_16439.txt | 57c830b0f829c799d8a657f6cee768c146f87f5cffe906e7e4f674fda6a22798 |
| inputs/lat_vulgate_4317.txt | d29e05b34b2d363619ced22ab5abe40da005e02de563215cd35093ba509dcbfd |
| inputs/lat_vulgate_57615.txt | 8fee7bae2f01c4cf1bf9bd720915ccea0ededae944c74f028d9e5b800bce34a9 |
| inputs/lat_vulgate_826.txt | f9c5959d2d2c66386c2aee192f74c58852420894d181c3a9e29e42d6e61bc93b |
| inputs/lat_vulgate_827.txt | 8254ba238701a11f22cd89c9c88348485017c68dc20d898ac8d2191751948afe |

إعادة التشغيل من فولدر الفكرة: `python3 run2.py` ثم `python3 run-decisive.py` (كل واحد بيكتب summary.json وmap.csv، فانسخ مخرجات الأول قبل التاني). [من الشات]
المخرجات المتوقعة بالبايت: run2 summary `18402420724111d242917c267122dd7e877ba5e5238d58e6671464e07f70eafc` وmap `7b382ef2563cb78c8cef6ce4ed9cfb3397b392a9d5301160f15d2df639189bff`، والحاسم summary `ce0fa68b2dd3ebeb427f19f14ce3b14ae77d9ad4161392a0abb25095b40854ce` وmap `5df73146b2e7a8e13fc10c91fcd71feedd7167b796ae8e91695cfbb757c1e1cf`. [من الشات]
