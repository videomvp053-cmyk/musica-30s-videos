# «Bar El Recto»: pared de azulejos (ilusión de la pared de café). Las juntas son horizontales SIEMPRE;
# solo se deslizan en horizontal las filas impares (d) y cambia el grosor de la junta (j).
# Uso: python3 2026-12-23-pared-torcida.py salida.mp4   |   ... --foto t salida.png
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; B=.6; D=56*B                      # negra = 0,6 s; 14 compases
OCRE=(.90,.66,.30); OSC=(.13,.075,.06); CREMA=(.97,.92,.82); JUNTA=(.52,.49,.46); NAR=(.95,.27,.13)
PIZ=(.10,.115,.11); MAD=(.36,.19,.11); MAD2=(.27,.135,.08)
Y0,P,NF,T=640,84,10,90                                # techo de la pared, alto de fila, filas, ancho de azulejo
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.5): return ez((t-a)/d)
def desp(t):                                          # desplazamiento de las filas impares
    return T/2*(1-r(t,15.0,2.0)-r(t,18.6,2.0)+2*r(t,26.4,1.6))
def junta(t): return 6*(1-r(t,22.4,1.0)*(1-r(t,24.9,1.0)))
# ---- audio: bossa de cafetería
SR=44100; n=int(D*SR); L=np.zeros(n); R=np.zeros(n); rng=np.random.default_rng(23)
def suma(x,t,p=0):
    a=int(t*SR); k=min(n-a,len(x))
    if k>0: L[a:a+k]+=x[:k]*(1-p)/2; R[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12)
def piano(m,v,d):
    x=np.arange(int((d+.25)*SR))/SR; f=hz(m)
    return v*np.minimum(1,x/.004)*np.exp(-1.7*x)*np.clip((d+.25-x)/.25,0,1)*np.sin(2*np.pi*f*x+1.1*np.exp(-4*x)*np.sin(2*np.pi*f*x)+.25*np.exp(-22*x)*np.sin(2*np.pi*7*f*x))
def bajo(m,v,d):
    x=np.arange(int(d*SR))/SR; f=hz(m)
    return v*np.minimum(1,x/.008)*np.exp(-2.6*x)*np.clip((d-x)/.05,0,1)*(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)*np.exp(-5*x)+.12*np.sin(6*np.pi*f*x))
def esc(v,d):
    x=np.arange(int(d*SR))/SR; z=rng.standard_normal(len(x)); z=np.diff(z,prepend=0)
    return v*z*np.exp(-x*7/d)
def aro(v):
    x=np.arange(int(.09*SR))/SR; return v*np.exp(-60*x)*(np.sin(2*np.pi*1750*x)+.6*np.sin(2*np.pi*1130*x))
AC=[(41,(57,60,64,67)),(38,(57,60,65,69)),(43,(58,62,65,69)),(36,(58,62,64,69))]  # Fmaj9 Dm7 Gm9 C13
MEL={0:[(0,76),(1.5,72),(2,74),(3,69)],1:[(.5,72),(1.5,69),(3,77)],2:[(0,74),(1.5,77),(2.5,81)],3:[(0,79),(1.5,76),(2.5,74)]}
for b in range(14):
    t=b*4*B; ra,ac=AC[b%4] if b<12 else AC[3] if b==12 else AC[0]
    if b==13:
        for k,m in enumerate(ac+(76,81)): suma(piano(m,.17,2.2),t+k*.045,-.4+.16*k)
        suma(bajo(ra,.7,2.2),t); continue
    for q,m in ((0,ra),(1.5,ra+7),(2,ra+7),(3.5,AC[(b+1)%4][0])): suma(bajo(m,.62,.8 if q in(0,2) else .3),t+q*B)
    for q in (0,1.5,3) if b%2==0 else (.5,2,3.5):
        for k,m in enumerate(ac): suma(piano(m,.13,.42),t+q*B,-.35+.2*k)
    for q in range(8): suma(esc(.035 if q%2 else .055,.11),t+q*B/2,.35)
    for q in (0,1.5,3) if b%2==0 else (1,2.5): suma(aro(.16),t+q*B,-.3)
    if b not in (6,7,8):                               # al deslizar las filas la melodía calla y manda el roce
        for q,m in MEL[3 if b==12 else b%4]: suma(piano(m+(0 if b<6 else (0,12)[b==11]),.2,.7),t+q*B,.15)
for a in (15.0,18.6,26.4):                             # roce de los azulejos
    x=np.arange(int(1.9*SR))/SR; z=np.convolve(rng.standard_normal(len(x)),np.ones(24)/24,"same"); suma(.35*z*np.sin(np.pi*x/1.9)**2,a)
for k in range(5): suma(aro(.35)+0,5.4+k*.6+.3,.2)     # el nivel se apoya en cada junta
m=np.stack([L,R],1); m*=np.minimum(1,(D-np.arange(n)/SR)/.8)[:,None]; m=m/abs(m).max()*.84
# ---- imagen
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rect(x,y,w,h,col,a=1): c.rectangle(x,y,w,h); c.set_source_rgba(*col,a); c.fill()
def rr(x,y,w,h,q):
    c.new_path(); c.arc(x+w-q,y+q,q,-1.5708,0); c.arc(x+w-q,y+h-q,q,0,1.5708); c.arc(x+q,y+h-q,q,1.5708,3.1416); c.arc(x+q,y+q,q,3.1416,4.7124); c.close_path()
def tx(s,x,y,z,f,col,a=1,b=0,mx=740):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=2; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s)
def pared(t):
    d,j=desp(t),junta(t)
    c.save(); c.rectangle(0,Y0,W,P*NF); c.clip(); c.set_antialias(C.ANTIALIAS_DEFAULT)
    rect(0,Y0,W,P*NF,JUNTA)
    for f in range(NF):
        s=d if f%2 else 0; y=Y0+f*P+j/2; h=P-j
        rect(0,y,W,h,CREMA)
        for k in range(-2,8): rect(k*2*T+s,y,T,h,OSC)
    c.restore()
def nivel(t):                                          # se apoya en 5 juntas, una por negra
    a=r(t,4.8,.35)*(1-r(t,9.3,.35))
    if a<=0: return
    y=Y0+P*(1+sum(2*r(t,5.4+.6*k,.3) for k in range(1,5))*.99999)
    x0,w=60,850; c.push_group()
    rect(0,y-4,W,8,NAR)                                # canto recto: tapa la junta de lado a lado
    rect(x0,y,w,58,NAR); rect(x0,y+48,w,10,(.72,.17,.07))
    rr(x0+w/2-85,y+13,170,32,16); c.set_source_rgb(.80,.90,.45); c.fill()
    rr(x0+w/2-24,y+17,48,24,12); c.set_source_rgb(.97,1,.85); c.fill()
    rect(x0+w/2-32,y+13,4,32,OSC); rect(x0+w/2+28,y+13,4,32,OSC)
    c.pop_group_to_source(); c.paint_with_alpha(a)
def taco(t):                                           # pieza de altura fija que recorre 2 filas
    for f,ini in ((3,9.9),(6,9.9)):
        a=r(t,ini,.3)*(1-r(t,14.2,.4))
        if a<=0: continue
        u=r(t,ini+.4,3.6); x=75+u*(815-75) if f==3 else 815-u*(815-75)
        rect(0,Y0+f*P-3,W,6,NAR,a); rect(0,Y0+(f+1)*P-3,W,6,NAR,a)
        rect(x,Y0+f*P,85,P,NAR,a)
        c.set_source_rgba(1,1,1,a); c.set_line_width(7); m=x+42.5; yy=Y0+f*P
        for q,s in ((yy+14,1),(yy+P-14,-1)): c.move_to(m-15,q+16*s); c.line_to(m,q); c.line_to(m+15,q+16*s); c.stroke()
        c.move_to(m,yy+14); c.line_to(m,yy+P-14); c.stroke()
TXT=[(0,4.8,"¿ESTÁ TORCIDA?","El albañil jura que la puso recta"),
 (4.8,9.6,"PASAMOS EL NIVEL","Junta a junta: todas horizontales"),
 (9.6,14.4,"ANCHO: SIEMPRE IGUAL","La misma pieza cabe de lado a lado"),
 (14.4,18.0,"MOVEMOS LAS FILAS","Alineadas, la pared se endereza"),
 (18.0,21.6,"Y UN POCO MÁS…","¡Ahora se inclina al revés!"),
 (21.6,26.4,"¿Y SIN JUNTA GRIS?","El efecto casi desaparece"),
 (26.4,99,"TE ENGAÑAN LOS BORDES","")]
def cuadro(t):
    rect(0,0,W,H,OCRE)
    pared(t); nivel(t); taco(t)
    rect(0,Y0-16,W,16,MAD); rect(0,Y0+NF*P,W,16,MAD)
    for k in range(9):                                 # toldo
        q=NAR if k%2==0 else CREMA; rect(k*120,0,120,130,q); c.new_path(); c.arc(k*120+60,130,60,0,math.pi); c.set_source_rgb(*q); c.fill()
    rect(0,122,W,8,(0,0,0),.10)
    c.set_source_rgb(*MAD2); c.set_line_width(8)       # pizarra
    for x in (190,770): c.move_to(x,186); c.line_to(x,235); c.stroke()
    rr(62,228,846,352,18); c.set_source_rgb(*MAD); c.fill(); rr(80,246,810,316,8); c.set_source_rgb(*PIZ); c.fill()
    for a,b,l1,sub in TXT:
        if a<=t<b:
            al=1 if a==0 else r(t,a,.3)
            if sub: tx(l1,485,408,124,"Anton",CREMA,al); rect(485-60,440,120*al,8,NAR); tx(sub,485,518,44,"DM Sans",CREMA,al,1)
            else:
                tx(l1,485,350,90,"Anton",CREMA,al)
                tx("Se cree que tu cerebro une los contrastes",485,425,40,"DM Sans",CREMA,al,1)
                tx("en diagonal. Aún se investiga",485,474,40,"DM Sans",CREMA,al,1)
                tx("¿Le pagarías al albañil?",485,537,46,"DM Sans",(1,.45,.28),r(t,28.2,.4),1)
    rect(0,1610,W,310,MAD2); rect(0,1590,W,34,MAD)     # barra y taza
    c.set_source_rgb(1,.97,.92); rr(150,1518,150,72,30); c.fill(); c.set_line_width(13); c.new_path(); c.arc(300,1548,21,-1.5,1.5); c.stroke()
    rr(125,1583,200,11,5); c.fill()
    tx("BAR EL RECTO",485,1775,96,"Anton",(.40,.22,.13))
if __name__=="__main__":
    if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
    wav=os.path.join(tempfile.mkdtemp(),"a.wav")
    w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
    ff=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {F} -i - -i {wav} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -t {D} -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    for i in range(round(D*F)):
        cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
    ff.stdin.close(); sys.exit(ff.wait())
