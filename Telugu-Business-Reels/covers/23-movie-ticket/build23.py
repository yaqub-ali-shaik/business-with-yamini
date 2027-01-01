"""Reel 23 (movie ticket) covers, round 1: remove the Gemini star, add titles. python build23.py"""
import os, cv2, numpy as np, subprocess
D=os.path.dirname(os.path.abspath(__file__)); INK="#1A1512"
def tag(x,y,s,t,c,rot=0,ex=""): return f'<div class="p" style="left:{x}px;top:{y}px;font-size:{s}px;color:{c};transform:translate(-50%,-50%) rotate({rot}deg);{ex}">{t}</div>'
V={"a":("₹100 CRORES","profit ఎంత?",165,150,"",(280,930,520,680)),
   "b":("₹100 TICKET","producer కి ఎంత?",172,112,tag(312,1052,106,"₹28","#C8231B",-13)+tag(712,1052,150,"₹72",INK,8),(180,880,740,700)),
   "c":("MOVIE HIT","loss ఎందుకు?",190,132,tag(540,893,170,"₹100 CR","#3A1D08",0,"opacity:.88"),(230,1180,620,560))}
def star():
    """The Gemini star is see-through white: read its exact strength from the dark seat in picture c."""
    c=cv2.imread(f"{D}/r1/c/raw.png").astype(np.float32)[2506:2646,1330:1470]; e=np.ones((140,140),bool); e[14:126,14:126]=False
    b=np.median(c[e],0); a=((c-b)/(255-b)).mean(2); return np.where(a<.03,0,a)[...,None]
def clean(im):
    a=star(); o=im.astype(np.float32); r=o[2506:2646,1330:1470]; o[2506:2646,1330:1470]=(r-a*255)/(1-a); return np.clip(o,0,255).astype(np.uint8)
for k,(a,b,s1,s2,ex,(x,y,w,h)) in V.items():
    P=f"{D}/r1/{k}"; cv2.imwrite(P+"/bg.png",clean(cv2.imread(P+"/raw.png")))
    open(P+"/cover.html","w").write(f'''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806;overflow:hidden}}
.bg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover;{"transform:translateY(145px)" if k=="c" else ""}}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.8) 0%,rgba(6,5,4,.6) 28%,rgba(6,5,4,0) 44%)}}
.p{{position:absolute;white-space:nowrap;font-family:Anton;line-height:1}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:{302 if k!="c" else 290}px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{300+int(s1*1.17) - (14 if k=="c" else 0)}px;font-size:{s2}px;color:#F2BE4A;text-shadow:0 0 50px rgba(242,190,74,.45),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="bg.png"><div class="shade"></div>{ex}
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div><div data-role="subject" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div></body></html>''')
R=[(k,subprocess.Popen(["node",os.path.expanduser("~/.claude/skills/ig-cover/scripts/cover.mjs"),"render",f"{D}/r1/{k}/cover.html","--guides"],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)) for k in V]
for k,p in R: print("==",k,p.communicate()[0][-900:])
cv2.imwrite(f"{D}/r1/ALL-3.jpg",np.hstack([cv2.resize(cv2.imread(f"{D}/r1/{k}/cover.png"),(720,1280),interpolation=cv2.INTER_AREA) for k in V]))
