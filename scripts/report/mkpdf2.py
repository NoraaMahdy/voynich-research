#!/usr/bin/env python3
# Arabic RTL PDF: reshape+bidi per line, mixed-script runs (Arabic font + Latin font).
import re
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('AR','/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'))
pdfmetrics.registerFont(TTFont('ARB','/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'))
pdfmetrics.registerFont(TTFont('LT','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('LTB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))

W,H=A4
LM=46; RM=46; TM=48; BM=46
CW=W-LM-RM
FS=10.5

AR_SET=set('ابتثجحخدذرزسشصضطظعغفقكلمنهويىءأإآؤئةًٌٍَُِّْـ')
def is_ar(ch):
    o=ord(ch)
    return ch in AR_SET or 0x600<=o<=0x6FF or 0xFB50<=o<=0xFEFF or ch.isdigit() or ch==' ' or ch in '،؛؟٪٫٬'

def segments(visual):
    out=[]; cur=''; curar=None
    for ch in visual:
        a=is_ar(ch)
        if curar is None or a==curar:
            cur+=ch; curar=a
        else:
            out.append((cur,curar)); cur=ch; curar=a
    if cur: out.append((cur,curar))
    return out


NUM=re.compile(r'[+\-\u2212]?\d[\d.,]*%?')
def protect(t):
    return NUM.sub(lambda m: '\u200e'+m.group(0)+'\u200e', t)

def line_width(t,size,bold=False):
    v=get_display(arabic_reshaper.reshape(protect(t)), base_dir='R'); tot=0
    for seg,isar in segments(v):
        f=('ARB' if bold else 'AR') if isar else ('LTB' if bold else 'LT')
        tot+=pdfmetrics.stringWidth(seg,f,size)
    return tot

def draw_line(c,t,size,x_right,y,bold=False):
    v=get_display(arabic_reshaper.reshape(protect(t)), base_dir='R')
    segs=segments(v)
    tot=0
    for seg,isar in segs:
        f=('ARB' if bold else 'AR') if isar else ('LTB' if bold else 'LT')
        tot+=pdfmetrics.stringWidth(seg,f,size)
    x=x_right-tot
    for seg,isar in segs:
        f=('ARB' if bold else 'AR') if isar else ('LTB' if bold else 'LT')
        c.setFont(f,size); c.drawString(x,y,seg)
        x+=pdfmetrics.stringWidth(seg,f,size)

class Doc:
    def __init__(s,path):
        s.c=canvas.Canvas(path,pagesize=A4); s.y=H-TM
    def newpage(s): s.c.showPage(); s.y=H-TM
    def need(s,h):
        if s.y-h<BM: s.newpage()
    def para(s,t,size=FS,bold=False,indent=0,bullet=False,lead=None,color=(0,0,0)):
        lead=lead or size*1.62
        ind=indent+(14 if bullet else 0)
        words=t.split(); line=''; first=True
        def emit(txt,isfirst):
            s.need(lead)
            s.c.setFillColorRGB(*color)
            draw_line(s.c,txt,size,W-RM-ind,s.y-size*0.92,bold=bold)
            if bullet and isfirst:
                s.c.setFont('LT',size); s.c.setFillColorRGB(*color)
                s.c.drawRightString(W-RM-3,s.y-size*0.90,'\u2022')
            s.y-=lead
        for w in words:
            cand=(line+' '+w).strip()
            if line_width(cand,size,bold)>CW-ind and line:
                emit(line,first); first=False; line=w
            else: line=cand
        if line: emit(line,first)
    def h1(s,t):
        s.need(34); s.c.setFillColorRGB(0,0,0)
        draw_line(s.c,t,15.5,W-RM,s.y-13,bold=True); s.y-=28
    def h2(s,t):
        s.need(32); s.y-=4; s.c.setFillColorRGB(0,0,0)
        draw_line(s.c,t,11.8,W-RM,s.y-11,bold=True); s.y-=15
        s.c.setStrokeColorRGB(.55,.55,.55); s.c.setLineWidth(.6)
        s.c.line(LM,s.y,W-RM,s.y); s.y-=11
    def gap(s,h=5): s.y-=h
    def table(s,headers,rows,widths,size=9.5,center=True):
        rh=size*2.1
        s.need(rh*(len(rows)+1)+6)
        x=W-RM; xs=[]
        for w in widths: xs.append(x); x-=w
        def cell(cx,w,txt,bold):
            tw=line_width(txt,size,bold)
            if center:
                xr=cx-(w-tw)/2
            else:
                xr=cx-5
            draw_line(s.c,txt,size,xr,s.y-rh+size*0.75,bold=bold)
        s.c.setFillColorRGB(.90,.90,.90); s.c.rect(W-RM-sum(widths),s.y-rh,sum(widths),rh,fill=1,stroke=0)
        s.c.setFillColorRGB(0,0,0)
        for i,h in enumerate(headers): cell(xs[i],widths[i],h,True)
        s.c.setStrokeColorRGB(.6,.6,.6); s.c.setLineWidth(.5)
        s.c.rect(W-RM-sum(widths),s.y-rh,sum(widths),rh)
        for i in range(1,len(widths)): s.c.line(xs[i],s.y,xs[i],s.y-rh)
        s.y-=rh
        for row in rows:
            s.need(rh)
            for i,v in enumerate(row): cell(xs[i],widths[i],v,False)
            s.c.setStrokeColorRGB(.78,.78,.78)
            s.c.rect(W-RM-sum(widths),s.y-rh,sum(widths),rh)
            for i in range(1,len(widths)): s.c.line(xs[i],s.y,xs[i],s.y-rh)
            s.y-=rh
        s.y-=7
    def box(s,lines,size=10.5):
        lead=size*1.6; h=len(lines)*lead+13
        s.need(h+4)
        s.c.setFillColorRGB(.94,.94,.94); s.c.rect(LM,s.y-h,CW,h,fill=1,stroke=0)
        s.c.setFillColorRGB(.35,.35,.35); s.c.rect(W-RM-3,s.y-h,3,h,fill=1,stroke=0)
        s.y-=6; s.c.setFillColorRGB(0,0,0)
        for l in lines:
            draw_line(s.c,l,size,W-RM-10,s.y-size*0.92); s.y-=lead
        s.y-=6
    def save(s): s.c.save()
