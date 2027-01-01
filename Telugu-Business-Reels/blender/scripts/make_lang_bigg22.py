"""Six language screens for reel 22, drawn by headless Chrome (PIL here has no Indic shaping)."""
import os,subprocess,sys
UI=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","assets","ui")); T=sys.argv[1]
L=(("తెలుగు","150,30,40"),("हिन्दी","30,60,150"),("தமிழ்","20,110,80"),("ಕನ್ನಡ","150,90,10"),("മലയാളം","90,30,130"),("বাংলা","10,100,130"))
ps=[]
for i,(t,c) in enumerate(L):
    h=os.path.join(T,f"l{i}.html"); open(h,"w").write(f'<meta charset=utf-8><body style="margin:0;width:1280px;height:720px;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle,rgb({c}),rgb({",".join(str(int(v)//6) for v in c.split(","))}) 85%);color:#fff;font:900 {210 if i==4 else 270}px system-ui;line-height:1.5">{t}')
    ps.append(subprocess.Popen([__import__("bwy_paths").chrome(),"--headless=new",f"--user-data-dir={T}/p{i}","--hide-scrollbars","--window-size=1280,720",f"--screenshot={UI}/r22_lang{i}.png","file://"+h],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
for p in ps:
    try: p.wait(40)
    except subprocess.TimeoutExpired: p.kill()
