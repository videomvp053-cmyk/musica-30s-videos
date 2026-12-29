# «¿La pelota crece o no cambia?»: Ebbinghaus dinámico (Mruczek, Blair y Caplovitz) como baile de paraguas visto desde arriba.
# La pelota tiene UN radio constante (RP); solo se abren y se cierran los paraguas. En el reto final, la n.º 2 sí cambia de verdad.
# Uso: python3 2026-12-29-paraguas-pelota.py salida.mp4 | --foto t salida.png | --prueba
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; T=1.6; D=18*T; CX,CY=490,905          # un ciclo de baile = un compás de 1,6 s
RP=66; E0,E1=106,252; Q0,Q1=24,116                        # pelota; distancia y radio de los paraguas (cerrados / abiertos)
NAR=(.95,.27,.13); CRE=(1,.965,.87); ROS=(.98,.60,.69); VER=(.055,.265,.195); SOL=(1,.80,.22); TIN=(.04,.13,.10)
MARG=(490,1290); PH=.30                                  # PH: en qué punto del baile empieza
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(b,a,d=.4): return ez((b-a)/d)
def abre(b): return .5-.5*math.cos(2*math.pi*(b+PH))     # 0 cerrado, 1 abierto
def ruta(b,ax=150,ay=95): return ax*math.sin(math.pi*(b+PH)-.5), ay*math.cos(2*math.pi*(b+PH))
rg=np.random.default_rng(12)
MATAS=[(rg.uniform(0,W),rg.uniform(0,H),rg.uniform(9,20),rg.uniform(-.5,.5),rg.uniform(.02,.055)) for _ in range(900)]
TREB=[(rg.uniform(0,W),rg.uniform(0,H),rg.uniform(4,7)) for _ in range(46)]
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rel(col,a=1): c.set_source_rgba(*col,a); c.fill()
def tx(s,y,z,f,col,a=1,b=0,x=CX,mx=810):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=1; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s); c.new_path()
def cesped():
    for k in range(9): c.rectangle(0,k*216,W,216); rel(VER if k%2 else tuple(v*1.10 for v in VER))
    c.set_line_width(3); c.set_line_cap(1)
    for x,y,h,i,l in MATAS:
        c.set_source_rgb(*(v+l for v in VER)); c.move_to(x,y); c.line_to(x+i*h,y-h); c.stroke()
    for x,y,q in TREB:
        for k in range(3): a=k*2.094+x; c.arc(x+q*math.cos(a),y+q*math.sin(a),q*.85,0,7); rel((.12,.38,.25))
def parque():                                             # camino de arena, manta de pícnic y copas de árbol, lejos de la pelota
    c.move_to(-20,1640); c.curve_to(300,1540,640,1760,1100,1600); c.line_to(1100,1735); c.curve_to(640,1895,300,1675,-20,1775); c.close_path(); rel((.86,.74,.53))
    c.save(); c.translate(560,1850); c.rotate(-.16); c.rectangle(-150,-62,300,200); rel(CRE)
    for k in range(5): c.rectangle(-150+k*64,-62,30,200); rel(ROS,.6)
    c.restore()
    for x,y,q in((70,1835,150),(985,1850,170),(1062,1500,96),(1050,60,120),(28,40,105)):
        for dx,dy,k,col in((14,20,1,(.03,.17,.12)),(0,0,1,(.13,.45,.28)),(-q*.16,-q*.18,.62,(.20,.56,.34)),(-q*.26,-q*.3,.28,(.30,.66,.40))):
            c.new_path()
            for j in range(9): a=j*2*math.pi/9+x; c.new_sub_path(); c.arc(x+dx+q*k*.68*math.cos(a),y+dy+q*k*.68*math.sin(a),q*k*.36,0,7); rel(col)
            c.arc(x+dx,y+dy,q*k*.75,0,7); rel(col)
FONDO=C.ImageSurface(C.FORMAT_RGB24,W,H); _c=c; c=C.Context(FONDO); cesped(); parque(); c=_c
def paraguas(x,y,q,a):                                    # ocho gajos con borde entrante, varillas y punta
    def borde(q):
        c.move_to(q*math.cos(0),q*math.sin(0))
        for k in range(8):
            m=(k+.5)*math.pi/4; n=(k+1)*math.pi/4; s=q*.88
            c.curve_to(s*math.cos(m-.12),s*math.sin(m-.12),s*math.cos(m+.12),s*math.sin(m+.12),q*math.cos(n),q*math.sin(n))
        c.close_path()
    c.save(); c.translate(x+q*.10,y+q*.14); c.rotate(a); borde(q); rel((0,0,0),.24); c.restore()
    c.save(); c.translate(x,y); c.rotate(a); borde(q); rel(CRE)
    borde(q); c.clip()
    for k in range(0,8,2): c.move_to(0,0); c.arc(0,0,q*1.05,k*math.pi/4,(k+1)*math.pi/4); c.close_path(); rel(ROS)
    c.set_source_rgba(.45,.16,.27,.28); c.set_line_width(max(1.2,q*.022))
    for k in range(8): c.move_to(0,0); c.line_to(q*math.cos(k*math.pi/4),q*math.sin(k*math.pi/4)); c.stroke()
    c.reset_clip(); c.arc(0,0,max(3,q*.07),0,7); rel((.45,.16,.27)); c.restore()
def grupo(x,y,g,giro,k=1,lejos=0,n=6):                    # g: apertura; k: escala; lejos: salen de escena
    e=(E0+(E1-E0)*g)*k+lejos; q=(Q0+(Q1-Q0)*g)*k
    for i in range(n):
        a=math.pi/6+i*2*math.pi/n; paraguas(x+e*math.cos(a),y+e*math.sin(a),q,giro+i)
def pelota(x,y,q=RP):
    c.arc(x,y,q,0,7); rel(NAR); c.set_source_rgb(.86,.21,.08); c.set_line_width(q*.055)
    for s in(-1,1): c.arc(x+s*q*1.12,y,q*.78,0,7); c.save(); p=c.copy_path(); c.new_path(); c.arc(x,y,q*.95,0,7); c.clip(); c.append_path(p); c.stroke(); c.restore()
def aro(x,y,q,a=1):
    c.arc(x,y,q+9,0,7); c.set_source_rgba(1,1,1,a); c.set_line_width(9); c.stroke()
def margarita(a):
    if a<=0: return
    x,y=MARG
    for k in range(9): t=k*2*math.pi/9; c.save(); c.translate(x,y); c.rotate(t); c.scale(1,.5); c.arc(23,0,17*a,0,7); c.restore(); rel((1,1,1),a)
    c.arc(x,y,12*a,0,7); rel(SOL,a)
def disco(x,y,s,a=1): c.arc(x,y,36,0,7); rel(CRE,a); tx(s,y+19,52,"Anton",TIN,a,x=x)
TXT=[(0,"¿LA PELOTA CRECE","O NO CAMBIA?","Mira la margarita, no la pelota"),(2.5,"¡DILO YA!","¿CRECE O NO?","Sin apartar la vista de la margarita"),
     (4,"LE PONGO UN ARO","QUE NO SE ESTIRA","Si la pelota crece, no cabrá…"),(5.3,"¡NO CAMBIA!","ENCAJA SIEMPRE","Solo crecen y encogen los paraguas"),
     (7,"¿Y SIN PARAGUAS?","SE ACABÓ EL TRUCO","Es la misma pelota de antes"),
     (8.7,"TU CEREBRO","COMPARA","Las dos pelotas miden lo mismo"),(10.6,"Y SI SE MUEVE…","ENGAÑA MÁS","Se cree que así cuesta más medirla"),
     (12.1,"AHORA, UNA CAMBIA","¿LA 1, LA 2 O LA 3?","Una pelota sí crece de verdad"),(15.5,"¡A POR LOS AROS!","¿CUÁL FALLA?","La que se despegue del aro"),(16.4,"¡ERA LA 2!","¿LA PILLASTE?","Crece y encoge a la vez que sus paraguas")]
def texto(b):
    i=[k for k,x in enumerate(TXT) if b>=x[0]][-1]; b0,l1,l2,s=TXT[i]; u=1 if i==0 else ez((b-b0)/.16)
    c.save(); c.translate(0,(1-u)*34); tx(l1,290,112,"Anton",CRE,u); tx(l2,418,112,"Anton",SOL,u); c.restore()
    c.select_font_face("DM Sans",0,1); c.set_font_size(43); w=min(c.text_extents(s)[4],770)+70
    c.new_sub_path(); x,y,h=CX-w/2,1380,88; c.arc(x+w-44,y+44,44,-1.5708,1.5708); c.arc(x+44,y+44,44,1.5708,4.7124); c.close_path(); rel(CRE)
    tx(s,1439,43,"DM Sans",TIN,u,1,mx=770)
RETO=[(262,665),(690,835),(262,1125)]; KR=.60; RR3=RP*KR
def radio2(b): return RR3*(.80+.26*abre(b))               # la única que cambia de verdad
def escena(b):                                            # pelotas que hay en pantalla: (x, y, radio)
    if b<8.45: dx,dy=ruta(b); return [(CX+dx,CY+dy,RP)]
    if b<12: return []
    dx,dy=ruta(b,48,38); return [(x+dx,y+dy,radio2(b) if i==1 else RR3) for i,(x,y) in enumerate(RETO)]
def cuadro(t):
    b=t/T; c.set_source_surface(FONDO); c.paint(); g=abre(b)
    if b<8.5:
        x,y,q=escena(min(b,8.44))[0]; l=1100*r(b,6.85,.7)
        margarita(1-r(b,4,.3))
        if l<1090: grupo(x,y,g,b*.5,1,l)
        s=r(b,8.1,.4); x=x+(195-x)*s; y=y+(920-y)*s        # se va a su sitio en la comparación
        pelota(x,y,q)
        if 4.1<b<7.2:                                     # el aro cae desde arriba y viaja con la pelota
            u=min(1,(b-4.1)/.75); k=1+2.6*(1-ez(u)); aro(x,y-(1-ez(u))*620,q*k if u<1 else q,min(1,u*4)*(1-r(b,6.9,.25)))
    elif b<12:
        v=r(b,11.7,.3); y=920; yy=y+1500*v; X=(195,610); p=r(b,8.5,.5); mv=r(b,10.6,.3)*(1-r(b,11.7,.2))
        # en la segunda mitad las dos vuelven a bailar juntas, con el mismo recorrido
        ph=2*math.pi*(b-10.6); dy=45*math.sin(ph)*mv; dx=38*math.sin(ph/2)*mv
        grupo(X[0]+dx,yy+dy,0,b*.4,1,900*(1-p)); grupo(X[1]+dx,yy+dy,.80,b*.4,1,900*(1-p))
        xb=X[1]+900*(1-p)
        pelota(X[0]+dx,yy+dy); pelota(xb+dx,yy+dy)
        a=r(b,9.2,.4)*(b<11.68)
        if a>0:
            c.set_source_rgb(1,1,1); c.set_line_width(6); c.set_dash([18,13])
            for s in(-1,1): c.move_to(X[0]-RP-20+dx,y+dy+s*(RP+4)); c.line_to(X[0]-RP-20+dx+(X[1]-X[0]+2*RP+40)*a,y+dy+s*(RP+4)); c.stroke()
            c.set_dash([])
    if b>=11.75:
        p=r(b,11.75,.45); dx,dy=ruta(b,48,38)
        for i,(x,y) in enumerate(RETO):
            q=radio2(b) if i==1 else RR3; xx=x+dx+(-1 if i!=1 else 1)*900*(1-p)
            grupo(xx,y+dy,g,b*.5+i,KR); pelota(xx,y+dy,q)
            u=min(1,max(0,(b-15.5)/.7))
            if u>0: k=1+2.2*(1-ez(u)); aro(xx,y+dy-(1-ez(u))*500,(RR3*1.06 if i==1 else RR3)*k,min(1,u*4))
        for i,(x,y) in enumerate(((75+40,480),(860,585),(115,1335-30))): disco(x,y,str(i+1),p)
        if b>16.4: x,y=860,585; c.arc(x,y,48,0,7); c.set_source_rgba(*NAR,r(b,16.4,.2)); c.set_line_width(10); c.stroke()
    texto(b)
if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
if sys.argv[1]=="--prueba":                               # mide el ancho de las pelotas en los píxeles
    for a0,a1 in((0,8),(9.1,11.6),(12.3,17.95)):
        m={}
        for i in range(int(a0*T*F)+1,int(a1*T*F),2):
            b=i/F/T; cuadro(i/F); sf.flush(); a=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(H,W,4)[500:1370,:,:3][:,:,::-1].astype(int)
            z=(a[:,:,0]>205)&(a[:,:,1]<85)&(a[:,:,2]<50)
            ps=escena(b) or [(195,0,RP),(610,0,RP)]
            for k,(x,y,q) in enumerate(ps):
                zz=np.zeros_like(z); x0,x1=int(x-110),int(x+110)
                y0,y1=(max(0,int(y-500-85)),int(y-500+85)) if y else (300,540)
                x0=max(0,x0); zz[y0:y1,x0:x1]=z[y0:y1,x0:x1]; f=np.flatnonzero(zz.any(0)); h=np.flatnonzero(zz.any(1)); m.setdefault(k,[]).append((f[-1]-f[0]+1,h[-1]-h[0]+1))
        for k,v in m.items(): v=np.array(v); print(f"compases {a0}-{a1} pelota {k+1}: ancho {v[:,0].min()}-{v[:,0].max()} px, alto {v[:,1].min()}-{v[:,1].max()} px ({len(v)} fotogramas)")
    sys.exit()
# ---- audio: ukelele, melódica y contrabajo a 150; un silbato de émbolo sube al abrirse los paraguas y baja al cerrarse
SR=44100; n=int(D*SR); L=np.zeros(n+SR*3); R=np.zeros(n+SR*3); B=T/4
def suma(x,t,p=0):
    a=int(t*SR)
    if 0<=a<len(L): k=min(len(L)-a,len(x)); L[a:a+k]+=x[:k]*(1-p)/2; R[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12); eje=lambda d: np.arange(int(d*SR))/SR
def cuerda(m,d,v,bri=.6,dec=.992):
    N=int(SR/hz(m)); z=rg.uniform(-1,1,N); s=np.convolve(z,np.ones(7)/7,"same"); z=s+(z-s)*bri; o=np.empty(int(d*SR)); k=0
    while k<len(o): q=min(N,len(o)-k); o[k:k+q]=z[:q]; z=dec*(.5*z+.5*np.roll(z,1)); k+=N
    x=eje(d)[:len(o)]; return v*o*np.minimum(1,(d-x)/.03)
def rasgueo(ac,t,v,sube=False,d=.32):
    for i,m in enumerate(ac[::-1] if sube else ac): suma(cuerda(m,d,v),t+i*.011,-.35+.12*i)
def melodica(m,d,v):
    x=eje(d); f=2*np.pi*hz(m)*x+.05*np.sin(2*np.pi*5.2*x)*np.minimum(1,x/.3); e=np.minimum(1,x/.035)*np.minimum(1,(d-x)/.05)
    return v*e*sum(np.sin(k*f)/k**1.15*(1 if k%2 else .55) for k in range(1,9))
def bajo(m,d,v): x=eje(d); return v*np.minimum(1,x/.008)*np.minimum(1,(d-x)/.04)*np.exp(-2.6*x)*(np.sin(2*np.pi*hz(m)*x)+.4*np.exp(-6*x)*np.sin(4*np.pi*hz(m)*x)+.2*np.exp(-9*x)*np.sin(6*np.pi*hz(m)*x))
def huevo(v): x=eje(.06); return v*np.diff(rg.standard_normal(len(x)),prepend=0)*np.sin(np.pi*x/.06)**2
def caja(v,f=880): x=eje(.09); return v*np.exp(-50*x)*(np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*1.51*x))
def palma(v): x=eje(.14); return v*np.convolve(rg.standard_normal(len(x)),[.25,.5,.25],"same")*(np.exp(-60*x)+.5*(x>.011)*np.exp(-45*np.maximum(0,x-.011)))
def embolo(a,b_,d,v): x=eje(d); u=x/d; f=hz(a+(b_-a)*(.5-.5*np.cos(np.pi*u))); return v*np.sin(np.pi*u)**.6*(np.sin(2*np.pi*np.cumsum(f)/SR)+.12*np.sin(4*np.pi*np.cumsum(f)/SR))
def campana(m,v): x=eje(1.3); return v*sum(w*np.exp(-k*x)*np.sin(2*np.pi*hz(m)*q*x) for q,w,k in((1,1,3),(2.76,.4,6),(5.4,.2,11)))
G,Cc,Dd,Em,Am,B7=(55,59,62,67),(55,60,64,67),(54,57,62,66),(55,59,64,67),(57,60,64,69),(54,57,63,69)
PROG=[(G,43),(Cc,48),(G,43),(Dd,50),(G,43),(Cc,48),(Dd,50),(G,43),(Em,40),(Am,45),(Dd,38),(G,43),(Em,40),(Am,45),(Em,40),(B7,47),(Cc,48),(G,43)]
MEL={0:[(0,74,.9),(1,71,.4),(1.5,74,.4),(2,79,1.4)],1:[(0,76,.9),(1,72,.4),(1.5,76,.4),(2,79,.9),(3,76,.8)],2:[(0,74,.9),(1,71,.4),(1.5,74,.4),(2,78,.9),(3,79,.8)],3:[(0,81,1.4),(2,78,.6),(3,74,.7)],
     5:[(0,79,.4),(.5,79,.4),(1,76,.9),(2,79,1.6)],6:[(0,78,.4),(.5,78,.4),(1,74,.9),(2,81,1.6)],7:[(0,79,2.6)],
     10:[(2,74,.4),(2.5,76,.4),(3,78,.8)],11:[(0,79,1.4),(2,76,.4),(2.5,74,.4),(3,71,.8)],12:[(0,71,1.4),(2,76,1.6)],13:[(0,72,1.4),(2,76,1.6)],14:[(0,71,.8),(1,76,.8),(2,79,1.6)],
     16:[(1.6,79,.4),(2,84,.8),(3,81,.8)],17:[(0,83,.9),(1,79,.4),(1.5,81,.4),(2,79,1.7)]}
for k,(ac,ra) in enumerate(PROG):
    t0=k*T; u=[m+12 for m in ac]
    pleno=k not in(4,7,8,9,12,13,14,15)
    if pleno:
        for o,s in((0,0),(1,0),(1.5,1),(2.5,1),(3,0),(3.5,1)): rasgueo(u,t0+o*B,.17 if s==0 else .12,bool(s))
        for o in(0,2): suma(bajo(ra if o==0 else ra+7-(12 if ra>45 else 0),.62,.42),t0+o*B)
        for o in range(8): suma(huevo(.12 if o%2 else .07),t0+o*B/2,.5)
        for o in(1,3): suma(palma(.13),t0+o*B,-.2)
    elif k in(4,15):                                      # redoble: caen los aros
        for o in range(8): suma(caja(.05+.022*o,700+45*o),t0+o*B/2,.3*(-1)**o)
        rasgueo(u,t0,.16); suma(bajo(ra,.9,.42),t0)
    elif k in(7,8,9):                                     # sin paraguas y comparación: arpegio suelto
        for o,i in enumerate((0,2,1,3,2,1,3,2)): suma(cuerda(u[i],.9,.20,.4,.995),t0+o*B/2,.4*(-1)**o)
        suma(bajo(ra,1.3,.40),t0)
    else:                                                 # reto: pulso con reloj de madera
        for o in range(4): suma(caja(.15,1050 if o%2 else 790),t0+o*B,.35*(-1)**o); suma(cuerda(u[(0,2,1,3)[o]],.5,.17),t0+(o+.5)*B,-.2)
        for o in(0,1.5,2): suma(bajo(ra,.35,.40),t0+o*B)
    for o,m,d in MEL.get(k,[]): suma(melodica(m,d*B,.075),t0+o*B,.12)
    if k<7 or k>=12:                                      # abre entre fases 0 y ,5 del baile (desfase ,16)
        s=.6 if k>=12 else 1; suma(embolo(67,79,.5*T,.050*s),t0-PH*T if k else 0,.5); suma(embolo(79,67,.5*T,.042*s),t0+(.5-PH)*T,-.5)
for t in(4.85,16.2): 
    for m in(79,83,86): suma(campana(m,.09),t*T)
suma(campana(91,.12),16.4*T); suma(embolo(60,88,.9,.10),6.85*T); suma(embolo(84,55,.7,.07),11.6*T)
m=np.stack([L[:n],R[:n]],1); q=np.arange(n)/SR; m*=np.minimum(1,(D-q)/.06)[:,None]; m=np.tanh(1.15*m/np.percentile(abs(m),99.8)); m*=.70/abs(m).max()
wav=os.path.join(tempfile.mkdtemp(),"a.wav"); w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",wav,"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-t",f"{D:.3f}","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
for i in range(round(D*F)): cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
ff.stdin.close(); sys.exit(ff.wait())
