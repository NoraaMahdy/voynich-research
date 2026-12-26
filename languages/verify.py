# -*- coding: utf-8 -*-
"""إعادة التحقق من فهرس اللغات: الأحرف، نسبة أحرف الخط، وبصمة SHA-256 لكل ملف نص."""
import json, hashlib, os, sys, unicodedata

BLOCK={'ancient-greek':(0x0370,0x1FFF),'coptic':(0x2C80,0x2CFF),'syriac':(0x0700,0x074F),
 'armenian':(0x0530,0x058F),'georgian':(0x10A0,0x10FF),'church-slavonic':(0x0400,0x052F),
 'hebrew':(0x0590,0x05FF),'arabic':(0x0600,0x06FF),'avestan':(0x10B00,0x10B3F),
 'kharosthi':(0x10A00,0x10A5F),'brahmi':(0x11000,0x1107F),'linear-b':(0x10000,0x100FF),
 'cypriot-syllabary':(0x10800,0x1083F),'egyptian-hieroglyphs':(0x13000,0x1342F),
 'phoenician':(0x10900,0x1091F),'glagolitic':(0x2C00,0x2C5F),'runic':(0x16A0,0x16FF)}

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()

def main():
    here=os.path.dirname(os.path.abspath(__file__))
    m=json.load(open(os.path.join(here,'manifest.json'),encoding='utf-8'))
    bad=0
    for e in m['entries']:
        if not e['text_file']:
            print('%-22s %-12s  (لا ملف)'%(e['id'], e['status'])); continue
        p=os.path.join(here,'texts',os.path.basename(e['text_file']))
        lo,hi=BLOCK[e['id']]
        d=open(p,encoding='utf-8').read()
        tot=sum(1 for ch in d if not ch.isspace())
        n=sum(1 for ch in d if lo<=ord(ch)<=hi or unicodedata.category(ch)=='Mn')
        pct=round(100.0*n/max(tot,1),2)
        latin=sum(1 for ch in d if ('A'<=ch<='Z') or ('a'<=ch<='z'))
        ok = (tot==e['chars']) and (pct==e['native_pct']) and (sha(p)==e['text_sha256']) and latin==0
        if not ok: bad+=1
        print('%-22s %-12s chars=%7d/%7d native=%6.2f%%/%6.2f%% latin=%d sha=%s'%(
            e['id'], e['status'], tot, e['chars'], pct, e['native_pct'], latin, 'OK' if sha(p)==e['text_sha256'] else 'MISMATCH'))
    print('\n%s'%('PASS: كل الملفات مطابقة للفهرس' if bad==0 else f'FAIL: {bad} ملف مش مطابق'))
    return 1 if bad else 0

if __name__=='__main__':
    sys.exit(main())
