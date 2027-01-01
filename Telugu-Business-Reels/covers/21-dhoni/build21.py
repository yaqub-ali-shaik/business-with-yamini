"""Reel 21 (Dhoni 4 crores) covers, round 1: clean the Gemini sparkle, real CSK logo + official IPL photos, 3 titles."""
import os, cv2, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
TX="position:absolute;font:400 {s}px/1 Anton;white-space:nowrap;"
EXTRA={"a":'<div style="'+TX.format(s=400)+'left:0;width:1080px;top:1325px;text-align:center;color:#16307f;opacity:.88;filter:blur(1.2px)">7</div>',
"b":'''<img src="../../jadeja_csk_2025.png" style="position:absolute;left:-150px;top:905px;height:900px;filter:brightness(.94) drop-shadow(0 0 40px rgba(0,0,0,.6))">
<img src="../../dhoni_csk_2025.png" style="position:absolute;left:345px;top:865px;height:960px;filter:drop-shadow(0 0 40px rgba(0,0,0,.75))">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,0) 64%,rgba(6,5,4,.9) 81%,#060504 94%)"></div>
<div style="'''+TX.format(s=150)+'''left:60px;top:1475px;color:#F2BE4A;text-shadow:0 6px 24px #000">₹18 CR</div>
<div style="'''+TX.format(s=150)+'''left:640px;top:1475px;color:#FF4D3F;text-shadow:0 6px 24px #000">₹4 CR</div>''',
"c":'<div style="'+TX.format(s=88)+'left:528px;top:1390px;width:160px;text-align:center;color:#fff;line-height:1.08;transform:rotate(-3deg);text-shadow:0 3px 10px rgba(90,0,0,.55)">₹4<br>CR</div>'}
V={"a":("DHONI కి ₹4 CRORES","ఎందుకు తక్కువ?",126,112,(230,960,620,700)),
   "b":("DHONI SALARY","ఎందుకు తక్కువ?",168,112,(90,900,900,560)),
   "c":("DHONI PRICE","ఎందుకు తగ్గింది?",178,112,(230,940,760,700))}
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
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.75) 0%,rgba(6,5,4,{.78 if k=='c' else .55}) 38%,rgba(6,5,4,0) 50%)}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:250px;height:200px;filter:drop-shadow(0 6px 24px rgba(0,0,0,.7))}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:470px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{470+int(s1*1.17)+14}px;font-size:{s2}px;color:#F2BE4A;text-shadow:0 0 50px rgba(242,190,74,.45),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="bg.png"><div class="shade"></div>{EXTRA[k]}<img class="logo" src="../../logo-csk.png">
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div><div data-role="subject" style="position:absolute;left:{x}px;top:{y}px;width:{w0}px;height:{h0}px"></div></body></html>''')
