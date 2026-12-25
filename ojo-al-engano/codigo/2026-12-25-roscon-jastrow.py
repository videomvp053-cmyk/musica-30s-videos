# «El trozo de roscón»: ilusión de Jastrow. Los dos trozos son la MISMA imagen (PIEZA) estampada dos veces,
# sin girar ni escalar. Dos ratones, Tito y Lola, se los disputan; al final 5 trozos cierran un roscón (5 x 72 = 360).
# Uso: python3 2026-12-25-roscon-jastrow.py salida.mp4   |   ... --foto t salida.png
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; D=31.0; P=math.pi
R0,R1,AN=510,280,math.radians(72)                      # radio largo, radio corto, ángulo del trozo
CX,TY=485,775; XA,XB=CX-45,CX+45; YA,YB=502+R0,784+R0                     # centro de los arcos: trozo de arriba y de abajo
MENTA=(.74,.90,.86); MENTA2=(.68,.86,.82); CIR=(.27,.09,.17); NAR=(.95,.27,.13); ORO=(.96,.76,.30); CR=(1,.975,.92); AZ=(.05,.45,.55)
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.5): return ez((t-a)/d)
def pop(t,a): u=max(0,min(1,(t-a)/.4)); return 0 if t<=a else 1-math.cos(u*7)*(1-u)**2
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rr(x,y,w,h,q):
    c.new_path(); c.arc(x+w-q,y+q,q,-P/2,0); c.arc(x+w-q,y+h-q,q,0,P/2); c.arc(x+q,y+h-q,q,P/2,P); c.arc(x+q,y+q,q,P,1.5*P); c.close_path()
def ancho(s,z,f,b=0): c.select_font_face(f,0,b); c.set_font_size(z); return c.text_extents(s)[4]
def tx(s,x,y,z,f,col,a=1,b=0,mx=800):
    while ancho(s,z,f,b)>mx: z-=1
    e=ancho(s,z,f,b); c.move_to(x-e/2,y); c.set_source_rgba(*col,a); c.show_text(s)
def ell(k,x,y,a,b,rot=0):
    k.save(); k.translate(x,y); k.rotate(rot); k.scale(a,b); k.new_path(); k.arc(0,0,1,0,2*P); k.restore()
def sector(k,g=0):
    k.new_path(); k.arc(0,0,R0+g,-P/2-AN/2,-P/2+AN/2); k.arc_negative(0,0,R1-g,-P/2+AN/2,-P/2-AN/2); k.close_path()
# ---- la pieza única: masa, brillo, fruta escarchada y azúcar
PW,PH,OX,OY=640,560,320,530
PIEZA=C.ImageSurface(C.FORMAT_ARGB32,PW,PH); k=C.Context(PIEZA); k.translate(OX,OY); sector(k); k.clip()
g=C.RadialGradient(0,0,R1,0,0,R0)
for s,col in ((0,(.62,.32,.10)),(.10,(.78,.46,.16)),(.35,(.93,.66,.29)),(.55,(.97,.74,.37)),(.8,(.88,.57,.22)),(1,(.62,.32,.10))): g.add_color_stop_rgb(s,*col)
k.set_source(g); k.paint(); rg=np.random.default_rng(6)
def pol(q,a): return q*math.cos(-P/2+a),q*math.sin(-P/2+a)
for _ in range(60):
    x,y=pol(rg.uniform(R1+20,R0-20),rg.uniform(-AN/2,AN/2)); ell(k,x,y,rg.uniform(10,34),rg.uniform(4,9),math.atan2(y,x)+P/2); k.set_source_rgba(.60,.30,.08,.10); k.fill()
FR=[(-.50,395,'r',.3),(-.27,430,'v',1.2),(-.06,372,'n',0),(.17,425,'r',-.4),(.36,365,'v',.7),(.52,430,'n',.2)]
COL={'r':(.85,.10,.16),'v':(.25,.58,.22),'n':(.98,.55,.10)}
for a,q,co,ro in FR:
    x,y=pol(q,a); an=a+ro; b=COL[co]
    ell(k,x+3,y+7,44,21,an); k.set_source_rgba(.35,.14,.03,.35); k.fill()
    ell(k,x,y,44,21,an); k.set_source_rgb(*b); k.fill(); ell(k,x,y,33,12,an); k.set_source_rgba(1,.9,.7,.25); k.fill()
    ell(k,x-8,y-6,15,4,an); k.set_source_rgba(1,1,1,.7); k.fill()
for _ in range(150):
    a=rg.uniform(-AN/2+.03,AN/2-.03); q=rg.normal(400,42)
    if any(abs(q-fq)<34 and abs(a-fa)*q<52 for fa,fq,_,_ in FR): continue
    x,y=pol(q,a); s=rg.uniform(3,7); k.save(); k.translate(x,y); k.rotate(rg.uniform(0,3)); k.rectangle(-s,-s*.8,2*s,1.6*s); k.set_source_rgba(1,1,.97,.95); k.fill(); k.restore()
sector(k); k.set_source_rgb(.45,.20,.06); k.set_line_width(10); k.stroke()        # borde por dentro del recorte
PIEZA.flush()
def pieza(x,yc,al=1,som=8):                            # estampado en píxeles enteros: siempre idéntico
    x,yc=round(x),round(yc)
    if som:
        c.save(); c.translate(x+som*.4,yc+som); sector(c); c.set_source_rgba(.35,.18,.02,.30); c.fill(); c.restore()
    c.set_source_surface(PIEZA,x-OX,yc-OY); c.paint_with_alpha(al)
def contorno(x,yc,col,a,w=7):
    c.save(); c.translate(x,yc); sector(c,3); c.set_source_rgba(*col,a); c.set_line_width(w); c.set_dash([26,14]); c.set_line_cap(1); c.stroke(); c.restore()
def bandera(x,yc,ang,col,l,z=1):
    if z<.03: return
    px,py=pol(395,ang); c.save(); c.translate(px+x,py+yc); c.scale(z,z); px=py=0
    c.set_line_cap(1); c.set_source_rgb(*CR); c.set_line_width(8); c.move_to(px,py); c.line_to(px,py-105); c.stroke()
    c.new_path(); c.move_to(px,py-108); c.line_to(px+86,py-80); c.line_to(px,py-50); c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*CR); c.set_line_width(4); c.stroke()
    tx(l,px+25,py-66,38,"Anton",CR); c.restore()
def bandeja():
    for d,col in ((12,(.50,.70,.66)),(0,(.98,.94,.84))):
        c.new_path()
        for i in range(36): a=i*P/18; c.new_sub_path(); c.arc(CX+392*math.cos(a),TY+d+392*math.sin(a),34,0,2*P)
        c.new_sub_path(); c.arc(CX,TY+d,395,0,2*P); c.set_source_rgb(*col); c.set_fill_rule(C.FILL_RULE_WINDING); c.fill()
    for i in range(36):
        a=i*P/18; ell(c,CX+396*math.cos(a),TY+396*math.sin(a),8,8); c.set_source_rgb(*MENTA2); c.fill()
    c.new_path(); c.arc(CX,TY,368,0,2*P); c.set_source_rgb(*ORO); c.fill_preserve(); c.set_source_rgb(.86,.62,.18); c.set_line_width(5); c.stroke()
# ---- ratones
def raton(x,y,pel,bufa,mira,t,habla,triste,corona,fase):
    y+=6*math.sin(2*P*(t+fase))*(1 if habla else .35); osc=tuple(v*.72 for v in pel); ros=(.98,.70,.70)
    c.save(); c.translate(x,y)
    ell(c,0,190,118,130); c.set_source_rgb(*pel); c.fill()
    for s in (-1,1):
        ell(c,s*92,-72,62,64); c.set_source_rgb(*pel); c.fill(); ell(c,s*92,-68,41,44); c.set_source_rgb(*ros); c.fill()
    ell(c,0,10,112,102); c.set_source_rgb(*pel); c.fill()
    ell(c,0,52,66,46); c.set_source_rgb(*CR); c.fill()
    par=abs((t*.31+fase)%1-.5)<.02
    for s in (-1,1):
        if par: c.new_path(); c.arc(s*42,0,17,.2,P-.2); c.set_source_rgb(*CIR); c.set_line_width(6); c.stroke(); continue
        ell(c,s*42,-6,25,29); c.set_source_rgb(1,1,1); c.fill()
        dx,dy=mira[0]-(x+s*42),mira[1]-y; m=math.hypot(dx,dy)+1; ell(c,s*42+dx/m*10,-6+dy/m*13,13,15); c.set_source_rgb(*CIR); c.fill()
        c.set_line_width(7); c.set_line_cap(1); c.set_source_rgb(*osc); q=9*triste; c.move_to(s*22,-48-q); c.line_to(s*60,-48+q); c.stroke()
        for j in (-1,0,1): c.set_line_width(3); c.move_to(s*58,50+j*7); c.line_to(s*128,46+j*17); c.stroke()
    ell(c,0,32,15,11); c.set_source_rgb(*NAR if bufa is AZ else ros); c.fill()
    if habla: ell(c,0,66,17,6+10*abs(math.sin(t*13))); c.set_source_rgb(.55,.10,.18); c.fill()
    else:
        c.new_path(); c.set_source_rgb(*CIR); c.set_line_width(6)
        if triste: c.arc(0,78,17,P+.4,2*P-.4)
        else: c.arc(0,54,19,.3,P-.3)
        c.stroke()
    rr(-92,102,184,44,22); c.set_source_rgb(*bufa); c.fill(); rr(38,118,42,92,14); c.fill()
    if corona:
        c.new_path(); c.move_to(-62,-78)
        for i in range(5): c.line_to(-70+i*35,-150); (c.line_to(-70+i*35+17.5,-112) if i<4 else 0)
        c.line_to(62,-78); c.close_path(); c.set_source_rgb(*ORO); c.fill_preserve(); c.set_source_rgb(.80,.55,.12); c.set_line_width(5); c.set_line_join(1); c.stroke()
        for i in range(5): ell(c,-70+i*35,-150,8,8); c.set_source_rgb(*(NAR if i%2 else AZ)); c.fill()
    c.restore()
def globo(t,a,b,s,lado):
    q=pop(t,a)*(1-r(t,b-.2,.2))
    if q<.03: return
    w=ancho(s,42,"DM Sans",1)+64; x=max(75,min(900-w,(235 if lado<0 else 735)-w/2)); px=235 if lado<0 else 735
    c.save(); c.translate(px,1190); c.scale(q,q); c.translate(-px,-1190)
    for d,col in ((7,(.45,.66,.62)),(0,CR)):
        rr(x,1086+d,w,84,38); c.set_source_rgb(*col); c.fill(); c.new_path(); c.move_to(px-22,1160+d); c.line_to(px+22,1160+d); c.line_to(px+(4 if lado<0 else -4),1196+d); c.close_path(); c.fill()
    tx(s,x+w/2,1143,42,"DM Sans",CIR,1,1); c.restore()
TXT=[(0,4.5,"¿QUÉ TROZO ES MÁS GRANDE?","Elige rápido: ¿arriba o abajo?"),
 (4.5,7.5,"VALE, LOS CAMBIAMOS","Fíjate en las banderitas"),
 (7.5,11.5,"¿AHORA CRECE EL OTRO?","Nadie ha cortado ni una miga"),
 (11.5,16,"UNO ENCIMA DEL OTRO","Encajan justo: son idénticos"),
 (16,19,"¿POR QUÉ ENGAÑA?","Un borde corto queda junto a uno largo"),
 (19,22,"¿POR QUÉ ENGAÑA?","Se cree que comparas esos dos bordes"),
 (22,26.5,"5 TROZOS IGUALES…","…y sale un roscón redondo"),
 (26.5,99,"TRUCO PARA REYES","Pon tu trozo arriba: parecerá más pequeño")]
GL=[(1.0,4.2,"¡Me pido el de abajo!",-1),(4.7,7.2,"Pues te lo cambio…",1),(7.7,9.6,"¡Eh! ¡Ha encogido!",-1),(9.7,11.3,"Ji, ji, ji…",1),
 (13.7,15.8,"¡Son iguales!",-1),(23.9,26.3,"¡Queremos todos!",1),(27.2,29.0,"¡Ya no me engañas!",-1),(29.0,31.2,"¿Y tú, cuál elegiste?",1)]
def cuadro(t):
    c.set_source_rgb(*MENTA); c.paint(); c.set_source_rgb(*MENTA2)
    for i in range(9):                                 # papel pintado de rombos suaves
        for j in range(14):
            x,y=i*135+(j%2)*67,j*118+20; c.new_path(); c.move_to(x,y-15); c.line_to(x+11,y); c.line_to(x,y+15); c.line_to(x-11,y); c.close_path(); c.fill()
    # posiciones: T empieza abajo, L arriba
    s=r(t,5.3,1.5); yT,yL=YB+(YA-YB)*s,YA+(YB-YA)*s; dx=70*math.sin(P*s); xT,xL=XB+(XA-XB)*s-dx,XA+(XB-XA)*s+dx
    bandeja(); mira=(CX,900)
    if t<22 or t>=27.2:
        if t>=27.2: s=0; yT,yL,xT,xL=YB,YA,XB,XA
        u=r(t,11.9,1.2)-r(t,14.9,.9); yl=yL+(YA-YB)*u; xl=xL+(XA-XB)*u
        if t<22: pieza(xT,yT)
        pieza(xl,yl,1-.35*math.sin(P*u) if u<1 else 1,8 if u<.98 else 0)
        if t>=27.2: pieza(xT,yT)
        if 11.6<t<16: contorno(XA,YA,CIR,r(t,11.6,.3)*(1-r(t,15.6,.3)))
        if 16<=t<22:
            for xc,yc,q,a in ((XA,YA,R1+7,16.3),(XB,YB,R0-7,17.3)):
                e=r(t,a,.7)
                if e>0:
                    c.set_line_cap(1)
                    for w,col in ((26,CR),(16,NAR if q<R0-50 else AZ)):
                        c.new_path(); c.arc(xc,yc,q,-P/2-AN/2*e*.97,-P/2+AN/2*e*.97); c.set_source_rgb(*col); c.set_line_width(w); c.stroke()
            for s_,xx,yy,a,col in (("CORTO",XA,YA-R1-34,16.5,NAR),("LARGO",XB,YB-R0+82,17.5,AZ)):
                q=pop(t,a)
                if q>.03: c.save(); c.translate(xx,yy); c.scale(q,q); rr(-88,-31,176,62,31); c.set_source_rgb(*CR); c.fill(); tx(s_,0,18,48,"Anton",col); c.restore()
        else: q=pop(t,27.2) if t>27 else 1; bandera(xT,yT,-.36,NAR,"T",q); bandera(xl,yl,.24,AZ,"L",q); mira=(CX,(yT if t<11.5 or t>27 else yl)-R0+100)
    else:                                              # roscón: las 5 copias a la misma escala
        e=r(t,22,.9)-r(t,26.3,.9); z=1-.29*e; yc0=TY
        for i in range(5):
            b=r(t,22.5+i*.28,.5) if i else 1
            b*=1-r(t,26.2,.35) if i else 1
            if b<=0: continue
            yc=YA+(yc0-YA)*e; ang=i*AN; fu=(1-b)*260
            c.save(); c.translate(XA+(CX-XA)*e,yc); c.scale(z,z); c.rotate(ang); c.translate(0,-fu)
            c.set_source_surface(PIEZA,-OX,-OY); c.paint_with_alpha(b); c.restore()
        b=1-r(t,22,.5) if t<24 else r(t,26.6,.6)       # segundo trozo: sale y vuelve
        if b>0: pieza(XB,YB,b,0)
        q=pop(t,24.1)*(1-r(t,26.2,.3))
        if q>.03: c.save(); c.translate(CX,TY); c.scale(q,q); tx("5 × 72°",0,8,66,"Anton",CIR); tx("= 360°",0,76,66,"Anton",NAR); c.restore()
    hab=[l for a,b,_,l in GL if a<t<b-.3]
    raton(235,1330,(.66,.62,.70),NAR,mira,t,-1 in hab,1 if 7.5<t<11.5 else 0,True,0)
    raton(735,1330,(.86,.64,.44),AZ,mira,t,1 in hab,0,False,.25)
    c.set_source_rgb(*NAR); c.rectangle(0,1490,W,430); c.fill()   # mantel con puntilla
    c.set_source_rgb(.88,.22,.10)
    for j in range(4):
        for i in range(10):
            x,y=i*120+(j%2)*60,1610+j*88
            for h in range(8): a=h*P/4; c.new_path(); ell(c,x+17*math.cos(a),y+17*math.sin(a),12,5,a); c.fill()
    c.set_source_rgb(*CR); c.rectangle(0,1490,W,26); c.fill()
    for i in range(19): c.new_path(); c.arc(i*60,1514,30,0,P); c.fill()
    c.set_source_rgb(*NAR)
    for i in range(19): ell(c,i*60,1520,7,7); c.fill()
    for x,pel in ((175,(.66,.62,.70)),(295,(.66,.62,.70)),(675,(.86,.64,.44)),(795,(.86,.64,.44))):
        ell(c,x,1492,31,22); c.set_source_rgb(*pel); c.fill()
    for a,b,s1,s2,l in GL_: globo(t,a,b,s1,l)
    for i,(a,b,l1,l2) in enumerate(TXT):
        if a<=t<b:
            al=1 if a==0 or a==19 else r(t,a,.25); tx(l1,CX,276,104,"Anton",CIR,al,0,815); tx(l2,CX,342,45,"DM Sans",CIR,1 if a==0 else r(t,a,.25),1,800)
GL_=[(a,b,s,None,l) for a,b,s,l in GL]
# ---- audio original: zambomba, pandereta, guitarra rasgueada y flautín (2/4, 120 ppm)
SR=44100; n=int(D*SR); L=np.zeros(n); Rr=np.zeros(n); rng=np.random.default_rng(25)
def suma(x,t,p=0):
    a=int(t*SR); m=min(n-a,len(x))
    if m>0: L[a:a+m]+=x[:m]*(1-p)/2; Rr[a:a+m]+=x[:m]*(1+p)/2
hz=lambda m:440*2**((m-69)/12)
def ej(d): return np.arange(int(d*SR))/SR
def zamb(v,f0,f1,d=.34):
    x=ej(d); f=f0+(f1-f0)*x/d; ph=2*P*np.cumsum(f)/SR; o=np.sin(ph)+.6*np.sin(2*ph)+.4*np.sin(3*ph)+.25*np.sin(5*ph); return v*o*(1+.5*np.sin(2*P*34*x))*np.sin(P*np.minimum(1,x/d))**.7
def pand(v,d=.11):
    x=ej(d); z=np.diff(rng.standard_normal(len(x)+1)); o=.5*z+sum(np.sin(2*P*f*x+f) for f in (6100,7450,8900,10300))*.4; return v*o*np.exp(-38*x)
def cuerda(m,v,d=1.0):                                 # Karplus-Strong por bloques
    N=int(SR/hz(m)); b=rng.uniform(-1,1,N); b=(b+np.roll(b,1))/2; o=[]
    for _ in range(int(d*SR/N)+1): o.append(b); b=.994*(b+np.roll(b,1))/2
    x=np.concatenate(o)[:int(d*SR)]; return v*x*np.clip((d-ej(d)[:len(x)])/.08,0,1)
def flauta(m,v,d):
    x=ej(d); f=hz(m); ph=2*P*(f*x+.10*np.sin(2*P*5.5*x)*np.minimum(1,x/.2)); o=np.sin(ph)+.18*np.sin(2*ph)+.06*np.sin(3*ph)+.03*rng.standard_normal(len(x)); return v*o*np.minimum(1,x/.025)*np.clip((d-x)/.05,0,1)
G,Cc,Dd,Em,Am,Bm=(43,(55,59,62,67)),(48,(55,60,64,67)),(50,(57,62,66,69)),(52,(55,59,64,67)),(45,(57,60,64,69)),(47,(54,59,62,66))
AC=[G,Bm,Cc,G,Am,Dd,Em,Dd]
ME=[[(0,79,.5),(.5,83,.25),(.75,81,.25)],[(0,78,.5),(.5,74,.5)],[(0,76,.25),(.25,79,.25),(.5,84,.5)],[(0,83,.75),(.75,79,.25)],
    [(0,81,.25),(.25,84,.25),(.5,83,.25),(.75,81,.25)],[(0,78,.25),(.25,81,.25),(.5,74,.5)],[(0,76,.5),(.5,79,.25),(.75,83,.25)],[(0,81,.5),(.5,78,.5)]]
for b in range(31):
    t=float(b); ra,ac=AC[b%8] if b<30 else G; calma=12<=b<15 or 16<=b<20
    if b==30:
        for i,m in enumerate((43,55,59,62,67,71)): suma(cuerda(m,.5,1),t+i*.03,.1)
        suma(flauta(79,.2,.7),t,.2); suma(pand(.4,.3),t); break
    suma(cuerda(ra,.75,.9),t,-.1)
    for q in ((.5,) if calma else (.25,.5,.75)):
        for i,m in enumerate(ac if q!=.25 else ac[::-1]): suma(cuerda(m,.24,.5),t+q+i*.012,-.45)
    if not calma:
        suma(zamb(.17,72,98),t); suma(zamb(.12,98,76,.2),t+.5)
        for q in range(4): suma(pand((.30,.12,.24,.14)[q]),t+q*.25,.5)
        for q,m,d in ME[b%8]: suma(flauta(m,.32,d*.93),t+q,.2)
    else: suma(pand(.2),t+.5,.5)
def campa(v,m,d=1.3): x=ej(d); f=hz(m); return v*np.exp(-4*x)*(np.sin(2*P*f*x)+.4*np.sin(2*P*2.76*f*x)*np.exp(-6*x))
def soplo(v,d): x=ej(d); z=np.convolve(rng.standard_normal(len(x)),np.ones(12)/12,"same"); return v*z*np.sin(P*x/d)**2
def plop(v,f=420): x=ej(.12); return v*np.sin(2*P*(f*x+900*x*x))*np.exp(-26*x)
for a,_,_,l in GL: suma(plop(.45,380 if l<0 else 560),a,l*.4)
suma(soplo(.9,1.5),5.3); suma(soplo(.8,1.2),11.9); suma(soplo(.7,.9),14.9)
for i,m in enumerate((79,83,86)): suma(campa(.32,m),13.05+i*.07,.1)
suma(campa(.3,74),16.4,-.2); suma(campa(.3,86),17.4,.2)
for i in range(1,5): suma(campa(.26,(74,76,79,83)[i-1],.7),22.9+i*.28)
m=np.stack([L,Rr],1); m*=np.minimum(1,(D-np.arange(n)/SR)/.4)[:,None]; m=np.tanh(1.1*m/abs(m).max()); m=m/abs(m).max()*.8
if __name__=="__main__":
    if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
    wav=os.path.join(tempfile.mkdtemp(),"a.wav")
    w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
    ff=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {F} -i - -i {wav} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -t {D} -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    for i in range(round(D*F)):
        cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
    ff.stdin.close(); sys.exit(ff.wait())
