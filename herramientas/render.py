"""Renderiza un Short vertical 1080x1920 a partir de un guion JSON.
Uso: python3 render.py guion.json salida.mp4
Guion: {"paleta": 0-3, "escenas": [{"dur": s, "titulo": ["LINEA",...], "sub": "texto", "grande": "dato", "tono_hz": 440}], "tonos": true/false}
La última línea de cada título sale en color de acento. "tono_hz" (opcional) hace sonar ese tono en la escena."""
import sys, json, math, subprocess, wave
import numpy as np, cairocffi as cairo
W, H, FPS = 1080, 1920, 30
PALETAS = [  # (fondo1, fondo2, acento, secundario)
    ((0.06,0.07,0.16),(0.13,0.08,0.26),(1.0,0.78,0.25),(0.25,0.92,0.78)),
    ((0.05,0.09,0.12),(0.04,0.20,0.22),(1.0,0.55,0.35),(0.55,0.95,0.60)),
    ((0.10,0.05,0.10),(0.25,0.06,0.18),(1.0,0.85,0.30),(0.95,0.45,0.65)),
    ((0.04,0.06,0.14),(0.06,0.14,0.30),(0.45,0.85,1.0),(1.0,0.80,0.30)),
]
WHITE=(0.97,0.96,1.0); DIM=(0.72,0.70,0.85)
g = json.load(open(sys.argv[1])); OUT = sys.argv[2]
BG1,BG2,ACC,SEC = PALETAS[g.get("paleta",0) % len(PALETAS)]
esc = g["escenas"]; t0 = 0
for e in esc: e["ini"] = t0; t0 += e["dur"]; e["fin"] = t0
DUR = t0
# ---- música original (acordes suaves + tonos opcionales)
SR=44100; n=int(SR*DUR); t=np.arange(n)/SR; out=np.zeros(n)
nota=lambda m: 440*2**((m-69)/12)
prog=[[[57,60,64],[53,57,60],[48,52,55],[55,59,62]],[[50,53,57],[46,50,53],[48,52,55],[45,48,52]],[[52,55,59],[48,52,55],[43,47,50],[50,54,57]]]
acordes=prog[g.get("paleta",0)%len(prog)]; L=4.0
for k in range(int(DUR/L)+1):
    s=int(k*L*SR); e2=min(n,int((k+1)*L*SR))
    if s>=n: break
    tt=t[s:e2]-k*L; env=np.minimum(1,tt/0.8)*np.minimum(1,np.maximum(0,(L-tt))/0.8)
    for m in acordes[k%4]:
        f=nota(m); out[s:e2]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(4*np.pi*f*tt))
    out[s:e2]+=0.06*env*np.sin(2*np.pi*nota(acordes[k%4][0]-12)*tt)
for e in esc:
    if e.get("tono_hz"):
        a,b=e["ini"]+0.6,e["fin"]-0.6; s,e2=int(a*SR),int(b*SR); tt=t[s:e2]-a
        env=np.minimum(1,tt/0.15)*np.minimum(1,(b-a-tt)/0.3); f=e["tono_hz"]
        out[s:e2]+=0.16*env*(np.sin(2*np.pi*f*tt)+0.25*np.sin(4*np.pi*f*tt))
out*=np.minimum(1,(DUR-t)/1.5); out=out/np.max(np.abs(out))*0.8
w=wave.open("/tmp/_musica.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
# ---- vídeo
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def tc(ctx,s,y,size,font,col,a=1.0,bold=False):
    ctx.select_font_face(font,0,1 if bold else 0); ctx.set_font_size(size)
    ex=ctx.text_extents(s)
    while ex[4] > W-120 and size > 20:
        size -= 4; ctx.set_font_size(size); ex=ctx.text_extents(s)
    ctx.move_to(W/2-ex[4]/2-ex[0],y); ctx.set_source_rgba(*col,a); ctx.show_text(s)
def wrap(ctx,s,size,font,maxw):
    ctx.select_font_face(font); ctx.set_font_size(size); ls,cur=[], ""
    for wd in s.split():
        tt=(cur+" "+wd).strip()
        if ctx.text_extents(tt)[4]>maxw and cur: ls.append(cur); cur=wd
        else: cur=tt
    return ls+([cur] if cur else [])
surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf)
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","/tmp/_musica.wav",
  "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)):
    tm=i/FPS
    gr=cairo.LinearGradient(0,0,0,H); gr.add_color_stop_rgb(0,*BG1); gr.add_color_stop_rgb(1,*BG2); ctx.set_source(gr); ctx.paint()
    rg=cairo.RadialGradient(W/2,1300,0,W/2,1300,700); rg.add_color_stop_rgba(0,*SEC,0.10); rg.add_color_stop_rgba(1,*SEC,0); ctx.set_source(rg); ctx.paint()
    e=next((x for x in esc if x["ini"]<=tm<x["fin"]),esc[-1]); last=e is esc[-1]
    ai=ease((tm-e["ini"])/0.5); ao=1 if last else 1-ease((tm-(e["fin"]-0.35))/0.35); a=ai*ao; y=520+(1-ai)*60
    for k,l in enumerate(e["titulo"]):
        tc(ctx,l,y,150,"Anton",ACC if k==len(e["titulo"])-1 else WHITE,a); y+=170
    if e.get("sub"):
        y+=30
        for l in wrap(ctx,e["sub"],54,"DM Sans",900): tc(ctx,l,y,54,"DM Sans",DIM,a); y+=70
    if e.get("grande"): tc(ctx,e["grande"],y+190,190,"Anton",SEC,a*ease((tm-e["ini"]-0.4)/0.6))
    f=e.get("tono_hz") or 300; amp=(70 if e.get("tono_hz") else 25)*a
    ctx.set_line_width(6); ctx.set_source_rgba(*(SEC if e.get("tono_hz") else DIM),0.85*a+0.1)
    for x in range(80,W-80,4):
        u=(x-80)/(W-160); yy=1500+amp*math.sin(math.pi*u)*math.sin(u*f/440*22*math.pi-tm*8)
        (ctx.move_to if x==80 else ctx.line_to)(x,yy)
    ctx.stroke()
    ctx.set_source_rgba(1,1,1,0.15); ctx.rectangle(80,1760,W-160,10); ctx.fill()
    ctx.set_source_rgb(*ACC); ctx.rectangle(80,1760,(W-160)*tm/DUR,10); ctx.fill()
    tc(ctx,"EN 30 SEGUNDOS",1840,36,"DM Sans",DIM,0.8,True)
    surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
