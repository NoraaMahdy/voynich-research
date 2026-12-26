"""regen_strips.py - rebuild the ruler strip for one line, same crop/scale as the read.
usage: python3 regen_strips.py PAGE LINE --image PAGE_full.jpg [--out /tmp/s.png]
Reads bands.csv for ytop/ybot; strip = x from 0 to image width, scale 2.2, tiles of 760 px
stacked vertically, 5 px padding, 1px ruler with pixel x labels every 100 px.
"""
import argparse,csv,os,sys
from PIL import Image, ImageDraw
ap=argparse.ArgumentParser()
ap.add_argument('page'); ap.add_argument('line',type=int)
ap.add_argument('--image',required=True); ap.add_argument('--out',default=None)
ap.add_argument('--scale',type=float,default=2.2); ap.add_argument('--tile',type=int,default=760)
ap.add_argument('--pad',type=int,default=5)
a=ap.parse_args()
band=None
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bands.csv'))):
    if r['page']==a.page and int(r['line'])==a.line:
        if not r['ytop']: sys.exit('no band stored for %s L%d'%(a.page,a.line))
        band=(int(r['ytop']),int(r['ybot']))
        xr=(int(r['x0']),int(r['x1'])) if r['x0'] else (0,im0_w)
im=Image.open(a.image).convert('L')
W,H=im.size
im0_w=W
yt,yb=band
yt=max(0,yt-a.pad); yb=min(H,yb+a.pad)
s=a.scale
x0=max(0,xr[0]-40); x1=min(W,xr[1]+40)
crop=im.crop((x0,yt,x1,yb))
crop=crop.resize((int(crop.width*s),int(crop.height*s)),Image.LANCZOS)
tiles=[crop.crop((i,0,min(i+a.tile,crop.width),crop.height)) for i in range(0,crop.width,a.tile)]
TW=max(t.width for t in tiles); TH=crop.height
out=Image.new('L',(TW,sum(t.height+16 for t in tiles)),255)
d=ImageDraw.Draw(out); y=0
for i,t in enumerate(tiles):
    d.text((2,y+2),'x %d-%d'%(int(x0+i*a.tile/s),int(x0+min((i+1)*a.tile,crop.width)/s)),fill=0)
    for px in range(0,t.width,100):
        d.line([(px,y+12),(px,y+16)],fill=0)
        d.text((px+1,y+2),str(int(x0+(i*a.tile+px)/s)),fill=0)
    out.paste(t,(0,y+16)); y+=t.height+16
p=a.out or 'strip_%s_L%d.png'%(a.page,a.line)
out.save(p); print(p,out.size)
