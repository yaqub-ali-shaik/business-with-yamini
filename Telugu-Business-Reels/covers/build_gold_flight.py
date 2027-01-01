"""Covers for reels 14 (gold, r2) and 15 (flight, r1): clean the Gemini sparkle, add titles and prices. python build_gold_flight.py"""
import os, cv2, numpy as np, subprocess
D=os.path.dirname(os.path.abspath(__file__))
def tag(x,y,s,txt,col,rot=0,extra=''): return f'<div class="p" style="left:{x}px;top:{y}px;font-size:{s}px;color:{col};transform:translate(-50%,-50%) rotate({rot}deg);{extra}">{txt}</div>'
INK='#1A1512'; GOLD='#F2BE4A'
V={
'14-gold/r2/a':("SAME GOLD","రెండు prices ఎందుకు?",185,96,"transform-origin:530px 1200px;transform:translateY(90px) scale(1.25);",1,
   tag(400,1512,60,"₹1.03L",'#157A3A')+tag(667,1470,60,"₹1.25L",'#C8231B')),
'14-gold/r2/b':("MAKING CHARGES","ఇంత ఎక్కువా?",145,140,"",1,tag(785,1385,118,"+25%",'#FFF6EC',19)),
'14-gold/r2/c':("WASTAGE","money మీదేనా?",200,128,"",1,""),
'15-flight/r1/a':("SAME FLIGHT","సగం price కే ఎలా?",175,110,"",1.45,
   tag(262,1385,108,"₹8,000",'#FF5A4A',3)+tag(795,1400,112,"₹4,000",'#5BE38A',2)),
'15-flight/r1/b':("FLIGHT TICKET","cheap గా ఎలా?",155,140,"",1.1,tag(542,1255,200,"₹4,000",INK,0.5)),
'15-flight/r1/c':("LAST MINUTE","ticket price ఎంత?",170,118,"",1,""),
}
def clean(im):
    im=im.astype(np.float32); h,w=im.shape[:2]; cx,cy,H=1400,2575,80
    d=im[cy-H:cy+H,cx-H:cx+H].copy(); yy,xx=np.mgrid[-H:H,-H:H]; rr=np.hypot(xx,yy); ring=(rr>62)&(rr<80)
    best=min(((dx,dy) for dx in range(-340,31,10) for dy in range(-340,31,10) if max(abs(dx),abs(dy))>=150 and cy+dy+H<=h and cx+dx+H<=w),
             key=lambda t:np.abs(im[cy+t[1]-H:cy+t[1]+H,cx+t[0]-H:cx+t[0]+H][ring]-d[ring]).mean())
    q=im[cy+best[1]-H:cy+best[1]+H,cx+best[0]-H:cx+best[0]+H].copy(); q+=d[ring].mean(0)-q[ring].mean(0)
    a=np.clip((76-rr)/16,0,1)[...,None]; im[cy-H:cy+H,cx-H:cx+H]=d*(1-a)+q*a; return np.clip(im,0,255)
def one(k):
    a,b,s1,s2,tf,gam,ex=V[k]
    P=f"{D}/{k}"
    if not os.path.exists(P+"/raw.png"): print("no image yet",k); return
    if not os.path.exists(P+"/clean.png"): cv2.imwrite(P+"/clean.png",clean(cv2.imread(P+"/raw.png")))
    im=cv2.imread(P+"/clean.png").astype(np.float32); cv2.imwrite(P+"/bg.png",(255*(im/255)**(1/gam)).astype(np.uint8))
    open(P+"/cover.html","w").write(f'''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806;overflow:hidden}}
.bg{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;{tf}}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.86) 0%,rgba(6,5,4,.6) 32%,rgba(6,5,4,0) 46%)}}
.p{{position:absolute;white-space:nowrap;font-family:Anton;line-height:1}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:300px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{300+int(s1*1.17)}px;font-size:{s2}px;color:{GOLD};text-shadow:0 0 50px rgba(242,190,74,.45),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="bg.png"><div class="shade"></div>{ex}
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div></body></html>''')
    r=subprocess.run(['node',os.path.expanduser('~/.claude/skills/ig-cover/scripts/cover.mjs'),'render',P+'/cover.html','--guides'],capture_output=True,text=True)
    print(k,[l.strip()[:170] for l in (r.stdout+r.stderr).splitlines() if any(w in l for w in('FAIL','READY','rror'))])
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex: list(ex.map(one,V))
