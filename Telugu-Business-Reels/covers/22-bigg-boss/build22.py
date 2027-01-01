"""Reel 22 (Bigg Boss money) covers, round 1. A = Nagarjuna's real photo (only cropped, faded into the dark). B = weighing scale."""
import os
from PIL import Image, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); P=D+"/../../blender/assets/photos/bigg22/Nagarjuna_Akkineni_at_ANR_Awards.jpg"
im=Image.open(P).convert("RGB"); w=1090; h=round(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))
x=5; bg=Image.new("RGB",(1080,1920),(10,8,6)); ph=im.crop((x,0,x+1080,h)); m=Image.new("L",(1080,h),255); q=m.load()
for y in range(150):
    v=round(255*(y/150)**1.5)
    for i in range(1080): q[i,y]=v
bg.paste(ph,(0,712),m); bg.save(D+"/r1/a/bg.png")
for k,(a,b,s1,s2,top,box) in {"a":("NAGARJUNA","₹40 CRORES?",166,166,440,(250,830,600,760)),"b":("WINNER కంటే","HOST కే ఎక్కువ?",140,120,436,(60,980,960,700))}.items():
    open(f"{D}/r1/{k}/cover.html","w").write(f'''<!doctype html><html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini"><style>
body{{background:#0A0806}}
.bg{{position:absolute;left:0;top:{12 if k=='b' else 0}px;width:1080px;height:1920px;object-fit:cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.8) 0%,rgba(6,5,4,.6) 32%,rgba(6,5,4,0) 45%)}}
.logo{{position:absolute;left:50%;transform:translateX(-50%);top:262px;height:165px;filter:drop-shadow(0 6px 24px rgba(0,0,0,.7))}}
.t{{position:absolute;left:40px;right:40px;text-align:center;white-space:nowrap;font-family:Anton,'Noto Sans Telugu','Helvetica Neue';font-weight:900;line-height:1.15}}
.l1{{top:{top}px;font-size:{s1}px;color:#F4EFE6;text-shadow:0 6px 30px rgba(0,0,0,.7)}}
.l2{{top:{top+int(s1*1.17)+(14 if k=="b" else -6)}px;font-size:{s2}px;color:#F2BE4A;text-shadow:0 0 50px rgba(242,190,74,.45),0 6px 24px rgba(0,0,0,.8)}}
</style></head><body><img class="bg" src="bg.png"><div class="shade"></div><img class="logo" src="../../logo-bb-clear.png">
<div class="t l1" data-role="title">{a}</div><div class="t l2" data-role="title">{b}</div><div data-role="subject" style="position:absolute;left:{box[0]}px;top:{box[1]}px;width:{box[2]}px;height:{box[3]}px"></div></body></html>''')
