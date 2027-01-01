"""PhonePe long-video thumbnails r1: clean watermark, put real logo on disc, write HTML."""
import cv2, numpy as np
L={}
for k in "abc":
    im=cv2.imread(f"raw_{k}.png"); h,w=im.shape[:2]; s=w/1000
    cx,cy,r=958*s,520*s,24*s
    p=[(cx+(r if i%2==0 else r*.5)*np.cos(i*np.pi/4),cy+(r if i%2==0 else r*.5)*np.sin(i*np.pi/4)) for i in range(8)]
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],255)
    im=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA)
    if k=="b":
        ic=cv2.imread("lt-phonepe-icon.png",-1).astype(float)
        g=ic[...,:3].min(2)/255*(ic[...,3]/255 if ic.shape[2]==4 else 1); g=np.clip((g-.35)/.5,0,1)
        n=g.shape[0]; X,Y,rx,ry=(781*s,396*s,88*s,106*s)
        src=np.float32([[0,0],[n,0],[n,n],[0,n]]); dst=np.float32([[X-rx,Y-ry],[X+rx,Y-ry],[X+rx,Y+ry],[X-rx,Y+ry]])
        a=cv2.warpPerspective(g.astype(np.float32),cv2.getPerspectiveTransform(src,dst),(w,h))
        f=im.astype(float); gold=cv2.GaussianBlur((np.clip((f[...,2]-f[...,0]+10)/60,0,1)).astype(np.float32),(0,0),3)
        a=(a*(1-gold))[...,None]; im=(f*(1-a)+np.array([255,250,252])*a).astype(np.uint8)
    cv2.imwrite(f"bg_{k}.png",im)
css='''body{margin:0;width:1280px;height:720px;overflow:hidden;background:#000}
.bg{position:absolute;inset:0;width:1280px;height:720px;object-fit:cover;filter:brightness(1.14) contrast(1.05) saturate(1.12)}
.t{position:absolute;white-space:nowrap;margin:0;font-family:Anton,"Noto Sans Telugu";line-height:1.12;-webkit-text-stroke:8px #000;paint-order:stroke fill;text-shadow:0 8px 0 #000,0 0 40px rgba(0,0,0,.9)}
.te{font-family:"Noto Sans Telugu",Anton;font-weight:900}
.w{color:#fff}.g{color:#FFD21F}.logo{position:absolute}.s{position:absolute;background:rgba(0,0,0,.004)}'''
def page(k,body): open(f"{k}.html","w").write(f'<!doctype html><html lang="te"><head><meta charset="utf-8"><meta name="ig-cover:format" content="yt"><meta name="ig-cover:brand" content="yamini"><style>{css}</style></head><body><img class="bg" src="bg_{k}.png">{body}</body></html>')
page("a",'''<img class="logo" src="lt-phonepe.png" style="left:48px;top:44px;width:350px">
<div class="t g" data-role="title" style="left:44px;top:138px;font-size:236px">₹26</div>
<div class="t w" data-role="title" style="left:48px;top:392px;font-size:118px">CRORES</div>
<div class="t te g" data-role="title" style="left:48px;top:553px;font-size:108px">రోజుకి!</div>
<div class="s" data-role="subject" style="left:750px;top:55px;width:230px;height:310px"></div>''')
page("b",'''<div class="t te w" data-role="title" style="left:610px;top:48px;font-size:102px">నిజంగా</div>
<div class="t g" data-role="title" style="left:606px;top:158px;font-size:172px">FREE <span class="te" style="font-size:132px">నా?</span></div>
<div class="s" data-role="subject" style="left:300px;top:50px;width:230px;height:300px"></div>''')
page("c",'''<img class="logo" src="lt-phonepe.png" style="left:56px;top:56px;width:350px">
<div class="t g" data-role="title" style="left:52px;top:166px;font-size:230px">FREE</div>
<div class="t te w" data-role="title" style="left:56px;top:436px;font-size:101px">వెనక secret?</div>
<div class="s" data-role="subject" style="left:725px;top:140px;width:420px;height:430px"></div>''')
