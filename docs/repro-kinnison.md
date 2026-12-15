# إعادة تشغيل كود كينيسون (OrcusLabs/voynich)

التاريخ: 2026-12-15T16:17:18+02:00
بيئة التنفيذ: Python 3.10.12 على Linux 7.3.4، مكتبة بايثون القياسية فقط (السكربت بيستورد: argparse, math, random, collections, os, sys, typing, csv)
المستودع: https://github.com/OrcusLabs/voynich عند الكوميت 1066db693ac60b10b7509a7aeeb3e708e1433e23 (2026-09-11 Update README.md)

## هاشات الملفات المستخدمة
ab6f89c1e33352c030e9c9a81ff494b1743e9af3a3a59b95e37c979e39267f21  LSI.txt
f499a53b355ee6efe590e599275278f3f72c27c223337a8eaef8aebc8601fb6c  vw_suite.py
03f18acf0eb03c32b39f10358e6887e399b925b8ec2384783d1a8610a3d84f13  pg18837_latin_source.txt.txt
381f47370efa6115a8af00f72c804b849b743c493902c70e912679cfcb22b2f5  pg18837_naibbe_ciphered.txt.txt
0a2a815cc437679412b3516b7ddea07d4a1ff3ec990714db468d00651d4d4251  pg57184.txt
b87d2858e94d87c346b99efc3a8346c8344d2a0a99ed0ca2eb04cba82e313db7  pg11940.txt

## الملفان المنشوران
89a51efedfb9876375ba1e628be4d3a08067d230cffc19ba35ac52317cd359a1  /downloads/p2.pdf
fc6582c941396485f678fbe6cf52d088886e9b95236247aed24d374f7837a5b5  /downloads/p1.pdf

## الأوامر والأزمنة (سجل التشغيل)
### 2026-12-15T16:09:36+02:00 CMD: python3 vw_suite.py --preset recipe --train_sides v --test_sides r

=== Voynich Structural Analysis ===
Preset: recipe
Train sides: v   Test sides: r
Transcriber: H
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: none   Seed: 1234
Train folios: 11   Test folios: 12
Train tokens: 4392   Test tokens: 5097

Bigram legality reject %: 0.8436
Bigram BPC (BPC2):        2.3124
Trigram BPC (BPC3):       2.0731
ΔBPC (BPC2−BPC3):         0.2393

Positional BPC
  initial: 3.1657
  medial:  3.2967
  final:   2.3682

Levenshtein ≤1 overlap
  token %: 94.9382
  type %:  85.7539

ELAPSED 1286ms

### 2026-12-15T16:09:37+02:00 CMD: python3 vw_suite.py --preset herbal --train_sides r --test_sides v

=== Voynich Structural Analysis ===
Preset: herbal
Train sides: r   Test sides: v
Transcriber: H
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: none   Seed: 1234
Train folios: 59   Test folios: 59
Train tokens: 5404   Test tokens: 4960

Bigram legality reject %: 0.5645
Bigram BPC (BPC2):        2.4475
Trigram BPC (BPC3):       2.1974
ΔBPC (BPC2−BPC3):         0.2501

Positional BPC
  initial: 3.0711
  medial:  3.3294
  final:   2.6116

Levenshtein ≤1 overlap
  token %: 95.8468
  type %:  88.1708

ELAPSED 1376ms

### 2026-12-15T16:09:38+02:00 CMD: python3 vw_suite.py --preset between --train_sides r --test_sides v

=== Voynich Structural Analysis ===
Preset: between
Train sides: r   Test sides: v
Transcriber: H
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: none   Seed: 1234
Train folios: 41   Test folios: 43
Train tokens: 6858   Test tokens: 7041

Bigram legality reject %: 0.4687
Bigram BPC (BPC2):        2.4226
Trigram BPC (BPC3):       2.1767
ΔBPC (BPC2−BPC3):         0.2459

Positional BPC
  initial: 3.0649
  medial:  3.3620
  final:   2.3462

Levenshtein ≤1 overlap
  token %: 94.9013
  type %:  84.2687

ELAPSED 2168ms

### 2026-12-15T16:09:41+02:00 CMD: python3 vw_suite.py --preset all --train_sides r --test_sides v

=== Voynich Structural Analysis ===
Preset: all
Train sides: r   Test sides: v
Transcriber: H
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: none   Seed: 1234
Train folios: 112   Test folios: 113
Train tokens: 17359   Test tokens: 16393

Bigram legality reject %: 0.2013
Bigram BPC (BPC2):        2.4283
Trigram BPC (BPC3):       2.1646
ΔBPC (BPC2−BPC3):         0.2637

Positional BPC
  initial: 3.1514
  medial:  3.3556
  final:   2.4536

Levenshtein ≤1 overlap
  token %: 97.0719
  type %:  88.3977

ELAPSED 7470ms

### 2026-12-15T16:09:51+02:00 CMD: python3 vw_suite.py --preset all --train_sides r --test_sides v --transcriber F

=== Voynich Structural Analysis ===
Preset: all
Train sides: r   Test sides: v
Transcriber: F
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: none   Seed: 1234
Train folios: 103   Test folios: 99
Train tokens: 15974   Test tokens: 14600

Bigram legality reject %: 0.0890
Bigram BPC (BPC2):        2.3433
Trigram BPC (BPC3):       2.0659
ΔBPC (BPC2−BPC3):         0.2774

Positional BPC
  initial: 3.1719
  medial:  3.3366
  final:   2.4275

Levenshtein ≤1 overlap
  token %: 97.8151
  type %:  90.7526

ELAPSED 5499ms

### 2026-12-15T16:09:56+02:00 CMD: python3 vw_suite.py --preset all --train_sides r --test_sides v --transcriber C

=== Voynich Structural Analysis ===
Preset: all
Train sides: r   Test sides: v
Transcriber: C
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: none   Seed: 1234
Train folios: 71   Test folios: 74
Train tokens: 8049   Test tokens: 7616

Bigram legality reject %: 0.3414
Bigram BPC (BPC2):        2.3923
Trigram BPC (BPC3):       2.1357
ΔBPC (BPC2−BPC3):         0.2566

Positional BPC
  initial: 3.0892
  medial:  3.3581
  final:   2.3920

Levenshtein ≤1 overlap
  token %: 96.6518
  type %:  88.4104

ELAPSED 2205ms

### 2026-12-15T16:09:58+02:00 CMD: python3 vw_suite.py --preset all --train_sides r --test_sides v --transcriber U

=== Voynich Structural Analysis ===
Preset: all
Train sides: r   Test sides: v
Transcriber: U
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: none   Seed: 1234
Train folios: 53   Test folios: 68
Train tokens: 3855   Test tokens: 5862

Bigram legality reject %: 1.0235
Bigram BPC (BPC2):        2.4955
Trigram BPC (BPC3):       2.2790
ΔBPC (BPC2−BPC3):         0.2165

Positional BPC
  initial: 3.0526
  medial:  3.3886
  final:   2.5911

Levenshtein ≤1 overlap
  token %: 94.0464
  type %:  83.4217

ELAPSED 1497ms

### 2026-12-15T16:10:01+02:00 CMD: python3 vw_suite.py --corpus text --text_file pg18837_latin_source.txt.txt --min_len 2 --K 0.1

=== Text Control Structural Analysis ===
Text file: pg18837_latin_source.txt.txt
Min token length: 2   K: 0.1
Randomize: none   Seed: 1234
Train tokens: 15369   Test tokens: 15370

Bigram legality reject %: 0.0390
Bigram BPC (BPC2):        3.5036
Trigram BPC (BPC3):       2.9029
ΔBPC (BPC2−BPC3):         0.6007

Positional BPC
  initial: 4.0717
  medial:  3.8966
  final:   3.2639

Levenshtein ≤1 overlap
  token %: 82.4268
  type %:  59.2864

ELAPSED 14470ms

### 2026-12-15T16:10:16+02:00 CMD: python3 vw_suite.py --corpus text --text_file pg18837_naibbe_ciphered.txt.txt --min_len 2 --K 0.1
Warning: Gutenberg START/END markers not found; using full text.
### 2026-12-15T16:12:34+02:00 CMD: python3 vw_suite.py --preset recipe --train_sides r --test_sides v --randomize within_tokens --rand_seed 1

=== Voynich Structural Analysis ===
Preset: recipe
Train sides: r   Test sides: v
Transcriber: H
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: within_tokens   Seed: 1
Train folios: 12   Test folios: 11
Train tokens: 5097   Test tokens: 4392

Bigram legality reject %: 51.9353
Bigram BPC (BPC2):        6.7238
Trigram BPC (BPC3):       5.9427
ΔBPC (BPC2−BPC3):         0.7811

Positional BPC
  initial: 5.9962
  medial:  4.7635
  final:   7.7026

Levenshtein ≤1 overlap
  token %: 23.3834
  type %:  15.9815

ELAPSED 4424ms

### 2026-12-15T16:12:39+02:00 CMD: python3 vw_suite.py --preset recipe --train_sides r --test_sides v --randomize global_chars --rand_seed 1

=== Voynich Structural Analysis ===
Preset: recipe
Train sides: r   Test sides: v
Transcriber: H
Min token length: 2   K: 0.1
Splat handling: DROP TOKENS WITH !
Randomize: global_chars   Seed: 1
Train folios: 12   Test folios: 11
Train tokens: 5097   Test tokens: 4392

Bigram legality reject %: 67.0993
Bigram BPC (BPC2):        7.7643
Trigram BPC (BPC3):       6.2128
ΔBPC (BPC2−BPC3):         1.5515

Positional BPC
  initial: 6.1376
  medial:  4.7745
  final:   8.0112

Levenshtein ≤1 overlap
  token %: 14.1621
  type %:  11.3975

ELAPSED 4851ms

## تشغيلات نصوص غوتنبرغ/اللاتيني/النايبي
Warning: Gutenberg START/END markers not found; using full text.

=== Text Control Structural Analysis ===
Text file: pg18837_naibbe_ciphered.txt.txt
Min token length: 2   K: 0.1
Randomize: none   Seed: 1234
Train tokens: 63726   Test tokens: 63726

Bigram legality reject %: 0.0063
Bigram BPC (BPC2):        2.3418
Trigram BPC (BPC3):       2.0542
ΔBPC (BPC2−BPC3):         0.2876

Positional BPC
  initial: 3.1748
  medial:  3.3772
  final:   2.5199

Levenshtein ≤1 overlap
  token %: 99.9796
  type %:  99.8366

### pg57184

=== Text Control Structural Analysis ===
Text file: pg57184.txt
Min token length: 2   K: 0.1
Randomize: none   Seed: 1234
Train tokens: 34135   Test tokens: 34135

Bigram legality reject %: 0.3603
Bigram BPC (BPC2):        3.5112
Trigram BPC (BPC3):       3.0097
ΔBPC (BPC2−BPC3):         0.5015

Positional BPC
  initial: 4.0379
  medial:  3.9938
  final:   3.3404

Levenshtein ≤1 overlap
  token %: 90.7456
  type %:  65.7877

### pg11940

=== Text Control Structural Analysis ===
Text file: pg11940.txt
Min token length: 2   K: 0.1
Randomize: none   Seed: 1234
Train tokens: 40942   Test tokens: 40943

Bigram legality reject %: 0.0366
Bigram BPC (BPC2):        3.4100
Trigram BPC (BPC3):       2.9740
ΔBPC (BPC2−BPC3):         0.4360

Positional BPC
  initial: 3.8337
  medial:  3.7874
  final:   2.3588

Levenshtein ≤1 overlap
  token %: 83.3696
  type %:  57.2807

