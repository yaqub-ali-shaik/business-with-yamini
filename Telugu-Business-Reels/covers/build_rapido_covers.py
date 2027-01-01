"""Covers for reel 06 (Rapido). Reuses clean() from build_ipl_covers.py. Run: python build_rapido_covers.py"""
import cv2, numpy as np, os, subprocess
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
src=open('build_ipl_covers.py').read(); exec(src[src.index('def clean'):src.index('def one')])
T='''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806}}
.bg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.72) 0%,rgba(6,5,4,.45) 34%,rgba(6,5,4,0) 48%)}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:305px;height:118px}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:{t1}px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{t2}px;font-size:{s2}px;color:#F2BE4A;text-shadow:0 0 50px rgba(242,190,74,.45),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="../../bg/{img}_clean.png"><div class="shade"></div>{logo}
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div></body></html>'''
L='<img class="logo" src="../../bg/logo.png">'
C={'a-auto':dict(img='auto',logo=L,a='0% COMMISSION',b='ఎలా earn చేస్తుంది?',s1=136,s2=104,t1=445,t2=615),
   'b-inside':dict(img='inside',logo=L,a='COMMISSION ₹0',b='money ఎలా వస్తుంది?',s1=155,s2=98,t1=440,t2=625),
   'c-palm':dict(img='palm',logo=L,a='0% COMMISSION',b='రోజుకి ₹30 లోపే',s1=136,s2=112,t1=440,t2=600)}
# phone screen corners in inside.png (tl, tr, br, bl)
SCREEN=[(930,1646),(1024,1637),(1000,1866),(904,1868)]
def one(kv):
    k,v=kv; o=f"06-rapido/bg/{v['img']}_clean.png"; clean(f"06-rapido/bg/{v['img']}.png",o)
    if v['img']=='inside':
        im=cv2.imread(o); lg=cv2.imread('06-rapido/bg/logo.png')[100:470,120:1160]
        can=np.full((1000,440,3),0,np.uint8); h=int(400*370/1040); dark=255-cv2.cvtColor(lg,cv2.COLOR_BGR2GRAY)
        m=np.zeros((1000,440),np.float32); m[430:430+h,20:420]=cv2.resize((dark>150).astype(np.float32),(400,h),interpolation=cv2.INTER_AREA)
        M=cv2.getPerspectiveTransform(np.float32([(0,0),(440,0),(440,1000),(0,1000)]),np.float32(SCREEN))
        w=cv2.GaussianBlur(cv2.warpPerspective(m,M,(1512,2688)),(0,0),1.0)[...,None]
        cv2.imwrite(o,(im*(1-.92*w)).astype(np.uint8))
    d=f'06-rapido/r1/{k}'; os.makedirs(d,exist_ok=True); open(d+'/cover.html','w').write(T.format(**v))
    r=subprocess.run(['node',os.path.expanduser('~/.claude/skills/ig-cover/scripts/cover.mjs'),'render',d+'/cover.html','--guides'],capture_output=True,text=True)
    return k,[l.strip() for l in (r.stdout+r.stderr).splitlines() if any(w in l for w in('WARN','FAIL','READY','rror'))]
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(one,C.items()): print(*x)
W=Image.new('RGB',(1660,960),'white')
for i,k in enumerate(C): W.paste(Image.open(f'06-rapido/r1/{k}/cover.png').convert('RGB').resize((540,960)),(i*560,0))
W.save('06-rapido/r1/ALL-3.jpg',quality=92)
