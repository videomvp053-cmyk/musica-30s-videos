# «Haz desaparecer a este conejo»: el punto ciego del ojo derecho y cómo el cerebro rellena el hueco, contado como un truco de teatro.
# Honesto: el conejo se dibuja entero en TODOS los fotogramas y la varita está SIEMPRE partida (hueco de 130 px); lo que falta o se arregla lo pone el ojo.
# Geometría: el punto ciego está a unos 16° hacia fuera y 2° por debajo de donde miras, y mide unos 6° x 7° (PMC8568268). El conejo recorre toda la
# zona en la que puede caer con el móvil a 9-20 cm. Comprobación: --prueba
# Uso: python3 2026-12-31-conejo-punto-ciego.py salida.mp4 | --foto pulso salida.png | --prueba
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; B=60/96; NB=52; D=NB*B
NAR=(.95,.27,.13); LAV=(.45,.43,.82); CRE=(1,.96,.86); ORO=(1,.79,.27); VINO=(.55,.06,.17); TIN=(.13,.08,.17); PLU=(.20,.10,.24)
ESTR=(110,690); YB=760; X0,X1=470,1008; HUECO=130; LARGO=590
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(b,a,d=1.): return ez((b-a)/d)
def lin(b,a,z): return max(0,min(1,(b-a)/(z-a)))
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rel(col,a=1): c.set_source_rgba(*col,a); c.fill()
def tra(col,w,a=1): c.set_source_rgba(*col,a); c.set_line_width(w); c.stroke()
def rr(x,y,w,h,q): c.new_sub_path(); c.arc(x+w-q,y+q,q,-1.5708,0); c.arc(x+w-q,y+h-q,q,0,1.5708); c.arc(x+q,y+h-q,q,1.5708,3.1416); c.arc(x+q,y+q,q,3.1416,4.7124); c.close_path()
def poli(p): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
def ov(x,y,a,b,g=0): c.save(); c.translate(x,y); c.rotate(g); c.scale(a,b); c.new_sub_path(); c.arc(0,0,1,0,7); c.restore()
def tx(s,x,y,z,f,col,a=1,b=0,mx=790):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=1; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s); c.new_path()
def estrella(x,y,q,g=0):
    p=[(x+(q if k%2==0 else q*.5)*math.sin(g+k*math.pi/5),y-(q if k%2==0 else q*.5)*math.cos(g+k*math.pi/5)) for k in range(10)]
    poli(p); c.set_line_join(1); rel(ORO); poli(p); tra(TIN,q*.13); c.new_path(); c.arc(x,y,q*.17,0,7); rel(TIN)
def conejo(x,y,s=1,t=0,saluda=0):                         # centro de la caja del conejo con su chistera (≈112x190 px a escala 1)
    c.save(); c.translate(x,y); c.scale(s,s)
    pes=1 if (t%5.2)>5.0 else 0
    for k in(-1,1):
        g=k*(.13+.05*math.sin(2*math.pi*t/2+k))
        c.save(); c.translate(k*15,-34); c.rotate(g); ov(0,-32,12.5,37); rel((1,1,1)); ov(0,-30,6,26); rel((1,.66,.68)); c.restore()
    ov(0,-10,36,32); rel((1,1,1))
    for k in(-1,1):
        ov(k*13,-14,4.6,1 if pes else 6.4); rel(TIN)
        if not pes: ov(k*13+1.6,-16.5,1.6,1.9); rel((1,1,1))
        ov(k*22,-2,6,4); rel((1,.72,.72))
    ov(0,-4,4.5,3.4); rel(NAR); rr(-5,1,4.6,8,1.5); rel((.93,.93,.95)); rr(.6,1,4.6,8,1.5); rel((.93,.93,.95))
    for k in(-1,1): ov(k*26,14,9,8); rel((1,1,1))
    ov(0,20,56,9); rel((.09,.06,.13))                      # ala
    poli([(-39,22),(39,22),(33,92),(-33,92)]); rel(TIN); poli([(-39,24),(39,24),(37.5,42),(-37.5,42)]); rel(NAR); ov(0,92,33,5); rel(TIN)
    for k in(-1,1): ov(k*26,17,9,6); rel((1,1,1))
    c.restore()
def varita(x,y):                                          # SIEMPRE partida: dos trozos y un hueco vacío
    h=LARGO/2; g=HUECO/2
    for s in(-1,1):
        a,z=(y-h,y-g) if s<0 else (y+g,y+h); c.rectangle(x-19,a,38,z-a); rel(CRE)
        p=(a,54) if s<0 else (z-54,54); c.rectangle(x-19,p[0],38,p[1]); rel(NAR)
def fondo():
    c.set_source_rgb(*LAV); c.paint()
    c.rectangle(0,1165,W,90); rel((.66,.42,.30)); c.rectangle(0,1165,W,8); rel((.80,.55,.38))
    for k in range(-9,10): c.move_to(540+k*70,1173); c.line_to(540+k*82,1255); tra((.45,.25,.20),2.5,.6)
    c.rectangle(0,1255,W,H); rel(PLU); c.rectangle(0,1255,W,14); rel(ORO)
    for k in range(9): c.arc(60+k*120,1255,26,math.pi,0); c.close_path(); rel(ORO); c.arc(60+k*120,1255,16,math.pi,0); c.close_path(); rel((1,.93,.68))   # candilejas
def cenefa(b):                                            # bambalina: ondas de terciopelo con flecos
    c.rectangle(0,0,W,392); rel(VINO)
    for k in range(5):
        x=k*270-135; m=5*math.sin(2*math.pi*b/4+k)
        c.move_to(x,370); c.curve_to(x+50,470+m,x+220,470+m,x+270,370); c.line_to(x+270,350); c.line_to(x,350); c.close_path(); rel(VINO)
        c.move_to(x,376); c.curve_to(x+50,476+m,x+220,476+m,x+270,376); tra(ORO,12)
    for k in range(6): ov(k*270-135,378,15,15); rel(ORO); poli([(k*270-143,388),(k*270-127,388),(k*270-119,430),(k*270-151,430)]); rel(ORO)
    for k in range(28):
        g=C.LinearGradient(k*40,0,k*40+40,0); g.add_color_stop_rgba(0,0,0,0,.16); g.add_color_stop_rgba(.5,1,.5,.5,.05); g.add_color_stop_rgba(1,0,0,0,.16); c.set_source(g); c.rectangle(k*40,0,40,372); c.fill()
def telon(u):                                             # telón lateral que se cierra (u=1) para cambiar de número
    if u<=0: return
    for s in(0,1):
        c.save()
        if s: c.translate(W,0); c.scale(-1,1)
        w=560*u; c.rectangle(0,300,w,900); rel((.66,.09,.20)); n=9
        for k in range(n):
            x=w*k/n; g=C.LinearGradient(x,0,x+w/n,0); g.add_color_stop_rgba(0,.2,0,.06,.55); g.add_color_stop_rgba(.55,1,.45,.45,.18); g.add_color_stop_rgba(1,.2,0,.06,.55); c.set_source(g); c.rectangle(x,300,w/n+1,900); c.fill()
        c.rectangle(w-10,300,10,900); rel(ORO); c.rectangle(0,1186,w,14); rel(ORO); c.restore()
TX=[(0,"HAZ DESAPARECER","A ESTE CONEJO","Sin tocar la pantalla"),(4,"TAPA EL OJO IZQUIERDO","Y ACERCA EL MÓVIL","A un palmo de la cara"),
    (10,"MIRA LA ESTRELLA","NO MIRES AL CONEJO","¿En qué momento se va?"),(21,"¿SE HA IDO?","AHÍ VUELVE","Si no, acerca o aleja un poco el móvil"),
    (27,"POR AQUÍ SALE EL NERVIO","Y NO HAY SENSORES","Es el punto ciego: cada ojo tiene uno"),(35,"TAPA OTRA VEZ Y MIRA","LA VARITA ESTÁ ROTA","Ojo izquierdo tapado, vista en la estrella"),
    (42,"¿SE HA ARREGLADO?","LA RELLENA TU CEREBRO","Usa lo que hay alrededor del hueco"),(47,"ABRE LOS DOS OJOS","ESTABA TODO AHÍ","¿Te ha salido? Escribe SÍ o NO")]
def textos(b):
    i=[k for k,q in enumerate(TX) if b>=q[0]][-1]; b0,l1,l2,s=TX[i]; u=1 if i==0 else ez((b-b0)/.4)
    c.save(); c.translate(0,-18*(1-u)); tx(l1,487,232,98,"Anton",CRE,u,0,810); tx(l2,487,346,98,"Anton",ORO,u,0,810); c.restore()
    rr(75,1308,825,112,18); rel(CRE); rr(85,1318,805,92,12); tra(VINO,4); tx(s,487,1380,44,"DM Sans",TIN,u,1,760)
rg0=np.random.default_rng(5); GENTE=[(60+k*122+rg0.uniform(-14,14),rg0.uniform(0,30),rg0.integers(0,4),rg0.uniform(0,1)) for k in range(9)]
def publico(b,alegria):
    for x,dy,tipo,f in GENTE:
        y=1690+dy-14*abs(math.sin(math.pi*(b+f)))*alegria; col=(.10,.045,.13)
        rr(x-74,y+52,148,300,60); rel(col); ov(x,y,46,52); rel(col)
        if tipo==0: ov(x,y-54,22,20); rel(col)
        if tipo==1: ov(x-40,y-34,17,17); rel(col); ov(x+40,y-34,17,17); rel(col)
        if tipo==2: rr(x-58,y-34,116,12,6); rel(col); rr(x-34,y-78,68,50,10); rel(col)
        if tipo==3 and alegria>.05:
            for s in(-1,1): c.move_to(x+s*56,y+90); c.line_to(x+s*78,y+90-140*alegria); c.set_line_cap(1); tra(col,28); ov(x+s*78,y+84-140*alegria,19,21); rel(col)
def lienzo(u,y0,y1):                                      # decorado pintado que baja con dos cuerdas
    dy=-(y1+40)*(1-u); c.save(); c.translate(0,dy)
    for x in(200,800): c.move_to(x,-200); c.line_to(x,y0); tra((.85,.70,.45),7)
    rr(75,y0,850,y1-y0,10); rel(CRE); rr(75,y0-14,850,26,13); rel((.52,.30,.20)); rr(75,y1-12,850,26,13); rel((.52,.30,.20))
def cara(x,y,s):
    c.save(); c.translate(x,y); c.scale(s,s)
    ov(0,-22,118,128); rel((.25,.13,.12)); rr(-34,90,68,80,20); rel((.80,.53,.40)); ov(0,0,100,122); rel((.91,.65,.50)); ov(0,-96,96,44); rel((.25,.13,.12))
    ov(44,-6,22,15); rel((1,1,1)); ov(36,-6,10,11); rel(TIN); c.move_to(20,-38); c.curve_to(34,-52,56,-52,70,-38); c.set_line_cap(1); tra((.25,.13,.12),8)
    c.move_to(4,4); c.line_to(-4,34); c.line_to(8,36); tra((.70,.42,.32),6); c.move_to(-26,68); c.curve_to(-8,84,24,84,38,64); tra((.62,.16,.17),8); c.restore()
def mano(x,y,s,g):                                        # palma que tapa el ojo
    c.save(); c.translate(x,y); c.rotate(g); c.scale(s,s); m=(.97,.74,.60); c.set_line_cap(1)
    for k in range(4): c.move_to(-36+k*24,-10); c.line_to(-40+k*27,-84-(10 if k in(1,2) else 0)); tra((.70,.42,.32),29); c.move_to(-36+k*24,-10); c.line_to(-40+k*27,-84-(10 if k in(1,2) else 0)); tra(m,22)
    c.move_to(-40,34); c.line_to(-76,-8); tra(m,24); rr(-50,-26,100,96,32); rel(m); rr(-38,60,76,170,20); rel(NAR); c.restore()
def instrucciones(b):
    u=r(b,4,.9)*(1-r(b,9.3,.8))
    if u<=0: return
    lienzo(u,505,1130); q=r(b,5.1,.7)
    cara(270,760,1.12); mano(270-50-190*(1-q),760+46+150*(1-q),1.0,.0)                                # tu izquierda, como en un espejo
    tx("tu izquierda",250,1090,40,"DM Sans",TIN,1,1,300)
    v=r(b,6.8,1.2); c.save(); c.translate(600,760); c.scale(.92,.92)                               # perfil y móvil
    ov(-30,-26,100,120); rel((.25,.13,.12)); c.move_to(-10,-110); c.curve_to(60,-100,62,-60,60,-34); c.line_to(86,10); c.line_to(62,22); c.line_to(66,52); c.curve_to(62,96,20,106,-20,96); c.line_to(-40,-60); c.close_path(); rel((.91,.65,.50)); rr(-60,80,64,90,16); rel((.80,.53,.40))
    ov(40,-24,7,12); rel(TIN); c.restore()
    xm=850-70*v; rr(xm,672,26,176,10); rel(TIN); c.rectangle(xm-3,684,5,152); rel(LAV)
    c.move_to(684,920); c.line_to(xm+4,920); tra(NAR,8); [ (c.move_to(x,902),c.line_to(x,938),tra(NAR,8)) for x in(684,xm+4)]
    tx("un palmo",720,995,46,"DM Sans",NAR,1,1,300); tx("unos 15 cm",720,1050,38,"DM Sans",TIN,1,0,300); c.restore()
CX,CY,RO=385,935,168; NOD=(385,862); TH=math.radians(28)      # ojo derecho visto desde arriba (esquema): la nariz queda a la izquierda
def retina(th):
    dx,dy=-math.sin(th),math.cos(th); ax,ay=NOD[0]-CX,NOD[1]-CY; k=ax*dx+ay*dy; t=-k+math.sqrt(k*k-(ax*ax+ay*ay-RO*RO)); return NOD[0]+dx*t,NOD[1]+dy*t
def esquema(b):
    u=r(b,27,.9)*(1-r(b,34.2,.8))
    if u<=0: return
    lienzo(u,480,1150); yo=590; th=math.radians(11+17*r(b,28.4,1.9)+9*r(b,32.7,1.2)); ciego=abs(th-TH)<math.radians(6.5); hx,hy=retina(th); ox=NOD[0]+(NOD[1]-yo)*math.tan(th)
    nx,ny=retina(TH); c.move_to(nx,ny); c.curve_to(nx-20,ny+44,nx-24,ny+60,nx-20,1140); c.set_line_cap(0); tra((.96,.74,.30),52)
    c.new_path(); c.arc(CX,CY,RO+13,0,7); rel((.86,.80,.80)); c.arc(CX,CY,RO,0,7); rel((.99,.985,.99)); c.move_to(nx,ny); c.line_to(nx-9,ny+20); tra((.96,.74,.30),46)
    ov(CX,CY-RO-2,62,22); rel((.62,.82,.93)); ov(CX,CY-RO+40,50,19); rel((.75,.88,.95)); ov(CX,CY-RO+40,50,19); tra((.45,.62,.75),4)
    for g in range(-64,69,6):                             # sensores: cubren la retina menos la salida del nervio
        t=math.radians(g)
        if abs(t-TH)<math.radians(8): continue
        x,y=retina(t); on=abs(t-th)<math.radians(3.2) or abs(g)<3; c.arc(x,y,11 if on else 8,0,7); rel(NAR if on else (.45,.43,.82))
    c.set_line_cap(1); c.move_to(NOD[0],yo+40); c.line_to(*retina(0)); tra(ORO,7); c.move_to(ox,yo+46); c.line_to(NOD[0],NOD[1]); c.line_to(hx,hy); tra(NAR,7)
    if ciego: c.arc(nx,ny,30+4*math.sin(2*math.pi*b),0,7); tra(NAR,8)
    estrella(NOD[0],yo,36); conejo(ox+4,yo-2,.46,b)
    tx("tu ojo derecho,",748,1040,34,"DM Sans",TIN,1,1,280); tx("desde arriba",748,1082,34,"DM Sans",TIN,1,1,280)
    tx("nervio",nx-100,1100,34,"DM Sans",TIN,1,1,150)
    tx("LO QUE VES",748,600,46,"Anton",TIN,1,0,300); rr(598,622,300,290,16); rel(LAV); rr(598,622,300,290,16); tra(TIN,8)
    estrella(652,760,32); d=1-max(0,min(1,(abs(math.degrees(th-TH))-5.5)/2)); xi=652+(math.degrees(th))*5.6
    c.save(); rr(602,626,292,282,13); c.clip(); c.push_group(); conejo(xi+20,776,.62,b); c.pop_group_to_source(); c.paint_with_alpha(1-d); c.restore()
    c.restore()
def xcon(b):
    if b<10.6: return 800
    if b<21: return X0+(X1-X0)*lin(b,11,20.6)
    if b<27: return X1-(X1-600)*lin(b,21.4,26.8)
    return 800
def alto(b): return YB+3*math.sin(2*math.pi*b/4)
def xvar(b): return X0+(X1-X0)*lin(b,36.4,43.4)-(X1-700)*lin(b,43.8,47.6)
def telones(b): return max(r(b,26.3,.6)*(1-r(b,27.6,.7)),r(b,34,.6)*(1-r(b,35.2,.7)))
FON=C.ImageSurface(C.FORMAT_RGB24,W,H); _c=c; c=C.Context(FON); fondo(); c=_c
def cuadro(b):
    c.set_source_surface(FON); c.paint()
    esc=27<=b<34.9
    if not esc and not 4.9<b<9.5:
        q=1+.10*math.cos(2*math.pi*b)*(1 if b<4 else .5); estrella(*ESTR,48*q)
        if b<11 or 21<=b<22: 
            if b<4 or b>=10: k=(b*1.0)%1; c.arc(*ESTR,58+26*k,0,7); tra(CRE,6,(1-k)*.9)
    if b<27: 
        if b<4 or b>9.3: x=xcon(b); a=r(b,10.3,.3)*(1-r(b,10.75,.3)) if 10<b<11.2 else 0; x=800+(X0-800)*r(b,10.0,1.0) if 10<=b<11 else x; conejo(x,alto(b),1,b)
    elif 35<=b<47.6: varita(xvar(b),alto(b))
    elif b>=47.6: varita(700,alto(b)-900*r(b,49.6,1.3))
    if b>=47: conejo(1100-(300)*r(b,47,1.2),alto(b),1,b)
    if 27<=b<35: esquema(b)
    instrucciones(b); telon(telones(b)); cenefa(b)
    publico(b,max(.0,.35*(b<4),r(b,21,.5)*(1-r(b,23,1))*.7,r(b,47,.6)*(1-r(b,51,1)))); textos(b)
if __name__=="__main__" and sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
if sys.argv[1]=="--prueba":
    for mm in(62,66,70):                                  # anchura real de la imagen en un móvil
        px=1080/mm
        for d in(100,120,150,180,200):
            sep=d*math.tan(math.radians(16))*px; bw=d*math.radians(6)*px; bh=d*math.radians(7)*px; dy=d*math.tan(math.radians(2))*px; x=ESTR[0]+sep
            t=sum(B/200 for k in range(int(10.4*200)) if abs(xcon(10.6+k/200)-x)<(bw-112)/2)
            print(f"móvil de {mm} mm a {d/10:.0f} cm: punto ciego en x={x:.0f}, {bw:.0f}x{bh:.0f} px, centro {dy:.0f} px bajo la estrella (conejo a {YB-ESTR[1]}); conejo tapado entero {t:.1f} s; hueco de la varita cabe: {HUECO<bh and LARGO>bh*1.3}")
    sys.exit()
# ---- audio: habanera de acordeón en la menor a 96, contrabajo, castañuelas; redoble de caja mientras pasa el conejo, arpa al pasar la varita
SR=44100; n=int(D*SR); L=np.zeros(n+SR*3); R=np.zeros(n+SR*3); rg=np.random.default_rng(3)
def suma(x,b,p=0):
    a=int(b*B*SR)
    if 0<=a<len(L): k=min(len(L)-a,len(x)); L[a:a+k]+=x[:k]*(1-p)/2; R[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12); eje=lambda d: np.arange(int(d*SR))/SR
def acord(m,d,v,at=.035):                                  # tres lengüetas algo desafinadas (musette) con fuelle
    x=eje(d); e=np.minimum(1,x/at)*np.minimum(1,np.maximum(0,(d-x))/.05)*(1+.10*np.sin(2*np.pi*x/max(d,.6))); o=0
    for q in(1,1.0055,.9948): o=o+sum(np.sin(2*np.pi*hz(m)*q*j*x+j)*a for j,a in((1,1),(2,.75),(3,.62),(4,.30),(5,.34),(6,.14),(7,.16),(9,.07)))
    return v*e*o/3
def bajo(m,v): x=eje(.62); f=hz(m); return v*np.minimum(1,x/.005)*np.exp(-5*x)*(np.sin(2*np.pi*f*x)+.55*np.sin(4*np.pi*f*x)+.22*np.sin(6*np.pi*f*x)*np.exp(-9*x))
def arpa(m,v): x=eje(1.3); f=hz(m); return v*np.minimum(1,x/.003)*np.exp(-3.6*x)*(np.sin(2*np.pi*f*x)+.35*np.exp(-5*x)*np.sin(4*np.pi*f*x)+.15*np.exp(-9*x)*np.sin(6*np.pi*f*x))
def cast(v): x=eje(.06); return v*np.exp(-95*x)*(np.sin(2*np.pi*2350*x)+.7*np.sin(2*np.pi*3170*x)+.4*rg.standard_normal(len(x)))
def caja(v,d=.09): x=eje(d); return v*np.exp(-38*x)*(np.diff(rg.standard_normal(len(x)+1))*.7+.5*np.sin(2*np.pi*190*x))
def plato(v,d=1.6): x=eje(d); return v*np.exp(-2.8*x)*np.diff(rg.standard_normal(len(x)+1))*np.minimum(1,x/.004)
def bombo(v): x=eje(.3); return v*np.exp(-10*x)*np.sin(2*np.pi*(52*x+7*(1-np.exp(-30*x))))
Am,Dm,E7,F_,C_,G7=((57,60,64),45),((57,62,65),38),((56,59,62,64),40),((57,60,65),41),((55,60,64),36),((55,59,62,65),43)
PRO=[Am,Am,E7,E7,Am,Dm,E7,Am,Dm,Am,E7,Am,F_,E7,F_,C_,E7,Am,Dm,E7,Am,Am,Dm,E7,Am,E7]   # un acorde cada 2 pulsos
for i,(ac,ra) in enumerate(PRO):
    b=2*i; redo=10<=b<21
    for o,m,v in((0,ra,.40),(.75,ra+7,.24),(1,ra+12 if ra<44 else ra,.30),(1.5,ra+7,.26)): suma(bajo(m,v*(.75 if redo else 1)),b+o,0)
    if not redo and not 36<=b<42:
        for o in(.75,1.5): [suma(acord(m,.20,.021),b+o,.25) for m in ac]
    else: [suma(acord(m,2*B*.98,.011,.25),b,.25) for m in ac]
    if b<10 or 20<=b<36 or b>=42:
        for o,v in((0,.09),(.75,.05),(.875,.05),(1,.09),(1.5,.08)): suma(cast(v),b+o,-.45)
        suma(bombo(.30),b)
MEL=[(0,76,.75),(.75,75,.25),(1,76,.5),(1.5,72,.5),(2,69,1.4),(4,71,.75),(4.75,72,.25),(5,74,.5),(5.5,71,.5),(6,68,1.4),(8,69,.5),(8.5,72,.5),(9,76,.9),
     (20.5,76,.5),(21,77,.75),(21.75,76,.25),(22,74,.5),(22.5,71,.5),(23,72,.9),(24,72,.75),(24.75,74,.25),(25,69,.5),(25.5,72,.5),(26,71,.9),
     (27.5,72,.5),(28,77,.75),(28.75,76,.25),(29,72,1),(30,76,.75),(30.75,74,.25),(31,72,.9),(32.5,71,.5),(33,74,.5),(33.5,76,.5),(34,69,1.2),
     (42,69,.75),(42.75,71,.25),(43,72,.5),(43.5,76,.5),(44,77,.75),(44.75,76,.25),(45,74,.9),(46,71,.5),(46.5,74,.5),(47,80,.8),(48,81,.75),(48.75,80,.25),(49,81,.5),(49.5,76,.5),(50,80,.5),(50.5,76,.5),(51,71,.9)]
for b,m,d in MEL: suma(acord(m,d*B*.96,.075),b,-.12)
b=10.5                                                    # redoble que crece mientras el conejo cruza
while b<20.4: suma(caja(.022+.075*((b-10.5)/10)**1.5*(1+.35*math.sin(b*9))),b,.2); b+=.125
for t in range(11,21): suma(arpa(88 if t%2 else 83,.05),t,-.5)
suma(plato(.16),20.6,.2); suma(bombo(.6),20.6)
for k,m in enumerate((76,79,83,86)): suma(arpa(m-12,.10),28.2+k*.5,.3)
suma(arpa(56,.22),30.3); suma(arpa(57,.16),30.35)          # el rayo cae en el punto ciego
for k in range(26): suma(arpa([57,60,64,69,72,76,81,84,88][k%9]+(0 if k<9 else 0),.075),36.4+k*.21,.5*math.sin(k))
for k in range(9): suma(arpa([64,68,71,74,76,80,83,86,88][k],.12),41.2+k*.085,-.4+k*.1)
suma(plato(.15),47,-.2); suma(bombo(.5),47)
for b in(26.3,34):                                        # telón
    x=eje(.8); z=np.convolve(rg.standard_normal(len(x)),np.ones(14)/14,"same"); suma(.32*z*np.sin(np.pi*x/.8)**2,b)
m=np.stack([L[:n],R[:n]],1); q=np.arange(n)/SR; m*=np.minimum(1,(D-q)/.05)[:,None]; m=np.tanh(1.2*m/np.percentile(abs(m),99.8)); m*=.72/abs(m).max()
wav=os.path.join(tempfile.mkdtemp(),"a.wav"); w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",wav,"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-t",f"{D:.3f}","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
for i in range(round(D*F)): cuadro(i/F/B); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
ff.stdin.close(); sys.exit(ff.wait())
