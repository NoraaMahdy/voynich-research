أرشيف ليلة ١٤ ديسمبر

AUTHOR: Instinct
DATE: 2026-12-14 (Monday, 11:10 PM EET)
RUN: فرع هـ (هدف مركّب مع عقوبة تكرار) وفرع و (نفس الهدف بدون العقوبة) — خريطة موضعية 93 خانة

# الفرعان هـ و و

## الحكم

| الفرع | الهدف | K2 | K3 | A3 (كلمات/تغطية/سلسلة) | الحكم |
|---|---|---|---|---|
| هـ | rate + coverage − 1.0×تكرار | عدّى | ما ضربش | 49.45% / 36.08% / 11 | مرفوض |
| و | rate + coverage | عدّى | ما ضربش | 46.16% / 32.92% / 12 | مرفوض |

العقوبة فرقت 0.17 نقطة بس في نسبة التكرار، وكلّفت 2.9 نقطة في نسبة الكلمات و4.2 نقطة في التغطية. يعني التكرار ما كانش هو المشكلة.

## الأرقام

| المقياس | د (كلمات بس) | هـ (كلمات+تغطية−تكرار) | و (كلمات+تغطية) |
|---|---:|---:|---:|
| نسبة الكلمات الحقيقية (كل المخطوط) | 42.00% | 39.12% | 39.33% |
| التغطية (كل المخطوط) | 31.66% | 27.51% | 27.76% |
| نسبة التكرار (كلمة = اللي بعدها) | 1.48% | 1.31% | 1.48% |
| الدرجة (الهدف) | — | 0.6532 | 0.6709 |
| البذرة | 10 | 13 | 9 |
| Bar_q | 24.25% | 0.3774 | 0.3796 |
| σ | 0.007118 | 0.010910 | 0.011954 |
| أعلى في الـ95 | 24.73% | 0.3829 | 0.4041 |
| وسيط الـ95 | 22.60% | 0.3549 | 0.3578 |
| DELTA | 0.012965 | 0.023879 | 0.023572 |
| بذور فوق البار | 20/20 | 20/20 | 20/20 |

## A3 على عينة الـ15%

| الشرط | المطلوب | د | هـ | و |
|---|---:|---:|---:|---:|
| كلمات حقيقية | ≥50% | 50.75% | 49.45% | 46.16% |
| تغطية | ≥50% | 38.01% | 36.08% | 32.92% |
| أطول سلسلة | ≥20 | 11 | 11 | 12 |

## الإنتروبيات

| | د | هـ | و |
|---|---:|---:|---:|
| H0 | 3.559290 | 3.354294 | 3.426665 |
| H1c | 2.461021 | 2.561881 | 2.586806 |
| H1w | 2.073230 | 1.938353 | 2.225764 |

## أول ٥٠ كلمة

**هـ**
```
haiee tlai ei eralla nai nago ngoe t gai narno uago zai ti t gali mralla nai eue nai nai paa uealli nolo ti tlalla nan naago noe pagalla uo ualla trooo troae vararo nlai palla tlalla ti tlaa uali t moai nalla qai galla tioo nano tliao triai mafo
```

**و**
```
honau elon an adorri lon lova tviu e pon lolra tova don en e porn ldorri lon aua ton ton toi taorrn lila en elorri lol toova tiu tovorri ta torri ediia ediou noloda tron torri elorri en eloi torn e lion torri qon iorri emia lora elnoa ednon lofa
```

## أول ٢٠٠ حرف

**هـ**
```
haieetlaieierallanainagongoetgainarnouagozaititgalimrallanaieuenainaipaaueallinolotitlallanannaagonoepagallauouallatroootroaevararonlaipallatlallatitlaaualitmoainallaqaigallatioonanotliaotriaimafotemo
```

**و**
```
honauelonanadorrilonlovatviueponlolratovadonenepornldorrilonauatontontoitaorrnlilaenelorriloltoovatiutovorritatorriediiaediounolodatrontorrielorrieneloitorneliontorriqoniorriemialoraelnoaednonlofaeula
```

## الملفات

| الملف | الوصف |
|---|---|
| `/downloads/z/m6.py` | سكربت الفرعين (مود E و W) |
| `/downloads/z/m6E_result.json` · `/downloads/z/m6W_result.json` | كل الأرقام والخريطة والبذور |
| `/downloads/z/m6E.log` · `/downloads/z/m6W.log` | سجلات التشغيل |
