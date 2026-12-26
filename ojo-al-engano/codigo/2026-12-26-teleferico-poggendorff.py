# «El teleférico y el hotel»: ilusión de Poggendorff. El cable de entrada y el cable bueno son UNA sola recta
# (misma función Y(x) con desplazamiento 0); los otros dos son paralelos desplazados y acaban en la fachada.
# Uso: python3 2026-12-26-teleferico-poggendorff.py salida.mp4   |   ... --foto t salida.png
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; D=31.0; P=math.pi
XC,YC,M=490,930,1.2                                    # la recta pasa por el centro del hotel; M = pendiente
ANCHO=300; SEP=68                                      # ancho del hotel; separación vertical entre cables
NOCHE=23.6
NAR=(.95,.27,.13); AZUL=(.12,.17,.42); TINTA=(.10,.10,.26); NIEVE=(1,.99,.98); AMA=(1,.80,.33); TEJA=(.45,.12,.25)
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.5): return ez((t-a)/d)
def pop(t,a): u=max(0,min(1,(t-a)/.4)); return 0 if t<=a else 1-math.cos(u*7)*(1-u)**2
def mz(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b))
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rr(x,y,w,h,q):
    c.new_path(); c.arc(x+w-q,y+q,q,-P/2,0); c.arc(x+w-q,y+h-q,q,0,P/2); c.arc(x+q,y+h-q,q,P/2,P); c.arc(x+q,y+q,q,P,1.5*P); c.close_path()
def ancho(s,z,f,b=0): c.select_font_face(f,0,b); c.set_font_size(z); return c.text_extents(s)[4]
def tx(s,x,y,z,f,col,a=1,b=0,mx=800,izq=False):
    while ancho(s,z,f,b)>mx: z-=1
    e=ancho(s,z,f,b); c.move_to(x if izq else x-e/2,y); c.set_source_rgba(*col,a); c.show_text(s)
def disco(x,y,q,col,a=1): c.new_path(); c.arc(x,y,q,0,2*P); c.set_source_rgba(*col,a); c.fill()
def poli(pts,col,a=1):
    c.new_path(); [c.line_to(*p) for p in pts]; c.close_path(); c.set_source_rgba(*col,a); c.fill()
def Y(x,m=M,off=0): return YC-m*(x-XC)+off              # LA recta
def cable(x0,x1,m,off,col,a=1,w=9):
    if a<=0: return
    c.new_path(); c.set_line_cap(0); c.set_line_width(w); c.move_to(x0,Y(x0,m,off)); c.line_to(x1,Y(x1,m,off)); c.set_source_rgba(*col,a); c.stroke()
def cabina(x,m,t):
    y=Y(x,m); b=.05*math.sin(2*P*t*.45)
    c.save(); c.translate(x,y); c.save(); c.rotate(-math.atan(m)); rr(-26,-13,52,20,9); c.set_source_rgb(*TINTA); c.fill(); c.restore()
    c.rotate(b); c.set_source_rgb(*TINTA); c.set_line_width(8); c.move_to(0,0); c.line_to(0,90); c.stroke()
    rr(-34,82,68,16,6); c.fill(); rr(-54,94,108,104,24); c.set_source_rgb(*NAR); c.fill()
    rr(-54,160,108,38,18); c.set_source_rgb(.78,.17,.08); c.fill(); c.rectangle(-54,160,108,14); c.fill()
    for s in (-1,1): rr(s*24-20,108,40,40,8); c.set_source_rgb(.80,.94,1); c.fill()
    # viajero con gorro
    disco(-24,136,11,(.98,.80,.66)); c.new_path(); c.arc(-24,131,12,P,2*P); c.set_source_rgb(*AZUL); c.fill(); disco(-24,117,4,NIEVE)
    disco(24,138,10,(.72,.48,.34)); c.new_path(); c.arc(24,133,11,P,2*P); c.set_source_rgb(*AMA); c.fill()
    c.restore()
VENT=np.random.default_rng(4).random((14,3))
def hotel(an,t,noc,al=1):
    x0,x1=XC-an/2,XC+an/2; top,bot=520,1560
    if al<=.01: return
    c.push_group()
    c.rectangle(x0,top,an,bot-top); c.set_source_rgb(*mz(AZUL,(.33,.16,.42),noc)); c.fill()
    c.save(); c.translate(XC,0); c.scale(an/ANCHO,1)
    for f in range(11):
        for k in range(3):
            x,y=-92+k*92,612+f*84
            if 9<=f: continue
            on=VENT[f,k]+.12*math.sin(t*.5+VENT[f,k]*40)>(.62-.42*noc)
            rr(x-20,y-25,40,50,5); c.set_source_rgb(*(AMA if on else mz((.27,.36,.66),(.22,.10,.32),noc))); c.fill()
            c.rectangle(x-26,y+27,52,8); c.set_source_rgb(*NIEVE); c.fill()
    rr(-105,1382,210,62,10); c.set_source_rgb(*NIEVE); c.fill(); tx("HOTEL EL RECTO",0,1426,38,"Anton",TEJA,1,0,190)
    rr(-42,1466,84,120,40); c.set_source_rgb(*AMA); c.fill()
    c.restore()
    poli([(x0-16*an/ANCHO,top+4),(XC-an*.28,top-82),(XC+an*.28,top-82),(x1+16*an/ANCHO,top+4)],TEJA)
    poli([(x0-16*an/ANCHO,top+4),(XC-an*.28,top-92),(XC+an*.28,top-92),(x1+16*an/ANCHO,top+4),(XC+an*.30,top-52),(XC+an*.12,top-34),(XC-an*.08,top-54),(XC-an*.30,top-36)],NIEVE)
    c.pop_group_to_source(); c.paint_with_alpha(al)
RG=np.random.default_rng(12); COPOS=RG.random((70,4))
def pino(x,y,z,noc):
    c.rectangle(x-6*z,y-12*z,12*z,22*z); c.set_source_rgb(.36,.20,.20); c.fill()
    for i,(w,h) in enumerate(((60,0),(47,38),(33,74))):
        poli([(x-w*z,y-h*z-8*z),(x,y-h*z-76*z),(x+w*z,y-h*z-8*z)],mz((.10,.42,.42),(.09,.25,.36),noc))
        poli([(x-w*.42*z,y-h*z-47*z),(x,y-h*z-78*z),(x+w*.42*z,y-h*z-47*z),(x+w*.1*z,y-h*z-54*z)],NIEVE)
def esquiador(x,y,col,t):
    c.save(); c.translate(x,y); c.rotate(.14+.05*math.sin(5*t)); c.set_line_cap(1)
    c.set_source_rgb(*TINTA); c.set_line_width(7); c.move_to(-46,4); c.line_to(48,4); c.line_to(58,-4); c.stroke()
    c.set_line_width(15); c.move_to(-4,-2); c.line_to(10,-26); c.line_to(-8,-44); c.stroke()
    c.set_source_rgb(*col); c.set_line_width(28); c.move_to(-6,-48); c.line_to(10,-74); c.stroke()
    c.set_line_width(10); c.move_to(8,-68); c.line_to(32,-48); c.stroke(); c.set_source_rgb(*TINTA); c.set_line_width(4); c.move_to(34,-54); c.line_to(-30,-8); c.stroke()
    disco(16,-98,15,(.98,.80,.66)); c.new_path(); c.arc(16,-102,16,P,2*P); c.set_source_rgb(*AMA); c.fill(); c.restore()
def paisaje(t,noc):
    g=C.LinearGradient(0,0,0,1500)
    for s,a,b in ((0,(1,.77,.76),(.37,.29,.62)),(.6,(1,.89,.82),(.72,.46,.69)),(1,(1,.95,.85),(.98,.68,.62))): g.add_color_stop_rgb(s,*mz(a,b,noc))
    c.set_source(g); c.paint()
    m1,m2=mz((.80,.77,.92),(.50,.37,.66),noc),mz((.67,.67,.88),(.38,.29,.58),noc)
    poli([(-50,1600),(-50,1420),(110,1290),(230,1400),(330,1330),(560,1600)],m1); poli([(520,1600),(700,1330),(810,1230),(930,1370),(1010,1310),(1130,1420),(1130,1600)],m1)
    poli([(765,1267),(810,1230),(857,1285),(835,1300),(812,1278),(790,1296)],NIEVE); poli([(62,1329),(110,1290),(158,1334),(132,1342),(110,1322),(88,1344)],NIEVE)
    poli([(-50,1650),(-50,1500),(160,1420),(420,1600)],m2); poli([(600,1620),(880,1440),(1130,1540),(1130,1650)],m2)
def suelo(t,noc):
    sn=mz((.99,.98,1),(.80,.76,.94),noc); so=mz((.86,.88,.97),(.66,.62,.86),noc)
    c.new_path(); c.move_to(0,1560); c.curve_to(250,1470,420,1560,640,1530); c.curve_to(820,1500,950,1490,W,1540); c.line_to(W,H); c.line_to(0,H); c.close_path(); c.set_source_rgb(*sn); c.fill()
    for x,y,z in ((250,1555,.8),(715,1548,1.0),(810,1535,.7),(940,1545,1.15)): pino(x,y,z,noc)
    c.new_path(); c.move_to(0,1650); c.curve_to(300,1600,600,1760,W,1690); c.line_to(W,H); c.line_to(0,H); c.close_path(); c.set_source_rgb(*so); c.fill()
    for a,v,col in ((1.5,190,(.10,.55,.60)),(13,210,TEJA),(25,200,(.10,.55,.60))):
        x=-80+(t-a)*v
        if -80<x<W+80: esquiador(x,1650+.055*x+8*math.sin(x*.012),col,t)
    for x,y,z in ((70,1800,1.5),(1000,1850,1.7),(210,1880,1.1)): pino(x,y,z,noc)
def nieve(t):
    for a,b,v,z in COPOS:
        y=(b*H+t*(35+60*v))%H; x=(a*W+18*math.sin(t*.8+a*20))%W; disco(x,y,2.5+3.5*z,NIEVE,.75)
def numero(n,x,y,q,col,cl=NIEVE):
    if q<.03: return
    c.save(); c.translate(x,y); c.scale(q,q); disco(0,0,30,NIEVE); disco(0,0,26,col); tx(str(n),0,16,42,"Anton",cl); c.restore()
TXT=[(0,4.2,"¿POR QUÉ CABLE SALE?","El teleférico pasa por detrás del hotel"),
 (4.2,7.6,"¿EL 1, EL 2 O EL 3?","Sigue la recta con la mirada"),
 (7.6,10.2,"¡SALE POR EL 2!","Ese cable siempre fue recto"),
 (10.2,14.2,"QUITAMOS EL HOTEL","Una sola recta, de punta a punta"),
 (14.2,16.8,"¿TE PARECÍA EL 3?","Lo normal es que el ojo se vaya más abajo"),
 (16.8,19.2,"LA CAUSA SE DISCUTE","Se cree que ves este ángulo más abierto"),
 (19.2,21.5,"HOTEL ESTRECHO…","…y casi no hay engaño"),
 (21.5,NOCHE,"HOTEL ANCHO…","…y el cable vuelve a «romperse»"),
 (NOCHE,99,"AHORA, DE BAJADA","¿1, 2 o 3? Solución en la descripción")]
def xcab(t):
    if t<5.6: return 125+175*(t/5.6)
    return 300+900*((t-5.6)/5.6)**1.25
def cuadro(t):
    noc=r(t,NOCHE-.5,1.1); fin=t>=NOCHE; m=-M if fin else M
    an=ANCHO
    if 19.2<=t<NOCHE: an=ANCHO-(ANCHO-56)*(r(t,19.3,.9)-r(t,21.6,.9))
    x0,x1=XC-an/2,XC+an/2
    paisaje(t,noc)
    q=1-r(t,NOCHE-.4,.35) if t<NOCHE else r(t,NOCHE,.45)  # los cables se cambian en la transición
    des=(-2*SEP,-SEP,0) if fin else (-SEP,0,SEP); bueno=2 if fin else 1
    gone=r(t,10.3,.7)-r(t,14.1,.6)                       # hotel transparente
    ver=0 if fin else r(t,7.9,.4)-r(t,18.8,.4)           # el cable bueno se pinta de naranja
    cable(-10,x0+2,m,0,TINTA,q)
    if gone>0: cable(x0,x1,m,0,TINTA,1)
    for i,o in enumerate(des): cable(x1-2,W+10,m,o,mz(TINTA,NAR,ver) if i==bueno else TINTA,q*(1-.0*ver))
    if gone>0:                                          # regla de madera: su borde es la recta
        u=ez((t-11.1)/1.0); v=r(t,13.7,.45)
        cable(-10,XC-600+1200*u,m,0,NAR,(u>0)*(1-v),11)
        c.save(); c.translate(XC,YC); c.rotate(-math.atan(M)); c.translate(0,7+(1-r(t,10.9,.7))*700+v*700)
        c.rectangle(-540,0,1080,62); c.set_source_rgba(1,.83,.45,.93); c.fill(); c.set_source_rgb(.50,.28,.10); c.set_line_width(3)
        for i in range(55): c.move_to(-540+i*20,0); c.line_to(-540+i*20,26 if i%5==0 else 14)
        c.stroke(); c.restore()
        for o in (-SEP,SEP): disco(x1,Y(x1,m,o),11,TINTA,gone)
    if t<11.4: cabina(xcab(t),M,t)
    if fin: cabina(90+(t-NOCHE)*30,m,t)
    hotel(an,t,noc,1-.90*gone)
    if gone>0:
        c.set_line_width(5); c.set_dash([18,14]); c.set_source_rgba(*AZUL,.65*gone); c.rectangle(x0,520,an,1000); c.stroke(); c.set_dash([])
    xn=825
    for i,o in enumerate(des):
        a=(.25 if not fin else NOCHE+.5)+i*.12; z=pop(t,a) if fin else (1 if t<NOCHE-.4 else q)
        tapa=not fin and 8.0<t<10.2 and i>=1            # no tapar la cabina
        if tapa: z*=1-r(t,8.0,.3)+r(t,9.9,.3)
        numero(i+1,xn if not fin else 735,Y(xn if not fin else 735,m,o),z,mz(TINTA,NAR,ver) if i==bueno else TINTA)
    if 14.6<t<19.3:                                     # por dónde lo sigue el ojo: recta discontinua hacia el 3
        a=r(t,14.7,.8); s=1-r(t,18.9,.35); xa,ya=x0,Y(x0); xb,yb=x1,Y(x1,M,SEP)
        for w,col in ((13,TINTA),(7,AMA)):
            c.new_path(); c.set_line_cap(1); c.set_dash([4,22]); c.set_line_width(w+3); c.move_to(xa,ya); c.line_to(xa+(xb-xa)*a,ya+(yb-ya)*a); c.set_source_rgba(*col,s); c.stroke()
        c.set_dash([]); b=r(t,16.9,.6)*s
        if b>0:                                         # ángulo agudo entre el cable y la fachada
            th=math.atan(M); c.new_path(); c.move_to(xa,ya); c.arc(xa,ya,120,P/2,P/2+(P/2-th)*b); c.close_path(); c.set_source_rgba(*NAR,.45*s); c.fill_preserve(); c.set_line_width(7); c.set_source_rgba(*NAR,s); c.stroke()
    suelo(t,noc); nieve(t)
    col=mz(TINTA,NIEVE,noc if t>=NOCHE else 0)
    for i,(a,b,l1,l2) in enumerate(TXT):
        if a<=t<b:
            al=1 if a==0 else r(t,a,.22); dx=(1-al)*-30
            tx(l1,78+dx,276,108,"Anton",col,al,0,800,True); tx(l2,80+dx,344,43,"DM Sans",col,al,1,790,True)
# ---- audio original: vibráfono, contrabajo que camina, escobillas y chasquidos (swing, 124 ppm, re dórico)
SR=44100; n=int(D*SR); L=np.zeros(n); Rr=np.zeros(n); rng=np.random.default_rng(26); B=60/124
def suma(x,t,p=0):
    a=int(t*SR); m=min(n-a,len(x))
    if m>0: L[a:a+m]+=x[:m]*(1-p)/2; Rr[a:a+m]+=x[:m]*(1+p)/2
hz=lambda m:440*2**((m-69)/12)
def ej(d): return np.arange(int(d*SR))/SR
def vibra(m,v,d=1.5):
    x=ej(d); f=hz(m); return v*(np.sin(2*P*f*x)*np.exp(-2.6*x)+.32*np.sin(2*P*4*f*x)*np.exp(-9*x)+.08*np.sin(2*P*10*f*x)*np.exp(-30*x))*(1+.28*np.sin(2*P*5.2*x))*np.minimum(1,x/.003)*np.clip((d-x)/.1,0,1)
def bajo(m,v,d=.5):
    x=ej(d); f=hz(m); o=sum(np.sin(2*P*f*k*x*(1+.0003*k*k))*np.exp(-(2.2+1.7*k)*x)/k for k in range(1,7)); return v*o*np.minimum(1,x/.006)*np.clip((d-x)/.05,0,1)
def ruido(k): z=rng.standard_normal(k+1); return np.diff(z)
def escob(v,d): x=ej(d); z=ruido(len(x)); return v*z*np.sin(P*np.minimum(1,x/d))**1.5
def plato(v,d=.28): x=ej(d); return v*(ruido(len(x))*.5+sum(np.sin(2*P*q*x) for q in (5230,6870,8410))*.18)*np.exp(-13*x)
def chasq(v): x=ej(.09); return v*(np.sin(2*P*2100*x)+.6*ruido(len(x))+.5*np.sin(2*P*1350*x))*np.exp(-75*x)
SW=2/3
# (raíz y línea de bajo por compás, acorde de vibráfono)
BA=[(38,41,45,48),(50,48,45,41),(43,47,50,52),(43,41,40,39),(38,41,45,47),(46,45,43,41),(40,43,46,44),(45,43,41,40)]
AC=[(65,69,72,76),(65,69,72,76),(65,69,71,76),(65,69,71,76),(65,69,72,76),(65,68,70,74),(67,70,74,77),(67,73,77,82)]
ME=[[(0,81),(SW,84),(1,81),(2+SW,79),(3,77)],[(SW,74),(1+SW,77),(2,79)],[(0,83),(SW,86),(1,83),(2+SW,81),(3,79)],[(1,76),(1+SW,77),(2+SW,71)],
    [(0,81),(SW,84),(1,86),(2,89),(3,88)],[(0,86),(SW,82),(1+SW,80),(2+SW,77)],[(0,79),(1,82),(1+SW,81),(2+SW,79)],[(0,76),(SW,73),(1+SW,70),(3,69)]]
for b in range(15):
    t0=b*4*B; k=b%8; calma=8.5<t0+1<9.6 or 14<=t0<18
    for q in range(4): suma(bajo(BA[k][q],.62,B*1.02),t0+q*B,-.05)
    for q in (1,3): suma(chasq(.30),t0+q*B,.35)
    for q in range(4):
        suma(plato(.13 if q%2 else .10),t0+q*B,-.4)
        if q%2: suma(plato(.07),t0+(q+SW)*B,-.4)
        suma(escob(.10,B*.9),t0+q*B,.2)
    for q in (SW,2+SW) if b%2 else (1+SW,):
        for i,m in enumerate(AC[k]): suma(vibra(m-12,.085,.7),t0+q*B+i*.004,.3)
    if b>0 and not calma:
        for q,m in ME[k]: suma(vibra(m,.27),t0+q*B,-.15)
t0=60*B
for i,m in enumerate((38,57,65,72,76,81,88)): suma(vibra(m,.24,1.9) if i else bajo(m,.9,1.6),t0+i*.035,.1)
suma(plato(.35,1.2),t0)
def viento(v,d,f0,f1):
    x=ej(d); z=rng.standard_normal(len(x)); k=np.convolve(z,np.ones(40)/40,"same"); return v*k*np.sin(P*x/d)**2*(1+.4*np.sin(2*P*(f0+(f1-f0)*x/d)*x))
def clac(v): x=ej(.07); return v*(np.sin(2*P*310*x)+.5*np.sin(2*P*820*x))*np.exp(-60*x)
suma(viento(1.1,2.3,3,7),5.5); suma(viento(.9,1.2,2,5),10.2); suma(viento(.8,.9,4,2),19.3); suma(viento(.8,.9,2,4),21.6)
for a in (1.2,2.7,4.2,5.2,7.7,8.5,25.2,26.7,28.2): suma(clac(.28),a,-.3 if a<6 or a>20 else .4); suma(clac(.2),a+.09,-.3 if a<6 or a>20 else .4)
for i,m in enumerate((81,86,89,93)): suma(vibra(m,.2,1.2),7.95+i*.07,.3)
m_=np.stack([L,Rr],1); m_*=np.minimum(1,(D-np.arange(n)/SR)/.35)[:,None]; m_=np.tanh(1.2*m_/abs(m_).max()); m_=m_/abs(m_).max()*.82
if __name__=="__main__":
    if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
    wav=os.path.join(tempfile.mkdtemp(),"a.wav")
    w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m_*32767).astype("<i2").tobytes());w.close()
    ff=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {F} -i - -i {wav} -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -t {D} -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    for i in range(round(D*F)):
        cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
    ff.stdin.close(); sys.exit(ff.wait())
