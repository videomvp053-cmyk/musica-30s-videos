# «Mira a la rana 15 segundos y verás subir la roca»: efecto cascada (posefecto de movimiento), descrito por Addams en 1834.
# Honesto: cuando el agua se seca (pulsos 22,7 a 30) TODOS los fotogramas son el mismo dibujo; lo que sube lo pone el cerebro. Comprobación: --prueba
# Seguridad: el agua ocupa solo el centro, es una textura irregular de poco contraste y cae despacio (270 px/s); sin destellos.
# Uso: python3 2027-01-01-rana-cascada.py salida.mp4 | --foto segundo salida.png | --prueba
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; B=.75; NB=46; D=NB*B                    # 6/8: un pulso (negra con puntillo) cada 0,75 s
NAR=(.95,.27,.13); CRE=(1,.95,.83); TIN=(.20,.08,.17); TER=(.80,.40,.31); TER2=(.69,.31,.27); TER3=(.89,.53,.40); HOJ=(.10,.42,.36); HOJ2=(.18,.56,.42); POZ=(.05,.27,.34)
GX,GY,GW,GH=140,440,760,950; RX,RY=515,915; VEL=270; PARA=16.5; VUELVE=31.2
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=1.): return ez((t-a)/d)
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rel(col,a=1): c.set_source_rgba(*col,a); c.fill()
def tra(col,w,a=1): c.set_source_rgba(*col,a); c.set_line_width(w); c.stroke()
def rr(x,y,w,h,q): c.new_sub_path(); c.arc(x+w-q,y+q,q,-1.5708,0); c.arc(x+w-q,y+h-q,q,0,1.5708); c.arc(x+q,y+h-q,q,1.5708,3.1416); c.arc(x+q,y+q,q,3.1416,4.7124); c.close_path()
def poli(p): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
def ov(x,y,a,b,g=0): c.save(); c.translate(x,y); c.rotate(g); c.scale(a,b); c.new_sub_path(); c.arc(0,0,1,0,7); c.restore()
def tx(s,x,y,z,f,col,a=1,b=0,mx=820,al=0):                  # al=0 a la izquierda, .5 centrado
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=1; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]*al,y); c.set_source_rgba(*col,a); c.show_text(s); c.new_path()
def ruido(h,w,py,px,sem):                                   # manchas irregulares y periódicas, con periodo medio py x px
    g=np.random.default_rng(sem); fy=np.fft.fftfreq(h)[:,None]*py; fx=np.fft.fftfreq(w)[None]*px; q=np.hypot(fy,fx)
    z=np.fft.ifft2(np.fft.fft2(g.standard_normal((h,w)))*np.exp(-((q-1)/.33)**2)).real; return z/z.std()
def tinta(z,cols,cort,sua=.16):                             # colores planos con borde suave
    o=np.ones(z.shape+(3,))*np.array(cols[0])
    for k,t in enumerate(cort): m=np.clip((z-t)/sua+.5,0,1)[...,None]; o=o*(1-m)+np.array(cols[k+1])*m
    return o
def sup(o):
    a=np.zeros(o.shape[:2]+(4,),np.uint8); a[...,:3]=(np.clip(o[...,::-1],0,1)*255+.5).astype(np.uint8); a[...,3]=255
    return C.ImageSurface.create_for_data(bytearray(a.tobytes()),C.FORMAT_RGB24,o.shape[1],o.shape[0],o.shape[1]*4)
TIL=1350; AG=[(.28,.615,.69),(.33,.66,.73),(.395,.71,.765)]
AGUA=sup(np.tile(tinta(ruido(TIL,GW,120,62,4),AG,(-.55,.75)),(2,1,1)))
PARED=sup(tinta(ruido(GH,GW,78,150,9),[(.60,.33,.37),(.69,.40,.41),(.78,.49,.46)],(-.6,.7)))
def cauce():                                                # contorno irregular del centro
    c.move_to(GX+30,GY)
    for k in range(10): y=GY+k*GH/9; c.line_to(GX+18+15*math.sin(k*2.1),y)
    for k in range(9,-1,-1): y=GY+k*GH/9; c.line_to(GX+GW-18+15*math.sin(k*1.7+1),y)
    c.close_path()
def hoja(x,y,l,g,col): c.save(); c.translate(x,y); c.rotate(g); c.move_to(0,0); c.curve_to(l*.3,-l*.24,l*.75,-l*.16,l,0); c.curve_to(l*.75,l*.16,l*.3,l*.24,0,0); rel(col); c.move_to(l*.08,0); c.line_to(l*.85,0); tra(CRE,2.5,.35); c.restore()
def mata(x,y,l,a0,a1,n):
    for k in range(n): hoja(x,y,l*(.8+.2*math.sin(k*2.3)),a0+(a1-a0)*k/(n-1),HOJ if k%2 else HOJ2)
def caracol(x,y,s=1):                                       # mira hacia arriba, como si trepara
    c.save(); c.translate(x,y); c.scale(s,s); c.set_line_cap(1)
    for k in(-1,1): c.move_to(k*6,-62); c.line_to(k*17,-98); tra((.99,.83,.58),7); c.arc(k*17,-98,7,0,7); rel(TIN)
    rr(-19,-78,38,148,19); rel((.99,.83,.58)); c.arc(17,8,43,0,7); rel(NAR); c.arc(17,8,43,0,7); tra(TIN,5)
    c.new_path()
    for k in range(60): a=k*.21; q=35-k*.55; c.line_to(17+q*math.cos(a),8+q*math.sin(a))
    tra(CRE,6); c.restore()
CAR=[(300,645,1.0),(770,1195,1.0),(735,640,.8)]
def rana(num):
    x,y=RX,RY; c.new_path()
    c.move_to(x-215,y+172); c.curve_to(x-190,y+95,x+190,y+95,x+215,y+172); c.curve_to(x+150,y+262,x-150,y+262,x-215,y+172); rel(TER2)
    c.move_to(x-200,y+160); c.curve_to(x-170,y+100,x+170,y+100,x+200,y+160); c.curve_to(x+120,y+190,x-120,y+190,x-200,y+160); rel(TER3)
    V,V2,VO=(.56,.76,.20),(.67,.85,.30),(.36,.55,.14)
    for k in(-1,1):
        ov(x+k*112,y+78,56,64,k*.45); rel(VO); ov(x+k*120,y+136,56,17); rel(V)
        ov(x+k*58,y-122,37,39); rel(V)
    ov(x,y+32,122,122); rel(V); ov(x,y-76,106,68); rel(V2)
    for k in(-1,1):
        ov(x+k*58,y-126,26,28); rel((1,1,1)); ov(x+k*54,y-122,12,17); rel(TIN); ov(x+k*54+4,y-129,4,5); rel((1,1,1)); ov(x+k*76,y-62,13,8); rel((.98,.62,.45))
        c.move_to(x+k*84,y+20); c.curve_to(x+k*122,y+70,x+k*96,y+115,x+k*66,y+132); c.set_line_cap(1); tra(V2,27); ov(x+k*62,y+137,27,12); rel(V2)
    c.move_to(x-44,y-58); c.curve_to(x-20,y-38,x+20,y-38,x+44,y-58); tra(TIN,6)
    ov(x,y+50,74,76); rel(CRE)
    if num is None: c.arc(x,y+50,19,0,7); rel(NAR)
    else: tx(str(num),x,y+88,104,"Anton",NAR,1,0,120,.5)
def base():
    g=C.LinearGradient(0,0,0,700); g.add_color_stop_rgb(0,1,.93,.74); g.add_color_stop_rgb(1,1,.80,.62); c.set_source(g); c.paint()
    c.arc(925,250,95,0,7); rel((1,.985,.90)); 
    poli([(0,420),(190,360),(420,405),(640,370),(860,400),(1080,330),(1080,700),(0,700)]); rel((.96,.66,.52))
    for s in(0,1):                                          # paredes de los lados
        c.save()
        if s: c.translate(W,0); c.scale(-1,1); c.translate(-10,0)
        poli([(-20,520),(40,455),(130,440),(250,430),(250,1480),(-20,1480)]); rel(TER)
        g=np.random.default_rng(3+s)
        for k in range(13): x,y=g.uniform(-20,120),540+k*68; rr(x,y,g.uniform(60,130),g.uniform(20,34),12); rel(TER3 if k%3 else TER2,.8)
        c.restore()
    c.rectangle(0,1372,W,H); rel(POZ)
    for k,(x,y,a) in enumerate(((180,1560,120),(900,1530,90),(560,1650,170),(240,1760,130),(880,1740,140))): ov(x,y,a,9); rel((.16,.42,.48),.8)
def delante():                                              # labio de la cascada, plantas y orilla
    for s in(-1,1):
        x=515+s*400; c.move_to(x-s*130,425); c.curve_to(x-s*40,392,x+s*20,400,x+s*70,432); c.line_to(x+s*50,505); c.curve_to(x,480,x-s*70,500,x-s*130,425); rel(TER2)
    mata(95,492,112,-2.9,.3,8); mata(955,480,118,-3.3,-.1,8); mata(70,1365,210,-1.9,-.25,6); mata(965,1372,200,-2.9,-1.3,6)
    for x,y,a in((90,1392,140),(968,1392,150),(300,1385,70),(760,1388,80)): ov(x,y,a,34); rel(TER2); ov(x,y-10,a*.9,22); rel(TER3)
def capa(f,alfa=False):
    global c; s=C.ImageSurface(C.FORMAT_ARGB32,W,H); v=c; c=C.Context(s); f(); c=v; return s
def fseca():
    base(); c.save(); cauce(); c.clip(); c.set_source_surface(PARED,GX,GY); c.paint()
    for x,y,l in((235,800,70),(640,820,70),(330,1230,85),(820,900,75)): mata(x,y,l,.4,2.7,5)
    c.restore(); [caracol(*q) for q in CAR]
SECA=capa(fseca); DEL=capa(delante)
def espuma(t,a):
    for k in range(13): x=190+k*55; ov(x,1385+5*math.sin(t*3+k*1.9),46+6*math.sin(t*2.3+k),22+4*math.sin(t*3.1+k*.7)); rel((.86,.95,.95),a)
TX=[(0,"MIRA A LA RANA 15 s","Y VERÁS SUBIR LA ROCA","Fija la vista en su barriga"),(3.0,"NO SIGAS EL AGUA","SOLO LA BARRIGA","No apartes la vista"),
    (9.75,"CUANDO SE SEQUE","SIGUE MIRANDO","Ya casi está"),(16.5,"¿ESTÁ SUBIENDO?","TODO ESTÁ QUIETO","Ni la roca ni los caracoles se mueven"),
    (22.5,"PONGO UNA REGLA","NO SUBE NADA","Y el efecto se apaga solo"),(25.5,"ENTONCES, ¿POR QUÉ","LO VES SUBIR?","Es el efecto cascada, descrito en 1834"),
    (31.5,"¿CUÁNTOS SEGUNDOS","TE HA DURADO?","Dilo en comentarios y repite")]
def textos(t):
    i=[k for k,q in enumerate(TX) if t>=q[0]][-1]; t0,a,b,s=TX[i]; u=1 if i==0 else ez((t-t0)/.25)
    c.save(); c.translate(-30*(1-u),0); tx(a,80,258,92,"Anton",TIN,u,0,735); tx(b,80,362,92,"Anton",NAR,u,0,735); c.restore()
    tx(s,80,1482,46,"DM Sans",CRE,u,1,815)
def regla(t):
    u=r(t,22.6,.5)*(1-r(t,25.1,.4))
    if u<=0: return
    x=W+20-(W+20-385)*u; c.save(); rr(x,520,90,228,8); rel((1,.84,.45)); rr(x,520,90,228,8); tra(TIN,5)   # junto al caracol de arriba a la izquierda
    for k in range(9): y=539+k*22; c.move_to(x,y); c.line_to(x+(50 if k%4==0 else 27),y); tra(TIN,4)
    c.restore(); v=r(t,23.2,.4)*(1-r(t,25.1,.3))
    for y in(539,715): c.move_to(215,y); c.line_to(215+(x-215)*v,y); c.set_line_cap(0); c.set_dash([16,10]); tra(CRE,7,v); c.set_dash([])
def porque(t):
    u=r(t,25.6,.45)*(1-r(t,31.0,.4))
    if u<=0: return
    c.save(); c.translate(0,1500*(1-u)); rr(75,455,840,905,34); rel(CRE); rr(75,455,840,905,34); tra(TIN,7)
    tx("Las neuronas que ven…",495,535,46,"DM Sans",TIN,1,1,760,.5)
    gas=r(t,27.7,1.5); gana=r(t,29.4,.4)
    for k,(n,x,col,q) in enumerate((("BAJAR",285,AG[0],1-.72*gas),("SUBIR",705,NAR,1))):
        tx(n,x,630,76,"Anton",col,1,0,300,.5); rr(x-100,670,200,370,26); rel((.90,.82,.72)); h=346*q
        c.save(); rr(x-88,682,176,346,18); c.clip(); c.rectangle(x-88,1028-h,176,h); rel(col); c.restore(); rr(x-100,670,200,370,26); tra(TIN,6)
        s=-1 if k else 1; yy=1028-h/2 if k==0 else 855; e=(1 if k==0 else 1+.18*gana)*(1-.35*gas*(k==0))
        c.save(); c.translate(x,yy); c.scale(e,e*s); poli([(-20,-62),(20,-62),(20,8),(56,8),(0,66),(-56,8),(-20,8)]); rel(CRE); c.restore()
    f=[("Roca quieta: empate",1-r(t,27.5,.2)),("15 s de agua: BAJAR se cansa",r(t,27.6,.2)*(1-r(t,29.3,.15))),("Agua parada: gana SUBIR",r(t,29.4,.2))]
    for s,a in f:
        if a>0: tx(s,495,1150,54,"DM Sans",TIN,a,1,760,.5)
    tx("Por eso lo quieto parece subir",495,1222,44,"DM Sans",NAR,r(t,29.7,.3),1,760,.5)
    tx("Es la explicación más aceptada",495,1310,34,"DM Sans",TIN,.85,0,760,.5); c.restore()
def cuadro(t):
    c.set_source_surface(SECA); c.paint()
    # borde de arriba y de abajo del agua: al parar cae el último trozo; al volver entra el primero
    a=GY-60; z=GY+GH+60; visible=True; al=1
    if t>=PARA: a+=(GH+120)*min(1,(t-PARA)/.5)**1.5; al=1-r(t,PARA+.1,.4)
    if t>=VUELVE: a=GY-60; z=GY-60+(GH+120)*min(1,(t-VUELVE)/.5)**1.5; al=r(t,VUELVE+.3,.3)
    if PARA+.5<=t<VUELVE: visible=False
    if visible and z>a:
        c.save(); 
        for y,sg in((a,1),(z,-1)):                          # borde ondulado, no un corte recto
            if sg>0: c.move_to(0,y)
            for k in range(28) if sg>0 else range(27,-1,-1): c.line_to(k*40,y+26*math.sin(k*1.1)+14*math.sin(k*2.7))
        c.close_path(); c.clip(); cauce(); c.clip(); c.set_source_surface(AGUA,GX,GY-TIL+(VEL*t)%TIL); c.paint(); c.restore(); espuma(t,al)
    num=15 if t<1.5 else (max(1,15-int(t-1.5)) if t<PARA else None)
    if t>=VUELVE+.3: num=15
    rana(num); c.set_source_surface(DEL); c.paint(); regla(t); porque(t); textos(t)
if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
def pix(t): cuadro(t); sf.flush(); return np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(H,W,4)[...,:3].astype(float)
if sys.argv[1]=="--prueba":
    a=pix(17.1); print("fotogramas 17,1-22,5 s distintos del primero:",sum(np.abs(pix(k/F)-a).max()>0 for k in range(514,675)))
    q=pix(24.5)
    print("caracol con la regla frente a antes (interior), dif. máx.:",np.abs(q[550:705,262:350]-a[550:705,262:350]).max())
    l=lambda p:(lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4))(np.array(p))@np.array([.2126,.7152,.0722]); print("luminancia del agua:",[round(float(l(p)),3) for p in AG],"área del agua: %.0f %%"%(100*GW*GH/W/H)); sys.exit()
# ---- audio: 6/8 a 80 en re mixolidio; kalimba, flauta de pan y agua; mientras cae, un tono de Shepard baja sin fin; al secarse, silencio, gotas y todo sube
SR=44100; n=int(D*SR); L=np.zeros(n+SR*3); R=np.zeros(n+SR*3); rg=np.random.default_rng(11); T=np.arange(n)/SR
def suma(x,b,p=0):
    a=int(b*B*SR)
    if 0<=a<len(L): k=min(len(L)-a,len(x)); L[a:a+k]+=x[:k]*(1-p)/2; R[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12); eje=lambda d:np.arange(int(d*SR))/SR
def kal(m,v): x=eje(1.5); f=hz(m); return v*np.minimum(1,x/.002)*(np.exp(-3.4*x)*np.sin(2*np.pi*f*x)+.22*np.exp(-16*x)*np.sin(2*np.pi*f*5.4*x)+.16*np.exp(-5*x)*np.sin(4*np.pi*f*x)+.05*np.exp(-70*x)*rg.standard_normal(len(x)))
def pan(m,d,v):
    x=eje(d); f=hz(m); e=np.minimum(1,x/.07)*np.minimum(1,np.maximum(0,d-x)/.12); vib=.006*np.minimum(1,x/.4)*np.sin(2*np.pi*5*x)/5*f*2*np.pi/2
    s=np.convolve(rg.standard_normal(len(x)),np.ones(9)/9,"same"); return v*e*(np.sin(2*np.pi*f*x+vib)+.18*np.sin(6*np.pi*f*x)+.20*s*(.5+np.exp(-12*x)*2))
def bajo(m,v): x=eje(.95); f=hz(m); return v*np.minimum(1,x/.008)*np.exp(-2.6*x)*(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)+.12*np.sin(6*np.pi*f*x))
def cajon(v,g): x=eje(.22); return v*np.exp(-(15 if g else 34)*x)*(np.sin(2*np.pi*((78 if g else 210)*x+2*(1-np.exp(-40*x))))+(.15 if g else .7)*np.diff(rg.standard_normal(len(x)+1)))
def sheik(v): x=eje(.09); return v*np.sin(np.pi*np.minimum(1,x/.09))**2*np.diff(rg.standard_normal(len(x)+1))
def gota(f,v): x=eje(.3); return v*np.exp(-17*x)*np.sin(2*np.pi*(f*x+f*.5*x*x*4))
def shepard(t0,t1,oct_s,v):                                 # oct_s: octavas por segundo (negativo = baja)
    k0,k1=int(t0*SR),int(t1*SR); x=np.arange(k1-k0)/SR; o=0
    for j in range(7): p=(j+oct_s*x)%7; f=55*2**p; o=o+np.exp(-((p-3)/1.35)**2)*np.sin(2*np.pi*np.cumsum(f)/SR+j)
    o*=v*np.minimum(1,x/.4)*np.minimum(1,(t1-t0-x)/.25); L[k0:k1]+=o*.5; R[k0:k1]+=o*.5
shepard(0,PARA,-.16,.055); shepard(17.2,22.4,.16,.05); shepard(VUELVE,D,-.16,.05)
def agua(a,b,v,p):                                          # rumor de cascada: ruido filtrado
    k=int((b-a)*SR); z=np.fft.rfft(rg.standard_normal(k)); f=np.fft.rfftfreq(k,1/SR); z*=np.exp(-(np.log2(np.maximum(f,20)/700)/1.5)**2); z=np.fft.irfft(z,k); z/=z.std(); x=np.arange(k)/SR
    z*=v*np.minimum(1,x/.15 if a else 1)*np.minimum(1,(b-a-x)/.45); i=int(a*SR); (L if p<0 else R)[i:i+k]+=z
for p in(-1,1): agua(0,17,.030,p); agua(VUELVE,D,.030,p)
AC={"D":((62,66,69,74),38),"C":((60,64,67,72),36),"G":((59,62,67,71),43),"A":((61,64,69,73),45),"Bm":((59,62,66,71),47),"Em":((59,64,67,71),40)}
PRO="D D C G D C G A Bm G A - - - - G A Bm G Em A D A".split()    # un acorde cada 2 pulsos
for i,q in enumerate(PRO):
    b=2*i
    if q=="-" : continue
    ac,ra=AC[q]; lleno=b<22 or b>=34
    for k,o in enumerate((0,1/3,2/3,1,4/3,5/3)):
        if b+o<22 or b>=30: suma(kal(ac[(0,2,3,1,3,2)[k]]+(12 if k in(2,4) else 0),.15 if k%3 else .20),b+o,.35*math.sin(k*2+i))
    suma(bajo(ra,.34),b); suma(bajo(ra+7 if ra<43 else ra,.22),b+1+2/3 if i%2 else b+1)
    if lleno:
        suma(cajon(.34,1),b); suma(cajon(.13,0),b+1); suma(cajon(.16,1),b+1+2/3)
        for k in range(6): suma(sheik(.035 if k%3 else .06),b+k/3,.5)
MEL=[(1,74,.9),(2,78,.66),(2.67,76,.33),(3,74,.9),(4,76,.66),(4.67,72,.33),(5,67,.95),(6,71,.66),(6.67,74,.33),(7,71,.9),(8,69,.66),(8.67,74,.33),(9,78,.9),(10,79,.66),(10.67,76,.33),(11,72,.9),(12,74,.66),(12.67,71,.33),(13,67,.9),(14,69,.66),(14.67,73,.33),(15,76,1.6),(17,78,.66),(17.67,74,.33),(18,79,.66),(18.67,78,.33),(19,74,.9),(20,76,.66),(20.67,73,.33),(21,69,.8),
     (34,78,.66),(34.67,74,.33),(35,71,.9),(36,74,.66),(36.67,71,.33),(37,67,.9),(38,71,.66),(38.67,76,.33),(39,79,.9),(40,76,.66),(40.67,73,.33),(41,69,.9),(42,74,.66),(42.67,78,.33),(43,81,.95),(44,79,.66),(44.67,76,.33),(45,73,.8)]
for b,m_,d in MEL: suma(pan(m_,d*B*.97,.10),b,-.2)
for k in range(11): suma(kal(62+k*2,.10),23+k*.6,.3*math.sin(k))        # roca quieta: escala de tonos que sube muy despacio
for k,(b,f) in enumerate(((22.8,900),(24.1,1150),(25.3,820),(26.9,1250),(28.2,980),(29.3,1100))): suma(gota(f,.16),b,(-.6,.5)[k%2])
suma(cajon(.5,1),30.9); suma(cajon(.3,0),31.0)                         # la regla
for k in range(9): suma(kal(86-k*2,.07),37+k*.22,-.3)                  # BAJAR se cansa
for k in range(6): suma(kal((62,66,69,74,78,81)[k],.13),39.2+k*.11,.3)  # gana SUBIR
m=np.stack([L[:n],R[:n]],1); m*=np.minimum(1,(D-T)/.06)[:,None]; m=np.tanh(1.2*m/np.percentile(abs(m),99.8)); m*=.72/abs(m).max()
wav=os.path.join(tempfile.mkdtemp(),"a.wav"); w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
if sys.argv[1]=="--audio": os.replace(wav,sys.argv[2]); sys.exit()
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",wav,"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-t",f"{D:.3f}","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
for i in range(round(D*F)): cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
ff.stdin.close(); sys.exit(ff.wait())
