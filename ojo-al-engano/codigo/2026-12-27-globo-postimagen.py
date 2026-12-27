# «La foto que se colorea sola»: postimagen negativa. Miras un globo con los colores contrarios y luego una foto GRIS.
# Los colores «vistos» no se eligen a mano: salen de un modelo de cansancio de los conos (von Kries).
# Uso: python3 2026-12-27-globo-postimagen.py salida.mp4 | --foto t salida.png | --modelo
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F,D=1080,1920,30,34.0; X0=487; Y0,Y1=372,H+20
N16=8/3; T1,T2,T3,T4=2.0,2+6*N16,2+8*N16,2+10*N16       # cuenta, gris, prueba, porqué
NAR=(.95,.27,.13); TIN=(.09,.09,.09); PARED=(.865,)*3; PX,PY=X0,888
def lin(v): return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def gam(v): v=np.clip(v,0,1); return np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055)
LUM=np.array([.2126,.7152,.0722])
LMS=np.array([[.4002,.7076,-.0808],[-.2263,1.1653,.0457],[0,0,.9182]])@np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])
# color contrario que se mira en cada zona (todo lo demás es neutro)
MIRA=dict(globo=(20,112,250),globo2=(10,84,205),cielo=(255,150,62),campo1=(236,92,205),campo2=(214,62,178),campo3=(186,40,150),
          tejado=(0,168,176),copa=(200,50,170),sol=(110,120,255))
MIRA={k:np.array(v)/255 for k,v in MIRA.items()}
def gris(k): return np.repeat(round((1-.68*(1-float(gam(LUM@lin(MIRA[k])))))*255)/255,3)   # su luminancia, algo aclarada, y cero color
def visto(k,f=.38):                                    # conos cansados mirando el gris
    g=LMS@lin(gris(k)); i=LMS@lin(MIRA[k]); return gam(np.linalg.solve(LMS,g*(g/np.maximum(i,.02))**f))
PAL={"mira":MIRA,"gris":{k:gris(k) for k in MIRA},"visto":{k:visto(k) for k in MIRA}}
if sys.argv[1]=="--modelo":
    for k in MIRA: print(k,*[(PAL[p][k]*255).round().astype(int).tolist() for p in PAL])
    sys.exit()
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.4): return ez((t-a)/d)
def foto(p):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); q=PAL[p]
    def rel(col): c.set_source_rgb(*col); c.fill()
    c.set_source_rgb(*PARED); c.paint()
    c.rectangle(0,Y0-16,W,Y1-Y0+32); rel((.97,)*3); c.rectangle(0,Y0,W,Y1-Y0); c.clip()
    c.rectangle(0,Y0,W,H); rel(q["cielo"])
    c.arc(905,520,74,0,7); rel(q["sol"])
    for x,y,e in ((118,560,1),(935,800,1.05),(60,900,.7)):          # nubes neutras
        for dx,dy,rr in ((-62,6,36),(-15,-16,52),(45,2,42)): c.new_path(); c.arc(x+dx*e,y+dy*e,rr*e,0,7); rel((.9,)*3)
        c.rectangle(x-64*e,y+4*e,112*e,38*e); rel((.9,)*3)
    def loma(k,y,a,f,l):
        c.move_to(0,H)
        for x in range(0,W+9,8): c.line_to(x,y+a*math.sin(x/l+f))
        c.line_to(W,H); rel(q[k])
    loma("campo1",1128,30,.6,190)
    # casa y árboles
    c.rectangle(130,1090,150,92); rel((.93,)*3); c.move_to(108,1096); c.line_to(205,1010); c.line_to(302,1096); rel(q["tejado"])
    c.rectangle(186,1126,38,56); rel((.3,)*3)
    loma("campo2",1205,26,2.4,150)
    for x,y,e in ((800,1190,1),(905,1215,1.25),(1010,1200,.95)):
        c.rectangle(x-9*e,y-40*e,18*e,60*e); rel((.28,)*3); c.save(); c.translate(x,y-92*e); c.scale(48*e,74*e); c.arc(0,0,1,0,7); c.restore(); rel(q["copa"])
    loma("campo3",1310,20,4.2,210); loma("campo2",1535,24,1.1,170); loma("campo3",1690,22,3.3,200)
    # globo: gajos del mismo color, sobre una sola silueta
    R=262; cy=Y0+48+R
    def silueta(k):                                    # k: escala horizontal de cada gajo
        c.move_to(X0,cy-R)
        c.curve_to(X0+k*R*.74,cy-R,X0+k*R*1.02,cy-R*.52,X0+k*R*1.02,cy)
        c.curve_to(X0+k*R*1.02,cy+R*.55,X0+k*62,cy+R*.98,X0+k*46,cy+R*1.24); c.line_to(X0-k*46,cy+R*1.24)
        c.curve_to(X0-k*62,cy+R*.98,X0-k*R*1.02,cy+R*.55,X0-k*R*1.02,cy)
        c.curve_to(X0-k*R*1.02,cy-R*.52,X0-k*R*.74,cy-R,X0,cy-R); c.close_path()
    for k,n in ((1,"globo2"),(.8,"globo"),(.42,"globo2"),(.2,"globo")): silueta(k); rel(q[n])
    c.set_source_rgb(.2,.2,.2); c.set_line_width(5)
    for x in(-44,44): c.move_to(X0+x,cy+R*1.24); c.line_to(X0+x*2.6,1040); c.stroke()
    return s
ESC={p:foto(p) for p in PAL}
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def caja(x,y,w,h,q): c.new_sub_path(); c.arc(x+w-q,y+q,q,-1.5708,0); c.arc(x+w-q,y+h-q,q,0,1.5708); c.arc(x+q,y+h-q,q,1.5708,3.1416); c.arc(x+q,y+q,q,3.1416,4.7124); c.close_path()
def tx(s,y,z,f,col,a=1,b=0,x=X0,mx=815):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=1; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s)
def cartel(s,col=TIN):                                 # la cesta lleva el cartel, neutro siempre
    caja(X0-170,1030,340,92,14); c.set_source_rgb(.96,.96,.96); c.fill_preserve(); c.set_source_rgb(.2,.2,.2); c.set_line_width(5); c.stroke(); tx(s,1092,50,"DM Sans",col,1,1,mx=310)
def punto(q=None):
    c.new_path(); c.arc(PX,PY,24,0,7); c.set_source_rgb(1,1,1); c.fill(); c.arc(PX,PY,11,0,7); c.set_source_rgb(0,0,0); c.fill()
    if q is not None:
        c.set_line_width(8); c.arc(PX,PY,37,0,7); c.set_source_rgba(0,0,0,.35); c.stroke()
        if q>0: c.arc(PX,PY,37,-math.pi/2,-math.pi/2+2*math.pi*q); c.set_source_rgb(1,1,1); c.stroke()
def pie(s,s2=None):                                    # placa neutra, igual en las dos fotos
    caja(X0-415,1386,830,112,16); c.set_source_rgb(.96,.96,.96); c.fill()
    if s2: tx(s,1434,40,"DM Sans",TIN,1,1,mx=780); tx(s2,1480,40,"DM Sans",TIN,1,1,mx=780)
    else: tx(s,1458,47,"DM Sans",TIN,1,1,mx=770)
FR=[(0,"¿LISTO?"),(T1,"no te muevas"),(5,"vas muy bien"),(8,"sin trampas"),(11,"aguanta…"),(13,"ya casi"),(T2-3,"3"),(T2-2,"2"),(T2-1,"1")]
LUP=[("globo",X0-150,620),("cielo",880,690),("campo2",640,1262)]
def cuadro(t):
    if t<T2 or t>=33.2:                                # 1) mirar los colores contrarios (y enlace con el inicio)
        c.set_source_surface(ESC["mira"]); c.paint()
        tx("VAS A VER COLORES",186,104,"Anton",TIN); tx("QUE NO ESTÁN",332,104,"Anton",NAR)
        pie("Mira el punto. No muevas los ojos")
        cartel([s for a,s in FR if t>=a][-1] if t<T2 else "¿LISTO?"); punto(1-max(0,t-T1)/(T2-T1) if t<T2 else 1); return
    if t<T4:
        c.set_source_surface(ESC["gris"]); c.paint()
        if t<T3:                                       # 2) la foto gris: pregunta
            tx("¿DE QUÉ COLOR",186,104,"Anton",TIN); tx("VES EL GLOBO?",332,104,"Anton",TIN)
            pie("Sigue en el punto… ¡y comenta!"); cartel("PARPADEA"); punto(); return
        tx("LA FOTO ES GRIS",186,104,"Anton",TIN); tx("0 PÍXELES DE COLOR",332,104,"Anton",TIN)   # 3) prueba
        pie("Rojo, verde y azul, siempre iguales"); cartel("¿lo ves?")
        u=(t-T3)/(N16*2/3); i=min(2,int(u)); q=ez((u-i)/.3) if i else 1
        k,x,y=LUP[i]; ax,ay=LUP[max(0,i-1)][1:]; x,y=ax+(x-ax)*q,ay+(y-ay)*q
        g=PAL["gris"][k]; v=round(g[0]*255); a=r(t,T3,.3)
        c.new_path(); c.arc(x,y,30,0,7); c.set_source_rgba(1,1,1,a); c.set_line_width(8); c.stroke()
        bx=min(max(x,265),730); by=y-150 if y>900 else y+60
        caja(bx-190,by,380,88,18); c.set_source_rgba(.08,.08,.08,a); c.fill()
        if q>=1: tx(f"{v} · {v} · {v}",by+61,48,"DM Sans",(1,1,1),a,1,bx,350)
        return
    x=W*(1-ez((t-T4-.5)/2.2))                          # 4) cortina: lo que mirabas | lo que ves
    c.set_source_surface(ESC["mira"]); c.paint()
    c.save(); c.rectangle(x,0,W,H); c.clip(); c.set_source_surface(ESC["visto"]); c.paint(); c.restore()
    if 1<x<W-1: c.rectangle(x-5,Y0,10,Y1-Y0); c.set_source_rgb(1,1,1); c.fill()
    tx("MIRABAS AZUL,",186,104,"Anton",TIN); tx("VES NARANJA",332,104,"Anton",NAR,r(t,T4+1.1))
    pie("Los conos del ojo se cansan de un color","y el gris se tiñe del contrario")
    cartel("mirabas esto" if x>X0 else "ves algo así")
if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
# ---- audio: piano eléctrico y pulso de cuarto oscuro que crece; al cambiar la foto, clic de cámara y todo se abre (90 ppm)
SR=44100; n=int(D*SR); L=np.zeros(n); RR=np.zeros(n); rg=np.random.default_rng(27); B=2/3
def suma(x,t,p=0):
    a=int(t*SR); k=min(n-a,len(x))
    if k>0 and a>=0: L[a:a+k]+=x[:k]*(1-p)/2; RR[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12)
def rhodes(m,d,v):
    x=np.arange(int(d*SR))/SR; f=hz(m); return v*np.minimum(1,x/.006)*np.minimum(1,(d-x)/.12)*np.exp(-1.3*x)*np.sin(2*np.pi*f*x+1.1*np.exp(-4*x)*np.sin(2*np.pi*f*x)+.25*np.exp(-14*x)*np.sin(2*np.pi*14*f*x))*(1+.12*np.sin(2*np.pi*5*x))
def bajo(m,d,v): x=np.arange(int(d*SR))/SR; return v*np.minimum(1,x/.01)*np.minimum(1,(d-x)/.06)*np.tanh(1.6*np.sin(2*np.pi*hz(m)*x))*np.exp(-1.2*x)
def bombo(v): x=np.arange(int(.32*SR))/SR; return v*np.exp(-11*x)*np.sin(2*np.pi*(46*x+3.2*(1-np.exp(-32*x))))
def ruido(d,k,v): x=np.arange(int(d*SR))/SR; z=rg.standard_normal(len(x)); return v*np.diff(z,prepend=0)*np.exp(-k*x)
def pad(ac,d,v): x=np.arange(int(d*SR))/SR; e=np.minimum(1,x/.5)*np.minimum(1,(d-x)/.7); return v*e*sum(np.sin(2*np.pi*hz(m)*w*x) for m in ac for w in(.997,1.003))
MIN=[(45,(57,60,64,67)),(41,(57,60,65,69)),(38,(57,62,65,72)),(40,(56,62,64,71))]
MAY=[(41,(57,60,64,69)),(43,(59,62,65,71)),(36,(55,59,64,67)),(45,(55,60,64,69)),(41,(57,60,64,72)),(43,(59,62,67,74))]
for m in MIN[0][1]: suma(rhodes(m,2.2,.16),0,.2)
for b in range(6):                                     # tensión: el arpegio se llena compás a compás
    t0=T1+b*N16; ra,ac=MIN[b%4]
    suma(bajo(ra,B*1.8,.26),t0); suma(bajo(ra,B*.9,.2),t0+2.5*B)
    for m in ac: suma(rhodes(m,2.4,.085),t0,-.25)
    paso=[2,1,1,.5,.5,.5][b]; k=0
    while k*paso<4:
        suma(rhodes(ac[(k*(1 if b%2 else 3))%4]+12,.8,.07+.012*b),t0+k*paso*B,.6*(-1)**k); k+=1
    for k in range(4): suma(ruido(.035,130,.05+.012*b),t0+k*B,.3)        # tictac
    if b>1:
        for k in(0,2): suma(bombo(.3+.05*b),t0+k*B)
suma(ruido(.05,90,.5),T2-.02); suma(ruido(.09,60,.4),T2+.07)              # clic de cámara
for b in range(6):                                     # se abre en mayor, con ritmo
    t0=T2+b*N16; ra,ac=MAY[b]; suma(pad(ac,N16+.5,.022),t0,0)
    if t0>=D: break
    for k,(o,d) in enumerate(((0,1.3),(1.5,.45),(2.5,1.3))):
        suma(bajo(ra,B*d,.27),t0+o*B)
        for m in ac: suma(rhodes(m,1.3,.08),t0+o*B,.25*(-1)**k)
    if b!=0:
        for k in range(4): suma(bombo(.5) if k%2==0 else ruido(.13,32,.17),t0+k*B)
        for k in range(8): suma(ruido(.03,120,.07),t0+(k*.5+(.07 if k%2 else 0))*B,.4)
    for k,o in enumerate((0,.75,1.5,2,3,3.5)): suma(rhodes(ac[(k*2+b)%4]+12+(12 if k==3 else 0),.9,.10),t0+o*B,-.4)
m=np.stack([L,RR],1); m*=np.minimum(1,(D-np.arange(n)/SR)/.6)[:,None]; m=np.tanh(1.3*m/abs(m).max()); m*=.85/abs(m).max()
wav=os.path.join(tempfile.mkdtemp(),"a.wav"); w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",wav,"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","medium","-crf","16","-force_key_frames",",".join(f"{x:.4f}" for x in(T2,T3,T4)),"-c:a","aac","-b:a","192k","-t",str(D),"-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
for i in range(int(D*F)): cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
ff.stdin.close(); sys.exit(ff.wait())
