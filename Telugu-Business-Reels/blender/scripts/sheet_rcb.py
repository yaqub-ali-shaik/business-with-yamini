import sys,glob,os
from PIL import Image,ImageDraw
d,o=sys.argv[1:3]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 8; w=int(sys.argv[4]) if len(sys.argv)>4 else 250
fs=sorted(glob.glob(d+"/f*.png")); h=w*16//9; r=-(-len(fs)//cols); s=Image.new("RGB",(cols*(w+4),r*(h+4)))
for i,f in enumerate(fs):
    a=Image.open(f).convert("RGB").resize((w,h)); ImageDraw.Draw(a).text((5,5),"%.2f"%((int(os.path.basename(f)[1:5])-1)/30),fill="yellow"); s.paste(a,((i%cols)*(w+4),(i//cols)*(h+4)))
s.save(o,quality=90)
