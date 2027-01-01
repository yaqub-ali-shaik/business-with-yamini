"""Plain tops for the two women in reel 22: prints removed, new colours."""
import os, numpy as np
from PIL import Image
H0=os.path.dirname(os.path.abspath(__file__)); src=__import__("bwy_paths").mpfb("clothes/female_casualsuit01/female_casualsuit01_diffuse.png")
k=2048/600
for n,c,t in (("1",(150,28,52),(214,164,74)),("2",(20,120,104),(236,226,200))):
    im=Image.open(src).convert("RGB"); b=[int(v*k) for v in (426,92,524,186)]; dx=int(300*k)
    im.paste(im.crop((b[0]-dx,b[1],b[2]-dx,b[3])),(b[0],b[1])); a=np.asarray(im).astype(float); yy,xx=np.mgrid[0:2048,0:2048]/k
    area=((yy<256))|((xx>436)&(yy>340)&(yy<516)); r,g,bl=a[...,0],a[...,1],a[...,2]
    blue=area&(bl>r+30); org=area&(r>bl+50); L=a.mean(2)/90
    for m,col,s in ((blue,c,1),(org,t,.65)): a[m]=(np.array(col)*(L[m]*s).clip(.4,1.35)[:,None]).clip(0,255)
    Image.fromarray(a.astype("uint8")).save(os.path.join(H0,"..","assets","ui",f"r22_fem{n}.png"))
