"""Reel 24 (Blinkit) covers, round 1: remove the Gemini sparkle, real Blinkit logo, 3 titles. Run: build24.py a b c"""
import os, sys, cv2, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
V={"a":("₹184 CRORES","profit ఎలా వచ్చింది?",184,100,(110,815,610,900)),
   "b":("1 ORDER కి","profit ఎంతో తెలుసా?",178,98,(180,660,870,1050)),
   "c":("1 ORDER PROFIT","₹5 మాత్రమేనా?",168,132,(150,900,780,800))}
def overlay(im,rgba,quad,gain=1.0):
    """Lay a transparent picture on 4 corners of the photo (TL,TR,BR,BL, raw pixels), keeping the photo's shading."""
    h,w=rgba.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad)); H,W=im.shape[:2]
    p=rgba.astype(np.float32); p[...,:3]*=p[...,3:]/255; q=cv2.warpPerspective(p,M,(W,H),flags=cv2.INTER_AREA); a=q[...,3:]/255
    return im*(1-a)+q[...,:3]*gain
def dark_logo():
    l=cv2.imread(f"{D}/logo-blinkit.png",-1); ys,xs=np.where(l[...,3]>0); l=l[ys.min():ys.max()+1,xs.min():xs.max()+1]; r=l[...,2]>l[...,1]; l[r,:3]=(28,26,26); return l
COIN=""
if os.path.exists(f"{D}/r1/c/raw.png"):                      # find the blank coin, engrave Rs 5 on it
    g=cv2.imread(f"{D}/r1/c/raw.png",0); x0,y0=600,1840; c=cv2.HoughCircles(cv2.GaussianBlur(g[y0:y0+300,x0:x0+300],(7,7),0),cv2.HOUGH_GRADIENT,1,200,param1=90,param2=20,minRadius=95,maxRadius=140)[0][0]
    X0,Y0,R0=(c[0]+x0)/1.4,(c[1]+y0)/1.4,c[2]/1.4; print("coin",X0,Y0,R0)
    COIN=f'<div style="position:absolute;left:{X0-100:.0f}px;top:{Y0-R0*.60:.0f}px;width:200px;text-align:center;font:400 {R0*1.12:.0f}px/{R0*1.2:.0f}px Anton;color:rgba(88,58,14,.92);text-shadow:0 2px 0 rgba(255,236,170,.75),0 -1px 1px rgba(50,30,5,.6);transform:rotate(-4deg)">₹5</div>'
for k in sys.argv[1:] or "abc":
    a,b,s1,s2,(x,y,w0,h0)=V[k]; im=cv2.imread(f"{D}/r1/{k}/raw.png"); h,w=im.shape[:2]
    im=im.astype(np.float32); cx,cy,H=1400,2576,90          # sparkle: matched patch from close by, soft edge
    d=im[cy-H:cy+H,cx-H:cx+H].copy(); yy,xx=np.mgrid[-H:H,-H:H]; rr=np.hypot(xx,yy); ring=(rr>66)&(rr<88)
    best=min(((dx,dy) for dx in range(-420,23,6) for dy in range(-420,23,6) if max(abs(dx),abs(dy))>=170 and cy+dy+H<=h and cx+dx+H<=w),key=lambda t:np.abs(im[cy+t[1]-H:cy+t[1]+H,cx+t[0]-H:cx+t[0]+H][ring]-d[ring]).mean())
    q=im[cy+best[1]-H:cy+best[1]+H,cx+best[0]-H:cx+best[0]+H].copy(); q+=d[ring].mean(0)-q[ring].mean(0)
    al=np.clip((84-rr)/16,0,1)[...,None]; im[cy-H:cy+H,cx-H:cx+H]=d*(1-al)+q*al
    if k=="a": im=overlay(im,dark_logo(),[[203,1662],[446,1660],[448,1716],[206,1719]],.8)
    cv2.imwrite(f"{D}/r1/{k}/bg.png",np.clip(im,0,255).astype(np.uint8))
    X={"a":"","b":'<div style="position:absolute;left:513px;top:1290px;width:150px;text-align:center;font:400 60px/1 Anton;color:#1c1a14;transform:rotate(1deg)">₹520</div>',"c":COIN}[k]
    open(f"{D}/r1/{k}/cover.html","w").write(f'''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806}}
.bg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.72) 0%,rgba(6,5,4,{dict(a=.5,b=.5,c=.78)[k]}) {dict(a=34,b=34,c=37)[k]}%,rgba(6,5,4,0) {dict(a=43,b=42,c=47)[k]}%)}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:262px;height:86px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.7))}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:372px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{372+int(s1*1.17)}px;font-size:{s2}px;color:#F2BE4A;text-shadow:0 0 50px rgba(242,190,74,.4),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><div style="position:absolute;inset:0;transform:translateY({dict(a=0,b=60,c=120)[k]}px)"><img class="bg" src="bg.png">{X}</div><div class="shade"></div><img class="logo" src="../../logo-blinkit.png">
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div><div data-role="subject" style="position:absolute;left:{x}px;top:{y}px;width:{w0}px;height:{h0}px"></div></body></html>''')
