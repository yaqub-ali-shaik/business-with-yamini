"""Reel 17 covers: clean the Gemini sparkle, write the 3 title versions. python build17.py a b c"""
import sys, os, cv2, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "r1")
T = {"a": ("LOAN లోనే", "insurance కలిపేశారా?"), "b": ("SIGN చేసే ముందు", "ఇది చూడండి"), "c": ("INSURANCE", "తీసుకోవాల్సిందేనా?")}
Z = {"a": (170, 98), "b": (122, 140), "c": (190, 102)}
for k in sys.argv[1:]:
    im = cv2.imread(f"{D}/{k}/raw.png"); h, w = im.shape[:2]
    cx, cy, r = int(w * 0.926), int(h * 0.9585), int(w * 0.042)
    m = np.zeros((h, w), np.uint8)
    pts = [(cx + (r if i % 2 == 0 else r * 0.5) * np.cos(i * np.pi / 4), cy + (r if i % 2 == 0 else r * 0.5) * np.sin(i * np.pi / 4)) for i in range(8)]
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    cv2.imwrite(f"{D}/{k}/bg.png", cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA))
    a, b = T[k]; s1, s2 = Z[k]
    open(f"{D}/{k}/cover.html", "w").write(f'''<!doctype html>
<html lang="te"><head><meta charset="utf-8">
<meta name="ig-cover:format" content="reel"><meta name="ig-cover:brand" content="yamini">
<style>
  body {{ background:#0A0806; }}
  .bg {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }}
  .shade {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(6,5,4,.88) 0%, rgba(6,5,4,.62) 30%, rgba(6,5,4,0) 46%); }}
  .t {{ position:absolute; left:50px; right:50px; text-align:center; white-space:nowrap; font-family:Anton,'Noto Sans Telugu'; font-weight:900; }}
  .l1 {{ top:290px; font-size:{s1}px; line-height:1.15; color:#F4EFE6; text-shadow:0 6px 30px rgba(0,0,0,.6); }}
  .l2 {{ top:510px; font-size:{s2}px; line-height:1.2; color:#F2BE4A; text-shadow:0 0 50px rgba(242,190,74,.45), 0 6px 24px rgba(0,0,0,.7); }}
  .subject {{ position:absolute; left:150px; top:800px; width:780px; height:760px; }}
</style></head><body>
  <img class="bg" src="bg.png"><div class="shade"></div>
  <div class="t l1" data-role="title">{a}</div>
  <div class="t l2" data-role="title">{b}</div>
  <div class="subject" data-role="subject"></div>
</body></html>''')
