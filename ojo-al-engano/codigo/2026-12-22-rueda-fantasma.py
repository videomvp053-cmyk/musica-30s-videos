# «La rueda fantasma»: 8 bolas en línea recta que juntas parecen una rueda rodando (par de Tusi).
# Uso: python3 2026-12-22-rueda-fantasma.py salida.mp4
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; D=32.0; T=4.0; N=8
NOCHE=(.035,.13,.16); PISTA=(.055,.19,.225); CARRIL=(.19,.40,.43); MARFIL=(.97,.94,.86); NARANJA=(.95,.27,.13)
CX,CY,R=487,640,356; RB=33
ORDEN=[0,4,2,6,1,5,3,7]                     # orden en que se añaden
ENTRA={b:11+k*1.0 for k,b in enumerate(ORDEN)}
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.5): return ez((t-a)/d)
def s_de(i,t): return math.cos(2*math.pi*t/T-math.pi*i/N)   # ÚNICO movimiento: vaivén sobre su recta
def pos(i,t):
    a=math.pi*i/N; s=s_de(i,t); return CX+R*s*math.cos(a),CY+R*s*math.sin(a)
def bola(i,t):                               # opacidad de cada bola
    if i==0: return 1
    return 1-r(t,5,.6) if t<ENTRA[i]-.2 and t<11 else r(t,ENTRA[i]-.15,.35)
def carril(i,t):                             # opacidad de su recta
    if i==0: a=r(t,5.8,.6)
    else: a=r(t,ENTRA[i]-.3,.4)
    return a*(1-r(t,20,.8)+r(t,26.2,.8)*(1-r(t,30.6,1)))
# ---- audio: cada bola suena al tocar el borde; la melodía la escribe el propio movimiento
SR=44100; n=int(D*SR); L=np.zeros(n); RR=np.zeros(n)
def suma(x,t,p=0):
    a=int(t*SR); k=min(n-a,len(x))
    if k>0: L[a:a+k]+=x[:k]*(1-p)/2; RR[a:a+k]+=x[:k]*(1+p)/2
def campana(m,v):
    x=np.arange(int(1.8*SR))/SR; f=440*2**((m-69)/12)
    return v*np.minimum(1,x/.003)*(np.exp(-3.2*x)*np.sin(2*np.pi*f*x+1.6*np.exp(-6*x)*np.sin(2*np.pi*2*f*x))+.18*np.exp(-9*x)*np.sin(2*np.pi*3.01*f*x))
ESC=[62,69,64,71,66,74,69,76]                # re mayor pentatónica (con ORDEN: abre poco a poco)
for i in range(N):
    for k in range(17):
        t=T/2*(i/N+k)
        if t<D-.3 and bola(i,t)>.4:
            suma(campana(ESC[i]+(12 if k%4==3 else 0),.30 if i==0 else .19),t,.7*math.cos(math.pi*i/N)*(-1)**k)
x=np.arange(int(4.6*SR))/SR; env=np.minimum(1,x/1.1)*np.minimum(1,(4.6-x)/1.1)
for c0,ac in enumerate([(38,57,66),(35,54,62),(43,55,59),(33,52,61)]*2):
    y=sum(np.sin(2*np.pi*440*2**((m-69)/12)*x*d) for m in ac for d in (.998,1.002))
    suma(.035*env*y,c0*4)
m=np.stack([L,RR],1); m*=np.minimum(1,(D-np.arange(n)/SR)/.9)[:,None]; m=m/abs(m).max()*.82
wav=os.path.join(tempfile.mkdtemp(),"a.wav")
w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
# ---- imagen
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def tx(s,y,z,f,col,a=1,b=0):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>815: z-=2; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(CX-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s)
def disco(x,y,q,col,a=1): c.new_path(); c.arc(x,y,q,0,7); c.set_source_rgba(*col,a); c.fill()
TXT=[(0,5,"NINGUNA BOLA","DA VUELTAS","Parece una rueda. ¿Lo comprobamos?"),
 (5,11,"SIGUE SOLO","LA NARANJA","Va y viene en línea recta. Nada más"),
 (11,20,"AÑADIMOS MÁS",None,"Cada una en su propia recta"),
 (20,26,"TU CEREBRO","LAS AGRUPA","Se mueven coordinadas y ves un solo objeto"),
 (26,32,"AHORA CONTROLA TÚ","¿RUEDA O RECTAS?","Mira una bola… y luego todas a la vez")]
def cuadro(t):
    c.set_source_rgb(*NOCHE); c.paint()
    disco(CX,CY,R+RB+10,PISTA)
    c.set_line_width(5); c.set_line_cap(1)
    for i in range(N):
        a=carril(i,t)
        if a>0:
            q=math.pi*i/N; c.new_path(); c.move_to(CX-R*math.cos(q),CY-R*math.sin(q)); c.line_to(CX+R*math.cos(q),CY+R*math.sin(q))
            c.set_source_rgba(*(NARANJA if i==0 else CARRIL),a*(.75 if i==0 else 1)); c.stroke()
    g=r(t,20.8,.8)*(1-r(t,25.4,.6))          # la rueda que «inventa» el cerebro
    if g>0:
        u=2*math.pi*t/T; c.new_path(); c.arc(CX+R/2*math.cos(u),CY+R/2*math.sin(u),R/2,0,7)
        c.set_source_rgba(*MARFIL,.10*g); c.fill_preserve(); c.set_source_rgba(*MARFIL,.8*g); c.set_line_width(5); c.set_dash([16,15]); c.stroke(); c.set_dash([])
    nar=r(t,5,.6)*(1-r(t,20,.6)+r(t,26.2,.6)*(1-r(t,31.2,.6)))
    for i in [1,2,3,4,5,6,7,0]:
        a=bola(i,t)
        if a<=0: continue
        x,y=pos(i,t); col=MARFIL if i else tuple(m+(o-m)*nar for m,o in zip(MARFIL,NARANJA))
        disco(x,y,RB*(.6+.4*a),col,a)
    for a,b,l1,l2,sub in TXT:
        if a<=t<b:
            al=1 if a==0 else r(t,a,.35)
            if a==11:
                k=1+sum(t>=e for b_,e in ENTRA.items() if b_)
                l2="1 BOLA" if k==1 else f"{k} BOLAS"
                if t>=18.4: l1,l2,sub="Y APARECE","LA RUEDA","Pero cada bola sigue en su recta"
            tx(l1,1205,104,"Anton",MARFIL,al); tx(l2,1340,120,"Anton",NARANJA,al); tx(sub,1425,42,"DM Sans",MARFIL,al)
if __name__=="__main__":
    ff=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {F} -i - -i {wav} -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -t {D} -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    for i in range(int(D*F)):
        cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
    ff.stdin.close(); sys.exit(ff.wait())
