"""Reel 20 (RCB sale) covers, round 1: clean the Gemini sparkle, real RCB logo, 3 titles."""
import os, cv2, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
V={"a":("RCB PRICE","₹16,660 CRORES",178,140,(190,860,700,620)),
   "b":("RCB SOLD","ఎవరు కొన్నారు?",190,130,(190,1130,850,620)),
   "c":("RCB అమ్మేశారు","ఎందుకో తెలుసా?",135,112,(100,1040,880,620))}
TAG='<div style="position:absolute;left:440px;top:600px;width:200px;height:250px;background:linear-gradient(180deg,#05070b 0%,#05070b 82%,rgba(5,7,11,0) 100%);-webkit-mask-image:linear-gradient(90deg,transparent,#000 30%,#000 70%,transparent)"></div><div style="position:absolute;left:391px;top:1085px;width:300px;text-align:center;font:400 124px/1 Anton;color:#fff;text-shadow:0 3px 10px rgba(90,0,0,.55);transform:rotate(.6deg)">SOLD</div>'
for k,(a,b,s1,s2,(x,y,w0,h0)) in V.items():
    im=cv2.imread(f"{D}/r1/{k}/raw.png"); h,w=im.shape[:2]
    im=im.astype(np.float32); cx,cy,H=1400,2576,80
    d=im[cy-H:cy+H,cx-H:cx+H]; yy,xx=np.mgrid[-H:H,-H:H]; rr=np.hypot(xx,yy); ring=(rr>54)&(rr<76)
    best=min(((dx,dy) for dx in range(-340,31,10) for dy in range(-340,31,10) if max(abs(dx),abs(dy))>=150 and cy+dy+H<=h and cx+dx+H<=w),
             key=lambda t:np.abs(im[cy+t[1]-H:cy+t[1]+H,cx+t[0]-H:cx+t[0]+H][ring]-d[ring]).mean())
    q=im[cy+best[1]-H:cy+best[1]+H,cx+best[0]-H:cx+best[0]+H].copy(); q+=d[ring].mean(0)-q[ring].mean(0)
    al=np.clip((70-rr)/14,0,1)[...,None]; im[cy-H:cy+H,cx-H:cx+H]=d*(1-al)+q*al
    cv2.imwrite(f"{D}/r1/{k}/bg.png",np.clip(im,0,255).astype(np.uint8))
    open(f"{D}/r1/{k}/cover.html","w").write(f'''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806}}
.bg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.75) 0%,rgba(6,5,4,.6) 36%,rgba(6,5,4,0) 46%)}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:252px;height:200px;filter:drop-shadow(0 6px 24px rgba(0,0,0,.7))}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:462px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{462+int(s1*1.17)+(42 if k=='c' else 0)}px;font-size:{s2}px;color:#F2BE4A;text-shadow:0 0 50px rgba(242,190,74,.45),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="bg.png"><div class="shade"></div><img class="logo" src="../../logo-rcb.png">{TAG if k=="a" else ""}
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div><div data-role="subject" style="position:absolute;left:{x}px;top:{y}px;width:{w0}px;height:{h0}px"></div></body></html>''')
