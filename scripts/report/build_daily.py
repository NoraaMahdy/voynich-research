import sys, json
sys.path.insert(0,'/downloads/work')
from mkpdf2 import Doc
V2={r['label']:r for r in json.load(open('/downloads/work/verify2.json'))['full']}
V2M={r['label']:r for r in json.load(open('/downloads/work/verify2.json'))['matched']}
V3={r['label']:r for r in json.load(open('/downloads/work/verify3.json'))}
V4={r['label']:r for r in json.load(open('/downloads/work/verify4.json'))}
V5=json.load(open('/downloads/work/verify5.json'))
for k in ('ZL3b','Manzoni','Dante'): V5[k]['label']=k
V6=json.load(open('/downloads/work/verify6.json'))
V8=json.load(open('/downloads/work/verify8.json'))
MX=json.load(open('/downloads/work/matrix.json'))
INV=json.load(open('/downloads/invariants-out.json'))
zl,mz,da=V2['ZL3b'],V2['Manzoni'],V2['Dante']

d=Doc('/downloads/daily-2026-12-15.pdf')
d.h1('خلاصة ١٥ ديسمبر ٢٠٢٦ — كل نتايج اليوم في ملف واحد')
d.para('فوينيتش · ZL3b-n (32,396 كلمة · 146,741 وحدة) · الضوابط: مانزوني 1840 ودانتي بيتروتشي',size=10)
d.gap(2)
d.para('كل رقم في الملف ده محسوب بسكربت في المستودع، ومتحقق بضابط قبل ما يتكتب. السكربتات في scripts/ والمخرجات الخام في outputs/.',size=9.3)

d.need(140)
d.h2('الفهرس')
for i,t in enumerate(['الحكم في سطور','١. الشكل العام: مش لغة طبيعية مشفرة','٢. فواصل الكلمات حقيقية',
                      '٣. مفيش دورية: مش متن مقروء عموديًا','٤. جرد المواضع','٥. الترتيب مش قابل للتنبؤ',
                      '٦. جرد التركيبات','٧. التركيبات الفردية والتوليف الحر','٨. المولّد: جدول 20×15 مع اختبار انقسام',
                      '٩. بنية السطر','١٠. بدايات الأسطر تفرّق A من B','التحفظات العامة','وبناء عليه'],1):
    d.para(f"{t}",size=9.6)

d.need(140)
d.h2('الحكم في سطور')
d.para('المخطوط مش لغة طبيعية تحت استبدال أو هوموفونيك أو ترانسبوزيشن: توزيع أطوال الكلمات، وتركيز المفردات، وجرد النهايات، وإنتروبي التسلسل كلهم بره مدى ٢٢ متن مرجعي.',bullet=True)
d.para('مش متن مقروء عموديًا: مفيش أي دور في تدفق الوحدات من ٢ لـ٢٠٠.',bullet=True)
d.para('الكلمة قالب من مواضع: 4 نهايات بتغطي نص الكلمات، وأعلى 10 بتغطي 81.4%.',bullet=True)
d.para('الترتيب جوه السطر شبه حر، لكن الموضع بيحمل معلومة: أول السطر توزيعه بعيد عن العام بمسافة 0.32، والخلط بيرجّعها 0.08.',bullet=True)
d.para('عشرين بادئة وخمستاشر نهاية بيغطوا 70.9% من نص ما اتشافش وقت بناء الجدول، مقابل 30% في الإيطالي.',bullet=True)
d.para('بدايات الأسطر بتفرّق مجموعتي الصفحات A وB، وsa|in علامة على كراستين بس (T وM) من 16.',bullet=True)

d.need(140)
d.h2('١. الشكل العام')
d.table(['المقياس','ZL3b','مانزوني','دانتي','مدى ٢٢ متن'],
        [['متوسط طول الكلمة (وحدات)',INV['wordlen']['mean'],INV['references']['Manzoni']['mean'],INV['references']['Dante']['mean'],'—'],
         ['كلمات ≤3 وحدات %',INV['wordlen']['p_le3'],INV['references']['Manzoni']['p_le3'],INV['references']['Dante']['p_le3'],'8.1 إلى 50.4'],
         ['أنواع في 32,396 كلمة',INV['vocab']['types'],INV['references']['Manzoni']['types'],INV['references']['Dante']['types'],'—'],
         ['H1/H0',INV['entropy']['ratio'],INV['references']['Manzoni']['H1H0'],INV['references']['Dante']['H1H0'],'0.825 إلى 0.865']],
        [150,70,70,60,105],size=9)
d.para('الاستبدال بيحافظ على طول الكلمة وعلى H1/H0، والهوموفونيك بيرفع النسبة. فالمخطوط (0.643) مستحيل يطلع من لغة طبيعية بالتحويلات دي.',size=10)

d.need(140)
d.h2('٢. فواصل الكلمات')
d.para(f"اختبار الفواصل العشوائية: p = {INV['random_break_null']['p']}، والمتوقع تحت الفواصل العشوائية 52.7% كلمات ≤3 وحدات مقابل 36.9% ≥5. الفواصل في EVA حقيقية ومش تحريرية.",size=10)

d.need(140)
d.h2('٣. مفيش دورية')
d.para('المقياس IC(k): نسبة تطابق الوحدة i مع i+k. القراءة العمودية لمتن متصل بتخلي IC عند k = عدد الصفوف تساوي IC(1) = 0.06586.',size=10)
d.para('الضوابط: مانزوني 5×20 أعطى 0.0470 (المصمم 0.0456)، و7×15 أعطى 0.0475، وZL3b نفسه 5×20 أعطى 0.0672 (المصمم 0.0659).',size=10)
d.para('على المخطوط k=8..200: كل القيم بين 0.0834 و0.0968 (متوسط 0.0899)، وأقرب قيمة للمستهدف أعلى منه بـ27%. مفيش دور.',size=10)

d.need(140)
d.h2('٤. جرد المواضع')
d.table(['المتن','أنواع النهاية','50%','80%','أعلى 10 %','H النهاية','أنواع البادئة','H البادئة'],
        [[zl['label'],zl['suf_types'],zl['suf_c50'],zl['suf_c80'],zl['suf_top10_pct'],zl['suf_H'],zl['pre_types'],zl['pre_H']],
         [mz['label'],mz['suf_types'],mz['suf_c50'],mz['suf_c80'],mz['suf_top10_pct'],mz['suf_H'],mz['pre_types'],mz['pre_H']],
         [da['label'],da['suf_types'],da['suf_c50'],da['suf_c80'],da['suf_top10_pct'],da['suf_H'],da['pre_types'],da['pre_H']]],
        [72,72,42,42,70,66,72,66],size=9)

d.need(140)
d.h2('٥. الترتيب')
d.table(['المتن','MI نهاية-سابقة (بت)','مكسب ترتيب النهايات','مكسب ترتيب الكلمة'],
        [[zl['label'],zl['suf_MI'],zl['suf_order_gain'],zl['w_order_gain']],
         [mz['label'],mz['suf_MI'],mz['suf_order_gain'],mz['w_order_gain']],
         [da['label'],da['suf_MI'],da['suf_order_gain'],da['w_order_gain']]],
        [80,120,130,120],size=9)
d.para('معرفة الكلمة السابقة بتضيف معلومة أقل بخمس مرات تقريبًا في المخطوط عنها في اللغة.',size=10)

d.need(140)
d.h2('٦. جرد التركيبات (بادئة × نهاية، 32,396 كلمة)')
d.table(['المتن','تغطية الشبكة %','تركيبات فردية %','أعلى 251 %','أعلى 10 %'],
        [[zl['label'],zl['combo_coverage_pct'],zl['combo_single_pct'],zl['combo_top251_pct'],zl['combo_top10_pct']],
         [V2M['Manzoni']['label'],V2M['Manzoni']['combo_coverage_pct'],V2M['Manzoni']['combo_single_pct'],V2M['Manzoni']['combo_top251_pct'],V2M['Manzoni']['combo_top10_pct']],
         [V2M['Dante']['label'],V2M['Dante']['combo_coverage_pct'],V2M['Dante']['combo_single_pct'],V2M['Dante']['combo_top251_pct'],V2M['Dante']['combo_top10_pct']]],
        [78,105,105,90,90],size=9)

d.need(140)
d.h2('٧. الفردية والتوليف')
d.table(['المتن','فردية حوافها الاتنين من أعلى 25%','MI بادئة-نهاية (بت)','MI ÷ H النهاية'],
        [[zl['label'],f"{V3['ZL3b']['singleton']['both_top25']}%",V4['ZL3b']['MI'],V4['ZL3b']['MI_over_Hsuffix']],
         [mz['label'],f"{V3['Manzoni']['singleton']['both_top25']}%",V4['Manzoni']['MI'],V4['Manzoni']['MI_over_Hsuffix']],
         [da['label'],f"{V3['Dante']['singleton']['both_top25']}%",V4['Dante']['MI'],V4['Dante']['MI_over_Hsuffix']]],
        [80,150,110,100],size=9)
d.para('تلت التركيبات الجديدة في المخطوط بتركّب من أجزاء شائعة، والبادئة والنهاية شبه مستقلين: ده توليف، مش معجم.',size=10)

d.need(140)
d.h2('٨. المولّد: 20 × 15')
d.para('اختبار انقسام: الجدول اتبنى من نص، والقياس على نص تاني، مع ضابط بادئات ونهايات عشوائية.',size=10)
d.table(['المتن','خلايا مسموحة','تغطية النص التاني %','ضابط عشوائي %'],
        [[V5['ZL3b']['label'],f"{V5['ZL3b']['allowed_cells']} / {V5['ZL3b']['of']}",V5['ZL3b']['covB'],0.82],
         [V5['Manzoni']['label'],f"{V5['Manzoni']['allowed_cells']} / {V5['Manzoni']['of']}",V5['Manzoni']['covB'],0.94],
         [V5['Dante']['label'],f"{V5['Dante']['allowed_cells']} / {V5['Dante']['of']}",V5['Dante']['covB'],1.67]],
        [80,105,130,100],size=9)
d.para('الجدول الكامل (20 صف × 15 عمود، بأعداد الكلمات) في تقرير core-rules-2026-12-15.pdf وفي outputs/matrix.json.',size=9.5)

d.need(140)
d.h2('٩. بنية السطر')
d.table(['الموضع','TV عن التوزيع العام','بعد خلط داخل السطر','المكسب'],
        [['أول السطر',round(V6['tv_first'],4),round(V6['tv_first_shuf'],4),round(V6['gain_first'],4)],
         ['آخر السطر',round(V6['tv_last'],4),round(V6['tv_last_shuf'],4),round(V6['gain_last'],4)]],
        [110,140,130,90],size=9)
d.para('الضابط الحاسم: نفس الكلمات في أسطر وهمية بنفس توزيع الأطوال ⇒ المكسب 0.0061 و−0.0032 و−0.0126. فالأثر بتاع حدود الأسطر الحقيقية.',size=10)

d.need(140)
d.h2('١٠. بدايات الأسطر و A/B')
d.para(f"الصفحات: {V8['pages']} صفحة فيها نص، {V8['lines']} سطر. A: {V8['A']} صفحة · B: {V8['B']} صفحة · والباقي بدون وسم.",size=10)
d.table(['المقياس','القيمة الحقيقية','الضابط (تبديل الوسوم)'],
        [['TV بين توزيعي أول خلية A وB',round(V8['tv_AB'],4),f"متوسط {round(V8['perm_mean'],4)} · أعلى 200 تبديل {round(V8['perm_max'],4)}"]],
        [190,110,190],size=9)
d.para('القيمة الحقيقية أعلى من كل التبديلات: الانقسام A/B بيبان في أول خلية في السطر، مش في تتابع الخلايا.',size=10)
d.para('sa|in: 87 ظهور في أول السطر، 79 منهم في B و8 في A، ومنهم 47 في كراسة T و24 في كراسة M. يعني علامة على مجموعتين بس من 16 كراسة.',size=10)
d.para('da|in: 190 ظهور، 65 في A و123 في B، ومنتشرة على كراسات كتير (T 69 · M 27 · O 12 · G 11 · A 10). يعني بداية عامة للمخطوط كله.',size=10)

d.need(140)
d.h2('التحفظات العامة')
d.para('كل المقاييس مبنية على تقطيع EVA للوحدات، وعلى تعريف بادئة/نهاية بوحدتين. تعريفات تانية هتغير الأرقام، والمقارنات صحيحة داخل نفس التعريف.',bullet=True)
d.para('أرقام جرد التركيبات محسوبة على عينة 32,396 كلمة لكل متن للمقارنة بنفس الحجم؛ أرقام الجرد والترتيب على المتن الكامل.',bullet=True)
d.para('المقارنة باللغتين ناقصة في بنية السطر (محتاجة حدود جمل/أسطر من نصوص اللغتين)، ومقارنة A/B مالهاش نظير لغوي فالحكم فيها داخل المخطوط بس.',bullet=True)
d.para('التغطية 70.9% هي نسبة الكلمات اللي تركيبتها في الجدول، مش نسبة معنى مفهوم.',bullet=True)

d.gap(3)
d.box(['وبناء عليه: بقى عندنا وصف توليدي (جدول 20×15 + نهايات محدودة + مواضع بتحمل معلومة)،',
       'وبقى عندنا تقسيم داخلي (A/B وكراسات). الخطوة الجاية: نمسك الكراستين T وM',
       'ونشوف sa|in بتحمل إيه: هل هي علامة قسم، ولا صيغة افتتاح لجملة،',
       'ولا عنوان. ده أول موضع في المخطوط بيرتبط بمجموعة صفحات بعينها.'])
d.save()
print('ok')
