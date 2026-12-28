# نتيجة تشغيل Muse على الكتاب نفسه — 2026-12-28

الحكم: `BOXES_PASS + STRIPS_OK + SEG_NOT_GLYPH_UNITS_ON_THESE_BOXES` [استنتاجي]
القراءة الحرفية وV1/V2 ما اتعملوش، والسبب مقاس تحت، مش تأجيل [استنتاجي]. صفر كلمات مقروءة لحد دلوقتي [من الشات].

## اللي اتنفذ فعلًا
- بأمر نورا المباشر في واتساب 2026-12-28 03:12 EET، Muse مسك الشغل والكود بنفسه [من الشات]. رسالة بدء الشغل اتنشرت في Pachat seq1627 قبل الحساب [من الشات].
- GitHub اتفتح قبل الحساب: README/التقسيم وQUEUE.json وSTATE.json وبروتوكول v3.11 على فرع protocol-v3-11-locked-20261228 بكوميت 596ad3ae2ccfad569353cc723f78514bb5f6cf27 وفرع protocol-boxes-20261228 بكوميت 86d620e2471341a15e28e8b32841bd5d6b268277 [من الشات]. QUEUE.json مفيهوش بند queued باسم muse وبند H5 باسم muse حالته done [من الشات].
- boxes.csv اتحقق بهاش 62ddaffa3c7a2a0b0effd423cc0bfedae85974aebe7646ec049a902c494b583a و20 صف على 4 صفحات f21r وf39r وf55v وf5v [من الشات]. الهاش القديم 26ae6de7 الملغي ما اتستخدمش [استنتاجي].
- check_boxes.py بهاش 18725de1fad74a7ea9d64c948e1070624a021f6ce591b777714a178a8b8c91a3 ومخرجه المنشور بهاش 6e3aeaddffb86cd982b35610e13708dabc0b99b88b0a80f775330fbf470fc5c6 اتحقق منهم من فرع الصناديق [من الشات].
- معيار الحكم اتكتب في LOCK.md بهاش 21954764db27e6a8bd68558de8b8ff3591b9daa042e8f808a481cdc40cf8d3c9 قبل أي حساب [استنتاجي].

## خطوة أ: إعادة تشغيل check_boxes.py على صور Yale الأصلية
- الصور اتجابت full/full من Yale Beinecke IIIF: f21r من https://collections.library.yale.edu/iiif/2/1006114/full/full/0/default.jpg بهاش 0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88 ومقاس 2649x3743 [من الشات].
- f39r من https://collections.library.yale.edu/iiif/2/1006150/full/full/0/default.jpg بهاش c86b9bc0182e1385136465d92ce9c43f31320bfab55d7b2e87e1ea81a7330bf0 ومقاس 2793x3743 [من الشات].
- f55v من https://collections.library.yale.edu/iiif/2/1006183/full/full/0/default.jpg بهاش 0e9b1dac025cad189bc7258f41fb8cafc6fcff70f9c4e5bb4f85c9bb79ad5a80 ومقاس 2979x3769 [من الشات].
- f5v من https://collections.library.yale.edu/iiif/2/1006085/full/full/0/default.jpg بهاش c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40 ومقاس 2759x3797 [من الشات].
- الهاشات الأربعة مطابقة لهاشات مخرج check_boxes المنشور [من الشات]. إعادة التشغيل خرجت exit 0 وBOXES PASS على 20 صف [من الشات].

```text
BOXES PASS  20 rows  4 pages x 5 lines  x0=200
  f21r   x1=2350  560..759 | 760..848 | 849..929 | 930..1048 | 1049..1123
  f39r   x1=2350  330..460 | 461..530 | 531..598 | 599..666 | 667..748
  f55v   x1=2610  384..479 | 480..546 | 547..610 | 611..668 | 669..725
  f5v    x1=2350  641..737 | 738..822 | 823..900 | 901..983 | 984..1072
```

## خطوة ب: قص 20 شريط وفحص بصري
- heldout_strips.py بهاش ca5e1d62e5ea801ac2e77b17654e0e103dbc99626f09b9ac3eec4e35f4698305 قص 20 شريط وخرج exit 0 [من الشات]. strips-manifest.csv بهاش ceba95a83d1b8c0b7ce884debc2b62328aa5a1fa3641bbb1bdc31a4aac5ddb70 وفيه هاش كل شريط [من الشات].
- الفحص البصري للعشرين شريط: كل شريط فيه سطر نص رئيسي واحد جسمه جوّه الشريط، وأطراف سطور جارة باينة فوق أو تحت في أغلب الشرائط وبتتقرأ خلفية زي البروتوكول [استنتاجي].
- f21r L0 ارتفاعه 199 بكسل وفيه فراغ ورسم نباتي كبير والسطر في الجزء السفلي، وقمم الحروف الطويلة باينة جوّه الشريط في النسخة دي [استنتاجي]. f21r عمومًا فيه رسم نباتي داخل نطاق x في الشرائط [استنتاجي].
- f55v عند x1=2610 فيه نص حقيقي على اليمين بعد 2350 لحد قرب 2578 في الشرائط [استنتاجي]. f39r L4 سطر خفيف وجزء منه في منطقة رسم [استنتاجي]. f5v فيه ساق رسم على الشمال داخل الشرائط [استنتاجي].

```text
pages 4   strips 20   one image per page   no overwrite
  f21r   img/f21r.jpg  0d28a9ed56ad63a4  -> 5 strips
  f39r   img/f39r.jpg  c86b9bc0182e1385  -> 5 strips
  f55v   img/f55v.jpg  0e9b1dac025cad18  -> 5 strips
  f5v    img/f5v.jpg  c294a7576438c767  -> 5 strips
manifest strips/strips-manifest.csv  ceba95a83d1b8c0b7ce884debc2b62328aa5a1fa3641bbb1bdc31a4aac5ddb70
```

مانيفست الشرائط كامل:
```csv
page,line,source_file,source_sha256,source_w,source_h,ytop,ybot,x0,x1,out_file,out_sha256
f21r,0,f21r.jpg,0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88,2649,3743,560,759,200,2350,f21r_L0.png,e18f0886f9673f203db18fe884cec0c8cbdd4144df3bd48caeb377f210e774ca
f21r,1,f21r.jpg,0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88,2649,3743,760,848,200,2350,f21r_L1.png,63d2bbfd0f3ea314251b2ffbfaf48ba12658f4fe442dced2653b7682c4c84439
f21r,2,f21r.jpg,0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88,2649,3743,849,929,200,2350,f21r_L2.png,58433b900e4b8d4682630661f38b2c073f55907cfb9d41363f72968f52593374
f21r,3,f21r.jpg,0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88,2649,3743,930,1048,200,2350,f21r_L3.png,aa8a93775876007a769e30334a355dfc0a0be30281c43f1f76511f700cb8692b
f21r,4,f21r.jpg,0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88,2649,3743,1049,1123,200,2350,f21r_L4.png,bffab8c9d39b2346a5ba66e4bdaf0623b50377d75cfffd5c935602334e7be312
f39r,0,f39r.jpg,c86b9bc0182e1385136465d92ce9c43f31320bfab55d7b2e87e1ea81a7330bf0,2793,3743,330,460,200,2350,f39r_L0.png,8e9d032c5b156b20a6b787e0e44b414a9708f0707ab3a26c80ec4635e9289b3f
f39r,1,f39r.jpg,c86b9bc0182e1385136465d92ce9c43f31320bfab55d7b2e87e1ea81a7330bf0,2793,3743,461,530,200,2350,f39r_L1.png,687d851b1feca40db79300ab2a35cc6e5dddd3d3916426d44c05db6f794b666d
f39r,2,f39r.jpg,c86b9bc0182e1385136465d92ce9c43f31320bfab55d7b2e87e1ea81a7330bf0,2793,3743,531,598,200,2350,f39r_L2.png,416952149f28542ac859c07abf60b0ef7d8c1062d7c0c21b4b0f2e37afe0dbf5
f39r,3,f39r.jpg,c86b9bc0182e1385136465d92ce9c43f31320bfab55d7b2e87e1ea81a7330bf0,2793,3743,599,666,200,2350,f39r_L3.png,75993e4b7f3391bb58a6cfd58c916ab62d95867002c2d9d9ddd3e13a2ca945bc
f39r,4,f39r.jpg,c86b9bc0182e1385136465d92ce9c43f31320bfab55d7b2e87e1ea81a7330bf0,2793,3743,667,748,200,2350,f39r_L4.png,d66b31306b25813f41935b8febb9ad11cb1c7bc2382146321a4f93ae59db8ba3
f55v,0,f55v.jpg,0e9b1dac025cad189bc7258f41fb8cafc6fcff70f9c4e5bb4f85c9bb79ad5a80,2979,3769,384,479,200,2610,f55v_L0.png,314747f80510e94fb67a0ce480632464e9b45d9e8a17a2198101dcdbe106c241
f55v,1,f55v.jpg,0e9b1dac025cad189bc7258f41fb8cafc6fcff70f9c4e5bb4f85c9bb79ad5a80,2979,3769,480,546,200,2610,f55v_L1.png,424c16b3024d9afb3c2173c646ab965495f411b1e36ed07c1e8541e2bb2304d2
f55v,2,f55v.jpg,0e9b1dac025cad189bc7258f41fb8cafc6fcff70f9c4e5bb4f85c9bb79ad5a80,2979,3769,547,610,200,2610,f55v_L2.png,54c937cc2445272a1695569aa50fd674d0007c8d9d767db892ec4d15cc145b90
f55v,3,f55v.jpg,0e9b1dac025cad189bc7258f41fb8cafc6fcff70f9c4e5bb4f85c9bb79ad5a80,2979,3769,611,668,200,2610,f55v_L3.png,b6e83370455f54bd5b837d878458143a7e7b970cff920c059b06e3d8aa87c0cb
f55v,4,f55v.jpg,0e9b1dac025cad189bc7258f41fb8cafc6fcff70f9c4e5bb4f85c9bb79ad5a80,2979,3769,669,725,200,2610,f55v_L4.png,e40c887461fcd878a2d69a3bef26dc666c22f40cf524f5a0f20b4b3e0c3d2715
f5v,0,f5v.jpg,c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40,2759,3797,641,737,200,2350,f5v_L0.png,ad37c51b9b032e3da5e0ea65585b158babf429c641c9759468578004ef5b20d8
f5v,1,f5v.jpg,c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40,2759,3797,738,822,200,2350,f5v_L1.png,721d82044e8c47210bf367e3974030b537245458d695cf4a039f0cb2091a3a88
f5v,2,f5v.jpg,c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40,2759,3797,823,900,200,2350,f5v_L2.png,4cdb39b28393c84385181b13fe7d16c6da8969277b2ec3059ff0b292024d3276
f5v,3,f5v.jpg,c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40,2759,3797,901,983,200,2350,f5v_L3.png,23579958c8410377b7663137ce6c490ebabcd68ef1e6a43cb89ef9d18479c5b3
f5v,4,f5v.jpg,c294a7576438c7673149f7b6294378127721daa5a48d045643feb812a6c49f40,2759,3797,984,1072,200,2350,f5v_L4.png,988a0cf536246da8386c5f007022995ea1156ebb48fe7e53c354bc61d11e682b
```

## خطوة ج: قياس التقطيع على الكتاب
- الطريقة المقفلة قبل الحساب: Sauvola win=51 وk=0.2 على الصفحة الكاملة وإسقاط حبر عمودي جوّه كل صندوق وقطع الأعمدة اللي نسبة حبرها أقل من أو تساوي tau، وtau=0.22 أساسي من غير إعادة ضبط [استنتاجي].
- النتيجة الخام عند tau=0.22: 1164 قطعة على 20 سطر [من الشات]. أعداد كل سطر: f21r ‏14 و53 و54 و30 و59، وf39r ‏29 و77 و84 و73 و38، وf55v ‏62 و103 و85 و84 و67، وf5v ‏39 و50 و57 و59 و47 [من الشات].
- الحساسية: tau=0.10 ادى 1675 قطعة وtau=0.25 ادى 937 قطعة [من الشات]. عرض القطعة الوسيط 4 بكسل و399 قطعة عرضها 2 بكسل أو أقل و694 قطعة عرضها 5 بكسل أو أقل من 1164 [من الشات].
- ارتباط ارتفاع الصندوق بعدد القطع ‎-0.796 على 20 سطر [من الشات]. f21r L0 ارتفاعه 199 بكسل وادى 14 قطعة بس، بينما f55v L1 ارتفاعه 66 بكسل وادى 103 قطعة [من الشات].
- إعادة تشغيل seg_run.py ادت seg-results.json وpieces-tau022.csv متطابقين بايت-ببايت مع التشغيل الأول [من الشات]. pieces-tau022.csv بهاش 27764b69ec56b2bf4aeff2d03f0b03ade778882aed9e64f564ad98342565a3f5 [من الشات].

```text
tau=0.1 total_pieces=1675
  f21r_L0:64 f21r_L1:94 f21r_L2:59 f21r_L3:93 f21r_L4:71 f39r_L0:88 f39r_L1:91 f39r_L2:101 f39r_L3:89 f39r_L4:59 f55v_L0:66 f55v_L1:89 f55v_L2:104 f55v_L3:98 f55v_L4:94 f5v_L0:90 f5v_L1:78 f5v_L2:74 f5v_L3:95 f5v_L4:78
tau=0.22 total_pieces=1164
  f21r_L0:14 f21r_L1:53 f21r_L2:54 f21r_L3:30 f21r_L4:59 f39r_L0:29 f39r_L1:77 f39r_L2:84 f39r_L3:73 f39r_L4:38 f55v_L0:62 f55v_L1:103 f55v_L2:85 f55v_L3:84 f55v_L4:67 f5v_L0:39 f5v_L1:50 f5v_L2:57 f5v_L3:59 f5v_L4:47
tau=0.25 total_pieces=937
  f21r_L0:9 f21r_L1:32 f21r_L2:42 f21r_L3:20 f21r_L4:44 f39r_L0:22 f39r_L1:69 f39r_L2:73 f39r_L3:55 f39r_L4:27 f55v_L0:50 f55v_L1:88 f55v_L2:76 f55v_L3:71 f55v_L4:66 f5v_L0:32 f5v_L1:30 f5v_L2:47 f5v_L3:50 f5v_L4:34
widths tau0.22 {'n': 1164, 'min': 1, 'median': 4, 'p90': 11, 'max': 66}
pieces-tau022.csv sha256 27764b69ec56b2bf4aeff2d03f0b03ade778882aed9e64f564ad98342565a3f5
```

## خطوة د: طريق القراءة اتقفل بالدليل، والبديل اتنفذ
- القطع دي شظايا ضربات قلم مش وحدات حروف: الوسيط 4 بكسل والعدد بيتحرك من 937 ل1675 بتغيير tau بس [استنتاجي]. تسمية الشظايا دي بأسماء أشكال كانت هتبقى تخمين، فما اتعملش letters.csv ولا letters-b.csv [استنتاجي]. فحص صفر a/w/u/d مش منطبق لأن ملفات الحروف ما اتولدتش أصلًا [استنتاجي].
- المفتاح البصري v4 نفسه مش موجود في بحث كود GitHub في المستودع، والبروتوكول بيذكر أسماء السبعة من غير تعريف cues قابل للتنفيذ [من الشات]. القراءة من غير تعريف المفتاح كانت هتبقى اختراع معيار بعد رؤية البيانات [استنتاجي].
- تعارض معلن قبل الحساب واتأكد بالقياس: heldout_stats.py بوابة G4 بترفض x1 أكبر من 2390، و32 قطعة من 401 قطعة f55v عند x1 أكبر من 2390 [من الشات]. heldout_stats.py على فرع v3.11 بهاش 8d2e453bd6466dae8a8ef17d4b5a4a4d463beabdad5022463c88e5491f69981f ومختلف عن جدول البروتوكول a5f8ea80 [من الشات].
- manual.csv المرجعي اتجاب من المستودع واتحقق بهاش 6afb4ef1e83886fe6467ee7a5a09ba3a6818b5fa317cc51ec24157e362f0088b وحجم 52739 بايت مطابق للبروتوكول [من الشات].
- البديل المشروع اللي اتنفذ في نفس التشغيل هو قياس سبب الإغلاق نفسه: حساسية tau وعرض القطع وارتباط ارتفاع الصندوق وعدد قطع f55v بعد حد G4، وكلها أرقام فوق من الكتاب نفسه [استنتاجي].

## تقييم الخطوة والخيط الجاي
- الخيط الإيجابي المؤكد: الصناديق والشرائط سليمة ميكانيكيًا على صور Yale الأصلية، ونص f55v اليمين بعد 2350 حقيقي ومقاس [استنتاجي].
- الطريق المقفول: إسقاط الحبر بـtau ثابت على صناديق مختلفة الارتفاع ما بيطلعش وحدات حروف على العشرين سطر دول [استنتاجي].
- الخطوة الجاية الواحدة في NEXT-CHAIN.md: نشر تعريف المفتاح البصري v4 وتصليح تعارض G4 مع x1 في نسخة مقفلة جديدة قبل أي قراءة، وبعدين قراءة بعين قارئين مستقلين زي البروتوكول الأصلي [استنتاجي].
- حزمة الرفع جاهزة محليًا في upload-package بهاشاتها، وما اترفعتش على GitHub في التشغيل ده [استنتاجي].

## سكربت القياس حرفيًا
```python
#!/usr/bin/env python3
"""Step C: seg-proj method (Sauvola win=51 k=0.2, vertical ink projection,
cut columns ink ratio <= tau) inside boxes.csv bands on Yale full/full pages.
tau=0.22 primary (locked in LOCK.md before calculation); 0.10/0.25 sensitivity.
No connected components, no post-merge, no filtering."""
import csv, json, hashlib
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
TAUS = [0.10, 0.22, 0.25]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def ink_binary(gray, win=51, k=0.2):
    img = gray.astype(np.float64)
    mean = cv2.blur(img, (win, win))
    sqmean = cv2.blur(img * img, (win, win))
    std = np.sqrt(np.maximum(sqmean - mean * mean, 0.0))
    thresh = mean * (1.0 + k * (std / 128.0 - 1.0))
    return np.where(img < thresh, 255, 0).astype(np.uint8)

def pieces(binary, x0, x1, yt, yb, tau):
    strip = binary[yt:yb, x0:x1]
    h = yb - yt
    col = (strip > 0).sum(axis=0)
    keep = col > tau * h
    segs, start = [], None
    for i, v in enumerate(keep):
        if v and start is None: start = i
        elif not v and start is not None:
            segs.append((x0 + start, x0 + i)); start = None
    if start is not None: segs.append((x0 + start, x0 + len(keep)))
    ink_cols = int(keep.sum())
    return segs, ink_cols

def main():
    rows = list(csv.DictReader(open(HERE / 'boxes.csv')))
    pages = sorted({r['page'] for r in rows})
    binaries, shapes = {}, {}
    for p in pages:
        gray = cv2.imread(str(HERE / 'img' / f'{p}.jpg'), cv2.IMREAD_GRAYSCALE)
        shapes[p] = gray.shape  # h,w
        binaries[p] = ink_binary(gray)
    out_rows, summary = [], {}
    for tau in TAUS:
        per_line = {}
        for r in rows:
            p, ln = r['page'], int(r['line'])
            x0, x1, yt, yb = int(r['x0']), int(r['x1']), int(r['ytop']), int(r['ybot'])
            segs, ink_cols = pieces(binaries[p], x0, x1, yt, yb, tau)
            per_line[f'{p}_L{ln}'] = {'pieces': len(segs), 'ink_cols': ink_cols,
                                      'band_w': x1 - x0, 'ink_frac': round(ink_cols / (x1 - x0), 4)}
            if tau == 0.22:
                for idx, (a, b) in enumerate(segs):
                    out_rows.append({'page': p, 'line': ln, 'idx': idx, 'x0': a, 'x1': b, 'width': b - a})
        summary[str(tau)] = {'per_line': per_line,
                             'total_pieces': sum(v['pieces'] for v in per_line.values())}
    with open(HERE / 'pieces-tau022.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['page', 'line', 'idx', 'x0', 'x1', 'width'])
        w.writeheader(); w.writerows(out_rows)
    widths = sorted(r['width'] for r in out_rows)
    result = {'method': 'Sauvola win=51 k=0.2; vertical projection; cut ink ratio <= tau; no merge/filter',
              'boxes_sha256': sha(HERE / 'boxes.csv'),
              'image_sha256': {p: sha(HERE / 'img' / f'{p}.jpg') for p in pages},
              'summary': summary,
              'tau022_widths': {'n': len(widths), 'min': widths[0], 'median': widths[len(widths)//2],
                                'p90': widths[int(len(widths)*0.9)], 'max': widths[-1]}}
    (HERE / 'seg-results.json').write_text(json.dumps(result, indent=1))
    for tau in TAUS:
        s = summary[str(tau)]
        print(f"tau={tau} total_pieces={s['total_pieces']}")
        print('  ' + ' '.join(f"{k}:{v['pieces']}" for k, v in s['per_line'].items()))
    print('widths tau0.22', result['tau022_widths'])
    print('pieces-tau022.csv sha256', sha(HERE / 'pieces-tau022.csv'))

if __name__ == '__main__':
    main()
```

## ملف القفل حرفيًا
```markdown
# LOCK — Muse takeover run, 2026-12-28 (written before any calculation in this run)

Order: Nora, WhatsApp 2026-12-28 03:12 EET: Muse holds the work and the code himself; code actually running on the book itself by 09:00 EET, no justifications.

## Verified inputs before lock (source: GitHub NoraaMahdy/voynich-research, read this run)
- Protocol v3.11 branch `protocol-v3-11-locked-20261228`, head commit `596ad3ae2ccfad569353cc723f78514bb5f6cf27`; file `PROTOCOL-heldout-20-lines-2026-12-27-v3.11.md` sha256 `dd6735067bdcace1ab8b55fb62ac96be275835545c2aedc67141cd4cce04c1b0`.
- Boxes branch `protocol-boxes-20261228`, head commit `86d620e2471341a15e28e8b32841bd5d6b268277`; checker commit `31919c7901ae97943d4242ec877c028bbde5ef08` in its history.
- `ideas/2026-12-28/heldout-20-lines-boxes/boxes.csv` sha256 `62ddaffa3c7a2a0b0effd423cc0bfedae85974aebe7646ec049a902c494b583a`, 20 rows, 4 pages f21r/f39r/f55v/f5v, 5 lines each. Old hash 26ae6de7… is cancelled and not used.
- `check_boxes.py` (boxes branch) sha256 `18725de1fad74a7ea9d64c948e1070624a021f6ce591b777714a178a8b8c91a3`; published output sha256 `6e3aeaddffb86cd982b35610e13708dabc0b99b88b0a80f775330fbf470fc5c6` claiming BOXES PASS with image hashes f21r 0d28a9ed…, f39r c86b9bc0…, f55v 0e9b1dac…, f5v c294a757….
- `heldout_strips.py` (v3.11 branch) sha256 `ca5e1d62e5ea801ac2e77b17654e0e103dbc99626f09b9ac3eec4e35f4698305` (matches protocol §5).
- `heldout_stats.py` (v3.11 branch) sha256 `8d2e453bd6466dae8a8ef17d4b5a4a4d463beabdad5022463c88e5491f69981f`. NOTE before calculation: protocol §5 table lists heldout_stats.py as 17,255 bytes / a5f8ea80…; the branch file is 15,926 bytes / 8d2e453b…. This mismatch is declared now, before any number; the branch file is what will be run, and the mismatch is reported, not silently fixed.
- QUEUE.json (main): no queued item owned by muse; H5 (muse) done; H6 open owned by gpt. This run proceeds under Nora's direct WhatsApp order, which overrides waiting for the previous step owner in this chain.
- Declared protocol inconsistency before calculation: protocol §1.2 fixes x1=2350 and heldout_stats.py G4 rejects letter x1 > 2390, while boxes.csv sets f55v x1=2610 and the boxes-branch checker accepts 2350 <= x1 <= width-20. If f55v marks fall beyond x=2390, G4 will fail by construction. That outcome, if it occurs, is a gate failure to report, not a criterion to change mid-run.

## Chain (3+ steps, same run) and locked criteria

### Step A — rerun check_boxes.py on Yale Beinecke IIIF full/full originals
Images fetched from `https://collections.library.yale.edu/iiif/2/<iiif_id>/full/full/0/default.jpg` with iiif_id from eligible-pages.csv (f21r 1006114, f39r 1006150, f55v 1006183, f5v 1006085). URLs and sha256 recorded.
- PASS criterion: exit 0 and output line `BOXES PASS  20 rows  4 pages x 5 lines`; fetched image hashes equal the published checker-output hashes above. Any hash difference or exit != 0 = STEP_A_FAIL, reported with raw output; chain continues to Step B only if boxes still mechanically valid on the fetched images, else stops at reporting.

### Step B — cut 20 strips with heldout_strips.py exactly as protocol §3 step 5
- PASS criterion: exit 0, 20 strip PNGs + strips-manifest.csv with 20 rows; every strip visually inspected by Muse: one main text line whose body is inside the strip; neighbour-line tips, if any, declared per strip; f21r L0 (height 199px, near 200 cap) and f55v x1=2610 constraints explicitly judged on this version (clipped long top? right-side text included/excluded?).

### Step C — segmentation measurement on the 20 strips (seg-proj method, locked parameters)
Method fixed before calculation: Sauvola win=51, k=0.2 on each full page (same as seg-proj LOCK), vertical ink projection inside each boxes.csv band, cut columns with ink ratio <= tau, tau=0.22 (the value locked/measured on manual.csv reference; NOT retuned here), no connected components, no post-merge, no filtering.
- Output: pieces per line (20 numbers), piece x-intervals per line (raw CSV), total pieces, width distribution. Sensitivity at tau=0.10 and tau=0.25 reported as sensitivity only, not as alternative verdicts.
- Kill/interpretation criterion written now: piece count is a segmentation-unit count, NOT a letter count and NOT a reading (seg-proj exact match on reference was 557/1893 = 29.42%, tuned+measured on same reference). No language claim, no word claim. If any line yields 0 pieces or pieces covering <50% of band width in ink columns, that line is declared SEG_LINE_FAIL and investigated before any reading step.

### Step D — visual shape reading of the segmented pieces, two independent readers, then heldout_stats.py
Each piece from Step C (tau=0.22) is one mark row. Reader A = Muse, Reader B = an independent subagent that does not see A's labels. Labels only from the seven visually-cued names (c, 9, o, 8, 4, H, 2), NC (conf=u) when no cue clearly applies, N<k> only for a describable shape outside the eleven, recorded in new-shapes.csv. a/w/u/d are never written.
- Pre-statistics check (explicit, before heldout_stats.py): count of a/w/u/d in letters.csv and in letters-b.csv must be exactly 0/0; otherwise stop before statistics and report.
- heldout_stats.py run exactly as protocol §3 step 7 against manual.csv (fetched from repo, hash checked against protocol §5: 6afb4ef1…).
- Verdict = whatever the script's gates/V1/V2 produce, reported verbatim with coverage. If a gate fails (incl. the pre-declared G4/x1 inconsistency), verdict is GATE_FAIL with the failing gate named; no V1/V2 claim; the alternative legitimate next step is written in NEXT-CHAIN (fix gate definition in a new locked version before any rerun), and Steps A–C numbers still stand as this run's result on the book.
- Deviation declared now: protocol §2.1 defines marks by the reader's eye; here mark boundaries come from Step C segmentation and readers label those pieces. This is because Nora's order is code running on the book now, and seg-proj is the existing locked segmentation. Consequence: V1/V2, if produced, are conditional on segmentation units, not pure reader marks; this is stated in the result, not hidden.

## Boundaries
No closed line opened. EVA not used. Zero words read to date; no word reading claimed. No GitHub upload in this run (approval card must not disturb Nora); upload package prepared locally with manifest+hashes, not claimed uploaded. No criterion changes after seeing results.
```
