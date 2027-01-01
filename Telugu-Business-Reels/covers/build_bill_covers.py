"""Covers for reel 16 (current bill): Gemini photo scene + printed numbers + two title lines. Run inside covers/."""
import cv2, numpy as np, os, subprocess
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
R='16-current-bill'; FH='../blender/assets/fonts/NumHeavy.ttf'; FM='../blender/assets/fonts/NumMedium.ttf'; K=1512/545
src=open('build_rapido_covers.py').read(); T=src[src.index("T='''")+5:src.index("</html>'''")+7]
def clean(im):      # Gemini sparkle: star mask + inpaint
    cx,cy=1400,2577; m=np.zeros(im.shape[:2],np.uint8); yy,xx=np.mgrid[-75:76,-75:76]
    m[cy-75:cy+76,cx-75:cx+76]=((np.abs(xx)**.62+np.abs(yy)**.62)<62**.62).astype(np.uint8)*255
    return cv2.inpaint(im,cv2.dilate(m,np.ones((7,7),np.uint8)),7,cv2.INPAINT_TELEA)
def ink(im,mask,quad,color,a=.92):
    h,w=mask.shape; M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),np.float32(quad))
    k=cv2.GaussianBlur(cv2.warpPerspective(mask.astype(np.float32)/255,M,(im.shape[1],im.shape[0])),(0,0),1.1)[...,None]*a
    return (im*(1-k)+np.array(color,np.float32)*k).astype(np.uint8)
def layer(w,h,items):
    L=Image.new('L',(w,h),0); d=ImageDraw.Draw(L)
    for x,y,t,f,s,an in items: d.text((x,y),t,font=ImageFont.truetype(f,s),fill=255,anchor=an)
    return L
for n in ('meter','bill','bulb'):
    im=clean(cv2.imread(f'{R}/bg/{n}.png'))
    if n=='bill':
        q=[(x*K,y*K) for x,y in ((164,385),(305,357),(368,602),(230,636))]
        A=layer(600,1080,[(300,70,'1 MONTH',FH,74,'mm'),(40,230,'200 units',FM,72,'lm'),(300,370,'₹930',FH,170,'mm'),(40,620,'201 units',FM,72,'lm')])
        d=ImageDraw.Draw(A); d.line((40,140,560,140),fill=200,width=5); d.line((40,520,560,520),fill=200,width=5)
        im=ink(im,np.array(A),q,(34,30,28)); im=ink(im,np.array(layer(600,1080,[(300,770,'₹1,150',FH,158,'mm')])),q,(30,26,190))
    if n=='bulb':
        q=[(x*K,y*K) for x,y in ((313,776),(436,768),(441,846),(316,858))]
        im=ink(im,np.array(layer(600,370,[(300,185,'+₹220',FH,176,'mm')])),q,(225,240,248),.96)
    cv2.imwrite(f'{R}/bg/{n}_clean.png',im)
C={'a-meter':dict(img='meter',logo='',a='1 UNIT EXTRA',b='bill ఎంత?',s1=165,s2=150,t1=300,t2=490),
   'b-bill':dict(img='bill',logo='',a='CURRENT BILL',b='₹220 ఎక్కువ!',s1=165,s2=132,t1=290,t2=480),
   'c-bulb':dict(img='bulb',logo='',a='CURRENT BILL',b='1 unit కి ఇంతా?',s1=165,s2=130,t1=300,t2=490)}
def one(kv):
    k,v=kv; d=f'{R}/r1/{k}'; os.makedirs(d,exist_ok=True); open(d+'/cover.html','w').write(T.format(**v))
    r=subprocess.run(['node',os.path.expanduser('~/.claude/skills/ig-cover/scripts/cover.mjs'),'render',d+'/cover.html','--guides'],capture_output=True,text=True,timeout=45)
    return k,[l.strip() for l in (r.stdout+r.stderr).splitlines() if any(w in l for w in('WARN','FAIL','READY','rror'))]
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(one,C.items()): print(*x)
W=Image.new('RGB',(1660,960),'white')
for i,k in enumerate(C): W.paste(Image.open(f'{R}/r1/{k}/cover.png').convert('RGB').resize((540,960)),(i*560,0))
W.save(f'{R}/r1/ALL-3.jpg',quality=92)
