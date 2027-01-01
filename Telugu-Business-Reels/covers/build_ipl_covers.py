"""Covers for IPL reels 08 and 09: photo scene + two title lines. Run: python build_ipl_covers.py"""
import cv2, numpy as np, os, subprocess
from PIL import Image
T='''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806}}
.bg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.72) 0%,rgba(6,5,4,.45) 32%,rgba(6,5,4,0) 46%)}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:{t1}px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{t2}px;font-size:{s2}px;color:{c};text-shadow:0 0 50px {g},0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="../../bg/{img}_clean.png"><div class="shade"></div>
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div></body></html>'''
GOLD=dict(c='#F2BE4A',g='rgba(242,190,74,.45)'); RED=dict(c='#FF4D3F',g='rgba(255,77,63,.45)')
S={'08-ipl-ten-seconds':{
 'a-stopwatch':dict(img='stopwatch',a='10 SECONDS',b='₹18 LAKHS',s1=165,s2=175,t1=300,t2=480,**GOLD),
 'b-tv':dict(img='tv',a='10 SEC AD',b='price ఎంత?',s1=190,s2=155,t1=300,t2=520,**GOLD),
 'c-camera':dict(img='camera',a='IPL 10 SEC AD',b='₹18 LAKHS',s1=150,s2=185,t1=300,t2=465,**GOLD)},
'09-ipl-rain':{
 'a-stumps':dict(img='stumps',a='MATCH CANCEL',b='₹100+ CRORES LOSS',s1=155,s2=118,t1=305,t2=490,**RED),
 'b-ticket':dict(img='ticket',a='వర్షం పడితే',b='₹100+ CRORES LOSS',s1=140,s2=118,t1=290,t2=530,**RED),
 'c-storm':dict(img='storm',a='IPL MATCH CANCEL',b='loss ఎంత?',s1=128,s2=165,t1=305,t2=460,**GOLD)}}
def clean(p,o):
    """Remove the Gemini sparkle: feathered neighbour texture, taken from whichever nearby patch matches the surround best."""
    im=cv2.imread(p).astype(np.float32); assert im.shape[:2]==(2688,1512),im.shape
    cx,cy,h=1400,2575,80
    d=im[cy-h:cy+h,cx-h:cx+h]; yy,xx=np.mgrid[-h:h,-h:h]; rr=np.hypot(xx,yy); ring=(rr>62)&(rr<80)
    best=min(((dx,dy) for dx in range(-340,31,10) for dy in range(-340,31,10) if max(abs(dx),abs(dy))>=150 and cy+dy+h<=2688 and cx+dx+h<=1512),
             key=lambda t:np.abs(im[cy+t[1]-h:cy+t[1]+h,cx+t[0]-h:cx+t[0]+h][ring]-d[ring]).mean())
    q=im[cy+best[1]-h:cy+best[1]+h,cx+best[0]-h:cx+best[0]+h].copy(); q+=d[ring].mean(0)-q[ring].mean(0)
    a=np.clip((76-rr)/16,0,1)[...,None]; im[cy-h:cy+h,cx-h:cx+h]=d*(1-a)+q*a
    cv2.imwrite(o,np.clip(im,0,255).astype(np.uint8))
def one(job):
    reel,k,v=job
    clean(f"{reel}/bg/{v['img']}.png",f"{reel}/bg/{v['img']}_clean.png")
    d=f'{reel}/r1/{k}'; os.makedirs(d,exist_ok=True); open(d+'/cover.html','w').write(T.format(**v))
    r=subprocess.run(['node',os.path.expanduser('~/.claude/skills/ig-cover/scripts/cover.mjs'),'render',d+'/cover.html','--guides'],capture_output=True,text=True)
    return k,[l.strip() for l in (r.stdout+r.stderr).splitlines() if any(w in l for w in('WARN','FAIL','READY','rror'))]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(one,[(r,k,v) for r,c in S.items() for k,v in c.items()]): print(*x)
for reel,cs in S.items():
    W=Image.new('RGB',(1660,960),'white')
    for i,k in enumerate(cs): W.paste(Image.open(f'{reel}/r1/{k}/cover.png').convert('RGB').resize((540,960)),(i*560,0))
    W.save(f'{reel}/r1/ALL-3.jpg',quality=92)
