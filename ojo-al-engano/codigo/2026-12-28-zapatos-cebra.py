# «¿Caminan o patinan?»: ilusión de los pasos (Anstis) en un paso de cebra visto desde arriba.
# Los dos zapatos comparten UNA sola posición y avanzan siempre a 96 px por pulso; solo cambia lo que tienen debajo.
# Uso: python3 2026-12-28-zapatos-cebra.py salida.mp4 | --foto t salida.png | --prueba
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; B=60/108; BAR=4*B; D=13*BAR           # 28,9 s
P=192; CX=490; CY=888; SEP=170; LZ=P; AZ=122; LO=P*1.5; AO=168; PASO=3*P   # zapato = 1 periodo de rayas; oruga = 1,5
NAR=(.95,.27,.13); AMA=(1,.90,.16); AZU=(.06,.09,.36); LIMA=(.86,.95,.30); NEG=(.115,.12,.135); BLA=(.95,.95,.93); MED=(.50,.50,.50)
ASF=(.335,.345,.375); TIN=(.08,.08,.10); PLACA=(.05,.20,.50)
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.4): return ez((t-a)/d)
def avance(t):                                            # recorrido común a todo lo que se mueve
    b=t/B
    if b<28: return P/2*b
    if b<36: k=0 if b<32 else 1; return P/2*(28+k+min(1,b-28-4*k))     # dos congelados para la explicación
    return P/2*(b-36)
def cosas(t):                                             # (tipo, y del centro)
    s=avance(t)
    if t<36*B: return [("z",CY+PASO*k-s) for k in range(-1,9)]
    return [("o",696-s),("o",1272-s),("o",1848-s),("z",2424-s),("z",3000-s)]
def rayas(t):                                             # 1 = paso de cebra, 0 = gris liso
    b=t/B
    if b<30: return 1-r(b,12.3,2.4)+r(b,23.4,.8)
    if b<40: return 1
    return 1-r(b,43.4,1.4)+r(b,47.6,.8)
rg=np.random.default_rng(5); GRA=[(rg.uniform(0,W),rg.uniform(0,H),rg.uniform(1.5,4),rg.choice([-.045,.05])) for _ in range(1500)]
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def caja(x,y,w,h,q): c.new_sub_path(); c.arc(x+w-q,y+q,q,-1.5708,0); c.arc(x+w-q,y+h-q,q,0,1.5708); c.arc(x+q,y+h-q,q,1.5708,3.1416); c.arc(x+q,y+q,q,3.1416,4.7124); c.close_path()
def rel(col,a=1): c.set_source_rgba(*col,a); c.fill()
def tx(s,y,z,f,col,a=1,b=0,x=CX,mx=760):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=1; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s)
def coche(x,y,g,col,techo):                               # morro asomando, parado ante el paso
    c.save(); c.translate(x,y); c.scale(g,1)
    caja(-318,-142,330,300,46); rel((0,0,0),.28)
    for yy in(-158,118): caja(-120,yy,86,40,12); rel((.07,.07,.08))
    caja(-330,-150,330,300,52); rel(col)
    c.move_to(-170,-118); c.line_to(-102,-128); c.curve_to(-84,-60,-84,60,-102,128); c.line_to(-170,118); c.close_path(); rel((.13,.19,.25))
    caja(-340,-112,178,224,20); rel(techo)
    c.set_source_rgba(0,0,0,.13); c.set_line_width(5)
    for yy in(-70,70): c.move_to(-82,yy); c.line_to(-16,yy*.86); c.stroke()
    for yy in(-122,84): caja(-24,yy,22,40,9); rel((1,.96,.76))
    c.restore()
def suelo(t):
    c.set_source_rgb(*ASF); c.paint()
    for x,y,q,l in GRA: c.rectangle(x,y,q,q); rel(tuple(v+l for v in ASF))
    c.rectangle(160,0,8,H); c.rectangle(812,0,8,H); rel((.86,.86,.84),.55)
    k=rayas(t); mix=lambda a: tuple(m+(v-m)*k for v,m in zip(a,MED))
    c.rectangle(190,0,600,H); rel(mix(NEG))
    y0=(CY-LZ/2)-P/4-5*P                                  # en t=0 la puntera está en el centro de una raya blanca
    for j in range(13): c.rectangle(190,y0+j*P,600,P/2); rel(mix(BLA))
    coche(128,760,1,(.78,.16,.17),(.70,.12,.14)); coche(852,1085,-1,(.20,.58,.55),(.16,.50,.48))
    c.arc(985,640,62,0,7); rel((.25,.26,.28)); c.set_source_rgb(.42,.43,.46); c.set_line_width(5)
    for q in(62,44): c.arc(985,640,q,0,7); c.stroke()
    for dx in(-22,0,22): c.move_to(985+dx,612); c.line_to(985+dx,668); c.stroke()
def zapato(x,y,col,g):                                    # contorno de un solo color: el dibujo interior apenas contrasta
    osc=tuple(v*.86 for v in col) if col is AMA else tuple(min(1,v+.05) for v in col)
    caja(x-AZ/2,y-LZ/2,AZ,LZ,26); rel(col)
    c.set_source_rgb(*osc); c.set_line_width(6)
    caja(x-37,y+4,74,74,30); c.stroke()
    for k in range(3): c.move_to(x-24,y-20-k*17); c.line_to(x+24,y-20-k*17); c.stroke()
    c.arc(x,y-34,47,math.pi*1.12,math.pi*1.88); c.stroke()
def oruga(y):
    osc=tuple(v*.87 for v in LIMA)
    caja(CX-AO/2,y-LO/2,AO,LO,34); rel(LIMA); c.set_source_rgb(*osc); c.set_line_width(6)
    for k in range(1,5): yy=y-LO/2+60+k*46; c.move_to(CX-AO/2+8,yy-8); c.curve_to(CX-40,yy+9,CX+40,yy+9,CX+AO/2-8,yy-8); c.stroke()
    for x in(-34,34):
        c.arc(CX+x,y-LO/2+44,17,0,7); rel((1,1,1)); c.arc(CX+x,y-LO/2+39,8,0,7); rel(TIN)
    c.set_source_rgb(*TIN); c.set_line_width(5); c.arc(CX,y-LO/2+66,15,.35,2.8); c.stroke()
def camion(t):                                            # cruza la calle y se lleva los zapatos
    u=(t/B-35)/2
    if not 0<u<1: return
    x=-1900+2980*u; c.rectangle(x-40,0,1980,H); rel((0,0,0),.25); c.rectangle(x,0,1900,H); rel(NAR)
    for k in range(1,10): c.rectangle(x+k*190,0,9,H); rel((.86,.22,.09))
    c.rectangle(x+1880,0,20,H); rel((.75,.18,.08))
TOP=[(0,"¿CAMINAN","O PATINAN?"),(12,"QUITO LAS RAYAS…","A VER QUÉ PASA"),(16,"¡PATINAN!","SIEMPRE A LA VEZ"),(24,"VUELVEN LAS RAYAS…","¿Y LOS PASOS?"),
     (28,"AZUL SOBRE NEGRO:","CASI NO SE VE"),(32,"AMARILLO SOBRE BLANCO:","TAMPOCO"),(36,"¿Y ESTA ORUGA?","¿SE ESTIRA?"),(44,"NO: MIDE SIEMPRE","LO MISMO"),(48,"¿QUÉ TE ENGAÑA MÁS:","ZAPATOS U ORUGA?")]
ABA=[(0,"Mira el punto naranja,","no los zapatos"),(6,"Dilo antes de seguir:","¿caminan o patinan?"),(12,"Los zapatos","no los toco"),(16,"Misma velocidad.","No dan ni un paso"),(24,"Y los zapatos","se mueven igual que antes"),
     (28,"Y el zapato azul","parece que frena"),(32,"Con menos contraste,","algo parece ir más lento"),(36,"Compara","la cabeza y la cola"),(44,"La cabeza y la cola","van a la par"),(48,"Dímelo en comentarios","")]
def giro(L,b):                                            # el cartel se pliega y muestra el texto nuevo
    i=[k for k,x in enumerate(L) if b>=x[0]][-1]; u=(b-L[i][0])/.5
    return L[i],(ez(u) if i and u<1 else 1)
def carteles(t):
    b=t/B; (q,l1,l2),e=giro(TOP,b)
    c.save(); c.translate(CX,290); c.scale(1,max(.04,e)); c.translate(-CX,-290)
    caja(80,172,830,252,26); rel((0,0,0),.30); caja(75,162,830,252,26); rel(BLA); caja(85,172,810,232,19); rel(PLACA)
    tx(l1,276,92,"Anton",(1,1,1)); tx(l2,382,92,"Anton",AMA); c.restore()
    (q,l1,l2),e=giro(ABA,b)
    c.save(); c.translate(CX,1392); c.scale(1,max(.04,e)); c.translate(-CX,-1392)
    caja(115,1318,760,166,22); rel((0,0,0),.30); caja(110,1308,760,166,22); rel(BLA)
    if l2: tx(l1,1376,50,"DM Sans",TIN,1,1,mx=700); tx(l2,1438,50,"DM Sans",TIN,1,1,mx=700)
    else: tx(l1,1408,54,"DM Sans",TIN,1,1,mx=700)
    c.restore()
def cuadro(t):
    b=t/B; suelo(t)
    for q,y in cosas(t):
        if not -300<y<H+300: continue
        if q=="z": zapato(CX-SEP,y,AMA,-1); zapato(CX+SEP,y,AZU,1)
        else: oruga(y)
        c.set_source_rgb(*NAR); c.set_line_width(9)
        a=r(b,15.2,.6)*(1-r(b,23.2,.6))
        if q=="z" and a>0:                                # regla que une las dos punteras y los dos talones
            for yy in(y-LZ/2-5,y+LZ/2+5): c.move_to(CX-255*a,yy); c.line_to(CX+255*a,yy); c.stroke()
        a=r(b,43.6,.5)*(1-r(b,47.6,.4))
        if q=="o" and a>0:                                # calibre rígido
            c.set_source_rgba(*NAR,a); x=CX+AO/2+62
            for yy in(y-LO/2-5,y+LO/2+5): c.move_to(CX-AO/2-10,yy); c.line_to(x+4,yy); c.stroke()
            c.move_to(x,y-LO/2); c.line_to(x,y+LO/2); c.stroke()
        for b0,x in((29,CX+SEP),(33,CX-SEP)):             # señalar el zapato que «frena»
            a=r(b,b0,.4)*(1-r(b,b0+2.8,.2))
            if q=="z" and a>0: caja(x-AZ/2-19,y-LZ/2-19,AZ+38,LZ+38,40); c.set_source_rgba(*NAR,a); c.set_line_width(11); c.stroke()
    a=max(1-r(b,11.6,.5),r(b,24,.5)*(1-r(b,27.5,.5)),r(b,51.2,.6))
    if a>0: c.arc(CX,CY,21,0,7); rel((1,1,1),a); c.arc(CX,CY,15,0,7); rel(NAR,a)
    camion(t); carteles(t)
if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
if sys.argv[1]=="--prueba":                               # mide en los píxeles puntera y talón de cada zapato, sin fiarse de las variables
    dy=[]; L=lambda q: float(np.dot([(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in q],[.2126,.7152,.0722]))
    for i in range(int(35*B*F)):
        cuadro(i/F); sf.flush(); a=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(H,W,4)[:,:,:3].astype(float); m=[]
        yc=min((y for q,y in cosas(i/F) if y-LZ/2>445 and y+LZ/2<1285),default=None)
        if yc is None: continue
        y0,y1=int(yc-LZ/2)-22,int(yc+LZ/2)+22
        for x,col in((CX-SEP-28,AMA),(CX+SEP+28,AZU)):
            z=np.flatnonzero(np.abs(a[y0:y1,x]-np.array(col[::-1])*255).sum(1)<30); m+=[y0+z.min(),y0+z.max()]
        dy.append((abs(m[0]-m[2]),abs(m[1]-m[3])))
        if i%8==0:
            f=a[int(yc-LZ/2)-8,CX][::-1]/255 if abs(yc-LZ/2-8-CY)>25 else None      # raya que hay justo delante de la puntera
            if f is not None: k=lambda q: abs(L(q)-L(f))/(L(q)+L(f)); print(f"{i/F:5.2f}s y={m[0]} contraste delante: amarillo {k(AMA):.2f} | azul {k(AZU):.2f}")
    print("fotogramas medidos",len(dy),"· diferencia maxima puntera/talon en px:",np.max(dy,0))
    sys.exit()
# ---- audio: funk de calle a 108; el «paso» alterna izquierda/derecha solo cuando hay rayas; sin rayas todo se vuelve ligado
SR=44100; n=int(D*SR); L=np.zeros(n+SR*2); RR=np.zeros(n+SR*2)
def suma(x,t,p=0):
    a=int(t*SR); k=min(len(L)-a,len(x))
    if k>0 and a>=0: L[a:a+k]+=x[:k]*(1-p)/2; RR[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12); eje=lambda d: np.arange(int(d*SR))/SR
def cuerda(m,d,v,br=.5):                                  # clavinet: cuerda pulsada (Karplus-Strong)
    N=int(SR/hz(m)); z=rg.uniform(-1,1,N); z=z-np.convolve(z,np.ones(5)/5,"same")*(1-br); o=np.empty(int(d*SR)); k=0
    while k<len(o): q=min(N,len(o)-k); o[k:k+q]=z[:q]; z=.994*(.5*z+.5*np.roll(z,1)); k+=N
    x=eje(d)[:len(o)]; return v*o*np.minimum(1,(d-x)/.02)
def bajo(m,d,v): x=eje(d); return v*np.minimum(1,x/.006)*np.minimum(1,(d-x)/.03)*np.exp(-2.2*x)*np.tanh(2.2*(np.sin(2*np.pi*hz(m)*x)+.45*np.exp(-7*x)*np.sin(4*np.pi*hz(m)*x)))
def bombo(v): x=eje(.28); return v*np.exp(-12*x)*np.sin(2*np.pi*(50*x+2.6*(1-np.exp(-38*x))))
def ruido(d,k,v): x=eje(d); return v*np.diff(rg.standard_normal(len(x)),prepend=0)*np.exp(-k*x)
def chasquido(v): x=eje(.12); return v*(np.exp(-55*x)*np.sin(2*np.pi*1750*x)+.5*np.exp(-70*x)*rg.standard_normal(len(x)))
def suela(v,f): x=eje(.11); return v*np.exp(-42*x)*(np.sin(2*np.pi*f*x)+.35*rg.standard_normal(len(x))*np.exp(-60*x))
def cuerdas(ac,d,v): x=eje(d); e=np.minimum(1,x/.35)*np.minimum(1,(d-x)/.5); return v*e*sum(np.sin(2*np.pi*hz(m)*w*x+.5*np.sin(2*np.pi*hz(m)*w*x)) for m in ac for w in(.996,1,1.004))
def silbo(m0,m1,d,v): x=eje(d); f=hz(m0+(m1-m0)*(.5-.5*np.cos(np.pi*x/d))); return v*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.05)*np.sin(2*np.pi*np.cumsum(f)/SR+.12*np.sin(2*np.pi*6*x))
def deslizar(d,v): x=eje(d); z=np.convolve(rg.standard_normal(len(x)),np.ones(9)/9,"same"); return v*z*np.sin(np.pi*x/d)**2
RAIZ=[40,40,45,43,36,38,40,40,40,45,43,36,40]; AC=[(64,67,71,74),(64,67,71,74),(64,67,69,73),(62,67,71,74),(64,67,71,76),(66,69,74,76),(64,67,71,74),(64,67,71,74),(64,67,71,74),(64,67,73,76),(62,67,71,74),(64,67,71,76),(64,67,71,74)]
FUNK={0,1,2,6,9,10,12}; LISO={3,4,5,11}
for b in range(13):
    t0=b*BAR; ra,ac=RAIZ[b],AC[b]
    if b in FUNK:
        for o,m,d in((0,0,.6),(.75,0,.2),(1.5,12,.3),(2,0,.4),(2.75,7,.2),(3,10,.3),(3.5,12,.3)): suma(bajo(ra+m,B*d+.05,.30),t0+o*B)
        for o in((.5,1.25,2.5,3.25) if b%2 else (.5,1.75,2.5,3.75)):
            for m in ac[:3]: suma(cuerda(m,.16,.20),t0+o*B,-.35)
        for k in range(16): suma(ruido(.03,130,.05 if k%2 else .09),t0+(k/4+(.03 if k%2 else 0))*B,.35)
        for o in(0,2.5): suma(bombo(.62),t0+o*B)
        for o in(1,3): suma(chasquido(.30),t0+o*B,.1)
        for k in range(4): suma(suela(.30,210 if k%2 else 150),t0+k*B,-.8 if k%2 else .8)     # azul (dcha.) en los pulsos pares, amarillo en los impares
        if b in(9,10):
            for k in range(4): suma(silbo(76,83,B*.9,.075) if k%2==0 else silbo(83,76,B*.9,.075),t0+k*B,.2)
        elif b!=0:
            for k,(o,m) in enumerate(((0,3),(.5,2),(1.75,1),(2.25,2))): suma(cuerda(ac[m]+12,.5,.17,.8),t0+o*B,.4)
    elif b in LISO:
        suma(cuerdas(ac,BAR+.4,.022),t0); suma(bajo(ra,BAR*.95,.24),t0); suma(deslizar(BAR,.10),t0,-.4+.2*(b%4))
        for k,m in enumerate((0,1,2,3,2,1)): suma(cuerda(ac[m]+12,1.0,.15,.3),t0+(k*.5+.5)*B,.5*(-1)**k)
    else:                                                 # congelados: un pulso de paso, golpe y silencio con eco
        suma(suela(.35,150 if b==7 else 210),t0,.8 if b==7 else -.8); suma(bombo(.7),t0+B)
        for m in(ra,ra+12): suma(bajo(m,1.4,.22),t0+B)
        for k in range(3):
            for m in ac: suma(cuerda(m,.9,.17/(1+k),.35),t0+(1+k*.75)*B,.6*(-1)**k)
suma(deslizar(2*B,1.0),35*B); suma(silbo(43,31,1.6*B,.16),35.2*B)       # camión
m=np.stack([L[:n],RR[:n]],1); q=np.arange(n)/SR; m*=np.minimum(1,(D-q)/.05)[:,None]; m=np.tanh(1.1*m/np.percentile(abs(m),99.9)); m*=.66/abs(m).max()
wav=os.path.join(tempfile.mkdtemp(),"a.wav"); w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(F),"-i","-","-i",wav,"-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","192k","-t",f"{D:.3f}","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
for i in range(int(D*F)): cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
ff.stdin.close(); sys.exit(ff.wait())
