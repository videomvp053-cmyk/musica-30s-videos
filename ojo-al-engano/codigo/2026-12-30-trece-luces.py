# «¿Qué ves aquí? 13 luces»: movimiento biológico por puntos (Johansson, 1973), con un cuerpo propio hecho de ángulos y palancas.
# Honesto: al desordenarlas, cada luz conserva EXACTAMENTE su movimiento (solo se le suma un desplazamiento fijo); a oscuras y con luz la jugada es la misma función.
# Uso: python3 2026-12-30-trece-luces.py salida.mp4 | --foto compás_en_pulsos salida.png | --prueba
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; B=60/112; NB=52; D=NB*B; SUELO=1100
NAR=(.95,.27,.13); BOM=(1,.86,.50); NOC=(.075,.045,.115); LED=(1,.72,.18); CRE=(1,.96,.88); TRAJE=(.17,.13,.30)
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(b,a,d=1.): return ez((b-a)/d)
V=lambda *a: np.array(a,float)
MUS,ESP,TOR,BRA,ANT=.44,.43,.50,.29,.27                  # muslo, espinilla, tronco, brazo, antebrazo (metros)
# orden de las 13 luces: cabeza, hombros, codos, muñecas, caderas, rodillas, tobillos (primero el lado derecho)
def palanca(a,z,l1,l2,guia):                              # codo o rodilla entre dos extremos
    v=z-a; d=np.linalg.norm(v); m=l1+l2-.004
    if d>m: z=a+v*m/d; v=z-a; d=m
    u=v/d; k=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-k*k)); g=guia-u*np.dot(guia,u); g/=np.linalg.norm(g)
    return a+u*k+g*h,z
def tronco(px,py,incl,giro=0,cab=0):
    i=math.radians(incl); e=V(math.sin(i),math.cos(i),0); p=V(px,py,0); s=p+TOR*e; j=math.radians(incl+cab)
    return p,s+V(.19*math.sin(giro),0,.19*math.cos(giro)),s-V(.19*math.sin(giro),0,.19*math.cos(giro)),s+.25*V(math.sin(j),math.cos(j),0)
def poner(px,py,incl,wr,wl,ar,al,cab=0):                  # postura a partir de manos y pies
    p,sr,sl,c=tronco(px,py,incl,0,cab); hr,hl=p+V(0,0,.10),p-V(0,0,.10)
    er,wr=palanca(sr,V(*wr),BRA,ANT,V(-.7,-.7,.25)); el,wl=palanca(sl,V(*wl),BRA,ANT,V(-.7,-.7,-.25))
    kr,ar=palanca(hr,V(*ar),MUS,ESP,V(1,.1,.05)); kl,al=palanca(hl,V(*al),MUS,ESP,V(1,.1,-.05))
    return np.stack([c,sr,sl,er,el,wr,wl,hr,hl,kr,kl,ar,al])
def armon(tab): f=np.fft.rfft(tab)/len(tab); return lambda p: f[0].real+2*sum((f[k]*np.exp(2j*np.pi*k*p)).real for k in range(1,5))
CAD=armon([30,25,16,5,-4,-10,-6,10,24,31]); ROD=armon([5,18,17,9,5,10,38,62,50,18])   # flexión de cadera y rodilla en una zancada
def andar(b):                                             # una zancada cada 2 pulsos, sin avanzar
    P=b/2; piernas=[]
    for q in(P,P+.5): h,k=math.radians(CAD(q)),math.radians(ROD(q)); piernas.append((V(MUS*math.sin(h),-MUS*math.cos(h),0),V(ESP*math.sin(h-k),-ESP*math.cos(h-k),0)))
    ex=[-(m+e)[1] for m,e in piernas]; py=.08+math.log(sum(math.exp(40*x) for x in ex))/40
    co=math.cos(2*math.pi*P); p,sr,sl,c=tronco(0,py,4,-.16*co); out=[c,sr,sl]; br=[]
    for s,o in((-1,sr),(1,sl)):
        a=math.radians(s*24*co-3); f=a+math.radians(26+14*s*co); e=o+BRA*V(math.sin(a),-math.cos(a),0); br.append((e,e+ANT*V(math.sin(f),-math.cos(f),0)))
    hs=[p+V(.02*co,0,.10),p-V(.02*co,0,.10)]; ks=[h+q[0] for h,q in zip(hs,piernas)]; an=[k+q[1] for k,q in zip(ks,piernas)]
    return np.stack(out+[br[0][0],br[1][0],br[0][1],br[1][1]]+hs+ks+an)
PD,PI_=(-.14,.08,.13),(.16,.08,-.13)
def param(ks,b):                                          # fotogramas clave con paso suave
    if b<=ks[0][0]: return np.array(ks[0][1],float)
    for (a,x),(z,y) in zip(ks,ks[1:]):
        if b<z: u=ez((b-a)/(z-a)); return np.array(x,float)*(1-u)+np.array(y,float)*u
    return np.array(ks[-1][1],float)
#            pelvis x,y, inclinación, mano der. (x,y,z), mano izq. (x,y,z), brazos abiertos en el salto
def bota(b): c=math.cos(2*math.pi*b); return V(-.02,.80+.018*c,20, .36,.93+.115*c,.24, .30,1.02,-.24)
RECOGE,SUBE,SUELTA=(-.03,.70,16,.30,1.02,.10,.30,1.02,-.10),(0,.90,5,.20,1.70,.09,.20,1.68,-.07),(.02,.93,3,.31,1.90,.07,.24,1.80,-.12)
def tiro(g):                                              # g: pulsos desde que recoge el balón; salta de 2,0 a 2,9 y suelta en 2,45
    v=param([(0,bota(0)),(.9,RECOGE),(1.75,SUBE),(2.3,SUELTA),(2.75,SUELTA),(3.05,(.02,.78,8,.36,1.74,.08,.26,1.45,-.18)),(3.6,(.02,.91,3,.34,1.86,.08,.22,1.25,-.22)),(4.3,(.02,.91,3,.34,1.86,.08,.16,.98,-.24)),(5.3,bota(0))],g)
    s=(g-2)/.9; return v,(.28*4*s*(1-s) if 0<s<1 else 0)
def jugada(b,g0):                                         # bota hasta g0, tira y vuelve a botar
    v,j=(bota(b),0) if b<g0 or b>g0+5.3 else tiro(b-g0)
    v=v.copy(); v[1]+=j; v[4]+=j; v[7]+=j
    return poner(v[0],v[1],v[2],v[3:6],v[6:9],(PD[0],PD[1]+j,PD[2]),(PI_[0],PI_[1]+j,PI_[2]))
AGA=V(-.16,.36,58,.30,.16,.17,.36,.20,-.17); PIE=V(0,.93,3,.10,.93,.24,.10,.93,-.24)
def agachado(u): v=AGA*(1-u)+PIE*u; return poner(v[0],v[1],v[2],v[3:6],v[6:9],(-.03,.08,.11),(.06,.08,-.11),34*(1-u))
def fiesta(b): h=.10*abs(math.sin(math.pi*b)); y=.90+h; return poner(0,y,-2,(.10,1.88+h,.34),(.06,1.88+h,-.34),(-.08,.08+h,.15),(.10,.08+h,-.15))
def cuerpo(b):
    if b<6: return agachado(r(b,4,2))
    if b<7: u=r(b,6); return agachado(1)*(1-u)+andar(b)*u
    if b<28.4: return andar(b)
    if b<29.4: u=r(b,28.4); return andar(b)*(1-u)+jugada(b,34)*u
    if b<41: return jugada(b,34)
    if b<46: return jugada(b,42)
    if b<46.6: u=r(b,46,.6); return jugada(b,42)*(1-u)+fiesta(b)*u
    if b<49: return fiesta(b)
    if b<49.5: u=r(b,49,.5); return fiesta(b)*(1-u)+agachado(1)*u
    return agachado(1-r(b,49.5,1.7))
YAW=math.radians(27)
def plano(P): return np.stack([P[:,0]*math.cos(YAW)-P[:,2]*math.sin(YAW),P[:,1]],1)
MED=np.mean([plano(andar(k/24)) for k in range(48)],0)
def baraja():                                             # sitio nuevo y fijo para cada luz: repartidas, tobillos arriba, cabeza abajo
    g=np.random.default_rng(8); mejor=None
    for _ in range(40000):
        q=np.stack([g.uniform(-.62,.66,13),g.uniform(.20,1.58,13)],1)
        if q[[11,12,9],1].min()<.95 or q[0,1]>.6 or q[[1,2],1].max()>.9: continue
        d=np.linalg.norm(q[:,None]-q[None],axis=2)+9*np.eye(13); k=d.min()
        if mejor is None or k>mejor[0]: mejor=(k,q)
    return mejor[1]-MED
DES=baraja()
def camara(b): u=r(b,28.4,1.3)*(1-r(b,50,1.2)); return 460-110*u,490-215*u
def luces(b):                                             # posiciones en pantalla de las 13 luces
    P=plano(cuerpo(b))+DES*(r(b,14,1.5)*(1-r(b,20,1.5))); g=math.pi*r(b,24)*(1-r(b,27.7,.9))
    if g: q=P-V(0,.9); P=np.stack([q[:,0]*math.cos(g)-q[:,1]*math.sin(g),q[:,0]*math.sin(g)+q[:,1]*math.cos(g)+.9],1)
    s,x=camara(b); return np.stack([x+s*P[:,0],SUELO-s*P[:,1]],1)
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rel(col,a=1): c.set_source_rgba(*col,a); c.fill()
def rr(x,y,w,h,q): c.new_sub_path(); c.arc(x+w-q,y+q,q,-1.5708,0); c.arc(x+w-q,y+h-q,q,0,1.5708); c.arc(x+q,y+h-q,q,1.5708,3.1416); c.arc(x+q,y+q,q,3.1416,4.7124); c.close_path()
def poli(p): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
def tx(s,x,y,z,f,col,a=1,b=0,mx=740):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=1; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s); c.new_path()
ARO=(806,318)
def pabellon():
    g=C.LinearGradient(0,0,0,960); g.add_color_stop_rgb(0,.42,.72,.70); g.add_color_stop_rgb(1,.66,.87,.80); c.set_source(g); c.rectangle(0,0,W,960); c.fill()
    for x in range(-40,W,248):                            # ventanales con cielo de tarde
        rr(x+20,40,208,250,16); rel((.93,.98,.96)); rr(x+32,52,184,226,8); g=C.LinearGradient(0,52,0,278); g.add_color_stop_rgb(0,.98,.70,.55); g.add_color_stop_rgb(1,1,.89,.66); c.set_source(g); c.fill()
        c.rectangle(x+118,52,12,226); rel((.93,.98,.96)); c.rectangle(x+32,160,184,10); rel((.93,.98,.96))
    c.rectangle(0,560,W,22); rel(CRE); c.rectangle(0,582,W,12); rel((.55,.25,.50))
    for k in range(5): y=690+k*54; c.rectangle(0,y,W,30); rel((.55-.05*k,.25-.02*k,.50-.045*k)); c.rectangle(0,y+30,W,24); rel((.30,.14,.31))   # gradas
    for x in(150,560,970): poli([(x-26,960),(x+26,960),(x+20,690),(x-20,690)]); rel((.80,.62,.40))
    g=C.LinearGradient(0,960,0,H); g.add_color_stop_rgb(0,.90,.68,.42); g.add_color_stop_rgb(1,.72,.47,.25); c.set_source(g); c.rectangle(0,960,W,H); c.fill()
    c.set_line_width(2); c.set_source_rgba(.45,.26,.12,.35)
    for k in range(-22,23): c.move_to(490+k*52,960); c.line_to(490+k*150,H); c.stroke()
    c.set_source_rgb(*CRE); c.set_line_width(9); c.move_to(0,1010); c.line_to(W,1010); c.stroke()
    c.save(); c.translate(275,1120); c.scale(1,.16); c.arc(0,0,250,0,7); c.restore(); c.stroke()
    c.rectangle(1004,330,30,690); rel((.20,.17,.33)); poli([(1010,340),(1034,380),(905,285),(905,262)]); rel((.20,.17,.33)); rr(975,1000,90,34,8); rel((.20,.17,.33))
    poli([(868,150),(906,120),(906,352),(868,372)]); rel((1,1,1)); poli([(868,150),(906,120),(906,352),(868,372)]); c.set_source_rgb(*NAR); c.set_line_width(7); c.stroke()
PAB=C.ImageSurface(C.FORMAT_RGB24,W,H); _c=c; c=C.Context(PAB); pabellon(); c=_c
def red(hin,delante):
    x,y=ARO; c.save(); c.translate(x,y); c.scale(1,.26); c.arc(0,0,56,0 if delante else math.pi,math.pi if delante else 2*math.pi); c.restore(); c.set_source_rgb(*NAR); c.set_line_width(10); c.stroke()
    if delante:
        c.set_source_rgba(1,1,1,.95); c.set_line_width(3.5); an=32+16*hin
        for k in range(7):
            u=-1+k/3
            for d in(-1/3,1/3):
                if abs(u+d)<=1.01: c.move_to(x+54*u,y+12*math.sqrt(max(0,1-u*u))); c.line_to(x+an*(u+d),y+88+14*hin); c.stroke()
        c.move_to(x+56,y); c.line_to(x+66,y); c.set_source_rgb(*NAR); c.set_line_width(12); c.stroke()
def balon(x,y,a,q=42):
    c.save(); c.translate(x,y); c.rotate(a); c.arc(0,0,q,0,7); rel(NAR); c.arc(0,0,q,0,7); c.clip(); c.set_source_rgb(.30,.08,.05); c.set_line_width(4)
    c.move_to(-q,0); c.line_to(q,0); c.stroke(); c.move_to(0,-q); c.line_to(0,q); c.stroke()
    for s in(-1,1): c.arc(s*q*1.25,0,q*.85,0,7); c.stroke()
    c.restore(); c.arc(x-q*.35,y-q*.4,q*.22,0,7); rel((1,.72,.55),.7)
def pos_balon(b,L):
    s=350; wr,wl=L[5],L[6]
    if b<42: f=abs(math.cos(math.pi*b)); y0=SUELO+14-42; return wr[0]+12,y0+(wr[1]+46-y0)*f,b*1.2
    if b<44.45: u=r(b,42,.5); m=(wr+wl)/2+V(16,-34); q=wr+V(12,46); return *(q*(1-u)+m*u),50.4
    P=pos_balon(44.449,luces(44.449))
    if b<46: u=(b-44.45)/1.55; return P[0]+(ARO[0]-P[0])*u,P[1]+(ARO[1]-10-P[1])*u-4*170*u*(1-u),50.4-u*7
    u=b-46; y1=SUELO-28; t1=1.0
    if u<t1: return ARO[0]+4*u,ARO[1]-10+(y1-ARO[1]+10)*u**1.7,43.4
    u-=t1; h=230
    while u>1.0: u-=1.0; h*=.45
    return ARO[0]+4+30*(b-47),y1-h*4*u*(1-u),43.4+(b-47)
def persona(L,b):
    def tubo(i,j,q,col): c.move_to(*L[i]); c.line_to(*L[j]); c.set_line_cap(1); c.set_line_width(q); c.set_source_rgb(*col); c.stroke()
    LEJ=tuple(v*.72 for v in TRAJE)
    def pie(i,k,col):
        d=L[i]-L[k]; d/=np.linalg.norm(d); x,y=L[i]; c.save(); c.translate(x,y); c.rotate(math.atan2(d[1],d[0])-math.pi/2-.05); rr(-17,2,66,26,12); rel(col); c.restore()
    tubo(8,10,46,LEJ); tubo(10,12,34,LEJ); pie(12,10,(.82,.80,.84)); tubo(2,4,30,LEJ); tubo(4,6,25,LEJ); c.arc(*(L[6]+V(3,8)),15,0,7); rel((.62,.38,.28))
    hm=(L[7]+L[8])/2; sm=(L[1]+L[2])/2; ca=L[0]
    poli([L[1],L[2],L[8],L[7]]); c.set_source_rgb(*TRAJE); c.set_line_join(1); c.set_line_width(48); c.stroke_preserve(); c.fill()
    c.move_to(*sm); c.line_to(*ca); c.set_line_width(28); c.set_source_rgb(.72,.46,.34); c.stroke()
    w=18*math.sin(2*math.pi*b-1); c.move_to(ca[0]-20,ca[1]-26); c.curve_to(ca[0]-70,ca[1]-40,ca[0]-78+w,ca[1]+10,ca[0]-66+w,ca[1]+44); c.set_line_width(24); c.set_source_rgb(.23,.10,.09); c.stroke()
    c.arc(*ca,42,0,7); rel((.72,.46,.34)); c.arc(ca[0]-4,ca[1]-4,45,math.pi*.86,math.pi*1.93); c.close_path(); rel((.23,.10,.09))
    c.save(); c.arc(*ca,43,0,7); c.clip(); c.rectangle(ca[0]-50,ca[1]-24,100,13); rel(NAR); c.restore(); c.arc(ca[0]+26,ca[1]+2,4,0,7); rel((.15,.07,.07))
    tubo(7,9,50,TRAJE); tubo(9,11,37,TRAJE); pie(11,9,(1,1,1)); tubo(1,3,33,TRAJE); tubo(3,5,27,TRAJE); c.arc(*(L[5]+V(3,8)),16,0,7); rel((.72,.46,.34))
def bombilla(x,y,k,luz):
    if luz<1:
        g=C.RadialGradient(x,y,0,x,y,62*k); g.add_color_stop_rgba(0,*BOM,.55*(1-luz)); g.add_color_stop_rgba(.4,1,.66,.25,.16*(1-luz)); g.add_color_stop_rgba(1,1,.6,.2,0); c.set_source(g); c.arc(x,y,62*k,0,7); c.fill()
    c.arc(x,y,17*k,0,7); rel(BOM); c.arc(x,y,11*k,0,7); rel((1,.97,.86))
TXT=[(0,"¿QUÉ VES AQUÍ?","13 LUCES QUIETAS","Dilo antes de que se muevan"),(4.7,"¡UNA PERSONA!","¿A QUE SÍ?","Quietas no decían nada"),
     (9,"NI CARA NI CUERPO","SOLO 13 LUCES","La persona la pone tu cerebro"),(14,"LAS CAMBIO DE SITIO","¿Y LA PERSONA?","Cada luz se mueve igual que antes"),
     (20.3,"VUELVEN A SU SITIO","¡AHÍ ESTÁ!","Reconoces cómo se mueve un cuerpo"),(24.3,"BOCA ABAJO","CUESTA MÁS","Es el mismo paseo, del revés"),
     (28.4,"RETO FINAL","¿QUÉ HACE AHORA?","Escríbelo antes de que dé la luz"),(39.6,"¡BALONCESTO!","¿ACERTASTE?","La misma jugada, con la luz dada"),
     (46.1,"¡CANASTA!","Y SOLO 13 LUCES","Se llama movimiento biológico"),(50,"¿QUÉ VES AQUÍ?","13 LUCES QUIETAS","Dilo antes de que se muevan")]
def marcador(b,luz):                                      # marcador de mesa, abajo
    i=[k for k,x in enumerate(TXT) if b>=x[0]][-1]; b0,l1,l2,s=TXT[i]; u=1 if i==0 else ez((b-b0)/.35)
    if luz>0:
        for x in(150,790): c.rectangle(x,1480,34,130); rel((.20,.17,.33),luz)
        c.save(); c.translate(487,1612); c.scale(1,.05); c.arc(0,0,430,0,7); c.restore(); rel((.3,.15,.05),.35*luz)
    rr(75,1142,825,356,30); rel((.27,.20,.38)); rr(87,1154,801,332,20); rel((.035,.02,.055))
    c.save(); rr(87,1154,801,332,20); c.clip(); c.translate(0,(1-u)*26)
    tx(l1,487,1274,98,"Anton",CRE,u); tx(l2,487,1398,98,"Anton",LED,u); tx(s,487,1460,40,"DM Sans",CRE,u,1); c.restore()
def cuadro(b):
    L=luces(b); luz=r(b,39.5,.9)*(1-r(b,48.9,1)); k=camara(b)[0]/460; k=.55+.45*k
    if luz>0:
        c.set_source_surface(PAB); c.paint(); x,y,a=pos_balon(b,L) if b>=39.5 else (0,0,0); hin=max(0,1-abs(b-46.25)/.3)
        for q in(L[11],L[12]): c.save(); c.translate(q[0]+12,SUELO+4); c.scale(1,.18); c.arc(0,0,60,0,7); c.restore(); rel((.35,.18,.08),.35)
        c.save(); c.translate(x,SUELO+16); c.scale(1,.2); c.arc(0,0,38,0,7); c.restore(); rel((.35,.18,.08),.35)
        red(hin,0); dentro=46<=b<46.35
        if dentro: balon(x,y,a)
        persona(L,b)
        red(hin,1)
        if not dentro: balon(x,y,a)
        if luz<1: c.set_source_rgba(*NOC,1-luz); c.paint()
    else: c.set_source_rgb(*NOC); c.paint()
    for q in L: bombilla(q[0],q[1],k,luz)
    marcador(b,luz)
if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
if sys.argv[1]=="--prueba":
    s,x=camara(16); e=0
    for i in range(400):                                  # con las luces barajadas, el paso de cada una es idéntico al del paseo sin barajar
        b=15.5+4.4*i/400; a0,a1=(np.stack([x+s*q[:,0],SUELO-s*q[:,1]],1) for q in(plano(andar(b)),plano(andar(b+.05)))); e=max(e,abs((luces(b+.05)-luces(b))-(a1-a0)).max())
    print("diferencia máxima de movimiento al barajar:",e,"px")
    print("a oscuras / con luz, misma jugada:",max(abs(luces(34+g)-luces(42+g)).max() for g in np.linspace(0,3.9,200)),"px")
    Q=[luces(b) for b in np.linspace(0,NB,1500)]; print("luces x",min(q[:,0].min() for q in Q),max(q[:,0].max() for q in Q),"y",min(q[:,1].min() for q in Q),max(q[:,1].max() for q in Q))
    print("salto máximo entre fotogramas:",max(abs(p-q).max() for p,q in zip(Q,Q[1:])),"px; bucle:",abs(luces(NB-1e-6)-luces(0)).max()); sys.exit()
# ---- audio: disco de sintetizador en mi menor a 112. Al barajar las luces se barajan las MISMAS notas; boca abajo, la melodía se invierte
SR=44100; n=int(D*SR); L=np.zeros(n+SR*3); R=np.zeros(n+SR*3); rg=np.random.default_rng(3)
def suma(x,b,p=0):
    a=int(b*B*SR)
    if 0<=a<len(L): k=min(len(L)-a,len(x)); L[a:a+k]+=x[:k]*(1-p)/2; R[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12); eje=lambda d: np.arange(int(d*SR))/SR
def sierra(f,x,brillo,k=22): return sum(np.sin(2*np.pi*f*j*x)/j*np.exp(-j/brillo) for j in range(1,k) if f*j<15000)
def bajo(m,d,v): x=eje(d); return v*np.minimum(1,x/.004)*np.minimum(1,(d-x)/.02)*np.exp(-3*x)*(sierra(hz(m),x,3.2)+1.3*np.exp(-22*x)*sierra(hz(m),x,12))
def lead(m,d,v): x=eje(d); vi=.004*np.sin(2*np.pi*5.5*x)*np.minimum(1,x/.25); f=hz(m); e=np.minimum(1,x/.012)*np.minimum(1,(d-x)/.05)*np.exp(-1.2*x); return v*e*(sierra(f,x+vi/40,5)+sierra(f*1.006,x,5))
def cuerdas(ac,d,v,at=.25): x=eje(d); e=np.minimum(1,x/at)*np.minimum(1,(d-x)/.25); return v*e*sum(sierra(hz(m)*q,x,3.5,12) for m in ac for q in(1,1.004))
def arp(m,v): x=eje(.3); return v*np.exp(-13*x)*np.minimum(1,x/.003)*(np.sin(2*np.pi*hz(m)*x+1.6*np.exp(-18*x)*np.sin(4*np.pi*hz(m)*x)))
def bombo(v): x=eje(.28); return v*np.exp(-11*x)*np.sin(2*np.pi*(48*x+9*(1-np.exp(-28*x))))
def ruido(d): return rg.standard_normal(int(d*SR))
def charles(v,d=.05): x=eje(d+.02); return v*np.exp(-x/d*3)*np.diff(ruido(d+.02),prepend=0)[:len(x)]
def palma(v): x=eje(.18); z=np.convolve(ruido(.18),[.5,.5],"same")[:len(x)]; return v*z*(np.exp(-70*x)+.7*(x>.012)*np.exp(-70*np.maximum(0,x-.012))+.6*(x>.024)*np.exp(-24*np.maximum(0,x-.024)))
def bote(v): x=eje(.22); return v*np.exp(-22*x)*(np.sin(2*np.pi*(92*x+3*(1-np.exp(-60*x))))+.5*np.exp(-60*x)*np.sin(2*np.pi*410*x))
def soplo(d,v,sube): x=eje(d); z=ruido(d)[:len(x)]; z=np.convolve(z,np.ones(9)/9,"same"); return v*z*((x/d)**2 if sube else np.exp(-5*x/d)*np.minimum(1,x/.03))
AC=[((64,67,71),40),((60,64,67),36),((62,66,69),38),((59,62,66),35)]                          # mi menor, do, re, si menor
MEL=[(0,76,.75),(1,79,.5),(1.5,78,.5),(2,76,1),(3.5,74,.5),(4,76,.75),(5,72,.5),(5.5,74,.5),(6,76,1.4)]
def armonia(b): return AC[int(b//4)%4]
for t in range(0,NB):
    ac,ra=armonia(t); fuerte=(4<=t<28) or (40<=t<49); reto=28<=t<40
    if fuerte:
        suma(bombo(.62),t)
        if t%2: suma(palma(.20),t,.1)
        suma(charles(.13,.09),t+.5,.35); suma(charles(.05),t+.25,-.3); suma(charles(.05),t+.75,-.3)
        for o,m in((0,ra),(.5,ra+12),(.75,ra+12)): suma(bajo(m,.24 if o else .27,.26),t+o)
    elif reto:                                             # tensión: chasquidos, bajo suelto y reloj
        suma(palma(.09) if t%2 else charles(.10),t,.2); suma(arp(88 if t%4 else 95,.07),t,-.4)
        if t%4 in(0,3): suma(bajo(ra,.4,.25),t+(.5 if t%4==3 else 0))
        if t>=36:
            for o in(.25,.5,.75): suma(charles(.03+.015*(t-36)),t+o)
    else:
        suma(arp(83 if t%4 else 88,.10),t,.3)               # inicio y final: solo el pulso
    if fuerte or reto:
        for q in range(4): suma(arp(ac[(q+t)%3]+12*(q%2)+12,.055 if fuerte else .035),t+q/4,.6*(-1)**q)
for b0 in range(0,NB,4):
    ac,_=armonia(b0); suma(cuerdas([m-(12 if m>66 else 0) for m in ac],4*B,.020 if 4<=b0<28 or 40<=b0<48 else .013),b0,0)
rit=[(b,d) for b,_,d in MEL]; nor=[m for _,m,_ in MEL]; bar=[nor[i] for i in(5,1,8,4,0,6,2,7,3)]   # mismas notas, otro orden
inv=[152-m+(-1 if (152-m)%12 in(10,1,3,5,8) else 0) for m in nor]
for a0,no in((6,nor),(14.5,bar),(20.5,nor)):
    for (o,d),m in zip(rit,no):
        if a0!=20.5 or a0+o<24: suma(lead(m,d*B,.052),a0+o,.15)
for (o,d),m in list(zip(rit,inv))[:5]: suma(lead(m,d*B,.050),24+o,-.15)
for o,m,d in((40.5,76,.5),(41,79,.5),(41.5,83,1.2),(43,81,.5),(43.5,79,.5),(44,78,1.4),(46,83,.5),(46.5,86,.5),(47,88,1.6)): suma(lead(m,d*B,.055),o,.15)
suma(soplo(1.0,.16,1),4-1/B,0); suma(soplo(.8,.10,0),14,-.5); suma(soplo(.8,.10,0),20,.5); suma(soplo(1.0,.16,1),39.8-1/B); suma(soplo(.9,.13,0),49)
x=eje(.05); suma(.5*np.exp(-130*x)*ruido(.05)[:len(x)],39.6)                                    # interruptor
for b in(40.5,41.5): suma(bote(.62),b,-.3)
suma(soplo(.32,.42,0),46.02,.5); suma(bote(.5),47,.4); suma(bote(.3),48,.45)
m=np.stack([L[:n],R[:n]],1); q=np.arange(n)/SR; m*=np.minimum(1,(D-q)/.05)[:,None]; m=np.tanh(1.2*m/np.percentile(abs(m),99.8)); m*=.72/abs(m).max()
wav=os.path.join(tempfile.mkdtemp(),"a.wav"); w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",wav,"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-t",f"{D:.3f}","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
for i in range(round(D*F)): cuadro(i/F/B); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
ff.stdin.close(); sys.exit(ff.wait())
