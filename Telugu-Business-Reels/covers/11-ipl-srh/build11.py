"""Reel 11 covers: clean the Gemini sparkle, put the real Sun TV logo on the TV screen, write the 3 title versions."""
import os, cv2, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
V={"a":("SRH OWNER","income ఎంత?",170,148,"srh"),
   "b":("SRH PRICE","ఎంతో తెలుసా?",180,135,"srh"),
   "c":("₹660 CRORES","cricket నుంచేనా?",160,118,"srh")}
for k,(a,b,s1,s2,logo) in V.items():
    im=cv2.imread(f"{D}/r1/{k}/raw.png"); h,w=im.shape[:2]
    im=im.astype(np.float32); cx,cy,H=1400,2575,80  # sparkle: feathered neighbour texture (same as build_ipl_covers.py)
    d=im[cy-H:cy+H,cx-H:cx+H]; yy,xx=np.mgrid[-H:H,-H:H]; rr=np.hypot(xx,yy); ring=(rr>62)&(rr<80)
    best=min(((dx,dy) for dx in range(-340,31,10) for dy in range(-340,31,10) if max(abs(dx),abs(dy))>=150 and cy+dy+H<=h and cx+dx+H<=w),
             key=lambda t:np.abs(im[cy+t[1]-H:cy+t[1]+H,cx+t[0]-H:cx+t[0]+H][ring]-d[ring]).mean())
    q=im[cy+best[1]-H:cy+best[1]+H,cx+best[0]-H:cx+best[0]+H].copy(); q+=d[ring].mean(0)-q[ring].mean(0)
    al=np.clip((76-rr)/16,0,1)[...,None]; im[cy-H:cy+H,cx-H:cx+H]=d*(1-al)+q*al; im=np.clip(im,0,255).astype(np.uint8)
    if k=="c":
        f=im.astype(np.float32); B,G,Rr=f[...,0],f[...,1],f[...,2]
        s=((Rr>190)&(Rr-B>70)).astype(np.uint8); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((25,25))); s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((41,41)))
        n,l,st,_=cv2.connectedComponentsWithStats(s); i=1+st[1:,4].argmax()
        s=cv2.GaussianBlur((l==i).astype(np.float32),(0,0),5)[...,None]
        yy,xx=np.mgrid[:h,:w]; g=np.exp(-(((xx-790)/300)**2+((yy-1766)/260)**2))[...,None]
        f=f*(1-s*g*.9)+np.array([215,240,255],np.float32)*s*g*.9
        L=cv2.imread(f"{D}/logo-suntv.png",-1).astype(np.float32); L=cv2.resize(L,(400,400),interpolation=cv2.INTER_AREA)
        q=np.float32([[590,1572],[985,1569],[985,1954],[592,1966]])
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[400,0],[400,400],[0,400]]),q)
        al=cv2.warpPerspective(L[...,3]/255,M,(w,h))[...,None]*s; co=cv2.warpPerspective(L[...,:3]*(L[...,3:]/255),M,(w,h))
        f=f*(1-al*.96)+co*s*.96; im=np.clip(f,0,255).astype(np.uint8)
    cv2.imwrite(f"{D}/r1/{k}/bg.png",im)
    open(f"{D}/r1/{k}/cover.html","w").write(f'''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806}}
.bg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.8) 0%,rgba(6,5,4,.55) 34%,rgba(6,5,4,0) 47%)}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:262px;height:190px;filter:drop-shadow(0 6px 24px rgba(0,0,0,.7))}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:465px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{465+int(s1*1.17)}px;font-size:{s2}px;color:#F2BE4A;text-shadow:0 0 50px rgba(242,190,74,.45),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="bg.png"><div class="shade"></div><img class="logo" src="../../logo-srh.png">
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div><div data-role="subject" style="position:absolute;left:190px;top:960px;width:700px;height:620px"></div></body></html>''')
