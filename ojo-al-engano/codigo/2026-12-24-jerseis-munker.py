# «Tres jerséis, un ovillo»: ilusión de Munker. La lana es SIEMPRE el mismo beis (LANA); solo cambia
# qué rayas del fondo (0 roja, 1 verde, 2 azul) pasan también por delante del jersey.
# Uso: python3 2026-12-24-jerseis-munker.py salida.mp4   |   ... --foto t salida.png
import math,subprocess,wave,sys,os,tempfile
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; N=.5; BAR=3*N; D=21*BAR            # vals: negra 0,5 s, 21 compases = 31,5 s
LANA=(226/255,180/255,140/255); RAYA=[(232/255,30/255,84/255),(0,168/255,92/255),(44/255,72/255,226/255)]
TIN=(.13,.08,.17); PAP=(1,.975,.93); NAR=(.95,.27,.13); G=8; SUELO=1512     # G: grosor de raya
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.5): return ez((t-a)/d)
def reb(t,a): u=max(0,min(1,(t-a)/.45)); return 0 if t<a else 1-math.cos(u*7.5)*(1-u)**2
# ---- imagen
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def rr(x,y,w,h,q):
    c.new_path(); c.arc(x+w-q,y+q,q,-1.5708,0); c.arc(x+w-q,y+h-q,q,0,1.5708); c.arc(x+q,y+h-q,q,1.5708,3.1416); c.arc(x+q,y+q,q,3.1416,4.7124); c.close_path()
def tx(s,x,y,z,f,col,a=1,b=0,mx=720):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>mx: z-=2; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2,y); c.set_source_rgba(*col,a); c.show_text(s)
def rayas(k,x0=0,x1=W):
    c.set_source_rgb(*RAYA[k]); c.set_antialias(C.ANTIALIAS_NONE)
    for y in range(k*G,SUELO,3*G): c.rectangle(x0,y,x1-x0,G)
    c.fill(); c.set_antialias(C.ANTIALIAS_DEFAULT)
def jersey(cx,cy,s):                                   # silueta; medidas propias en unidades de s
    c.save(); c.translate(cx,cy); c.scale(s,s); c.new_path()
    c.move_to(-32,-92); c.curve_to(-18,-70,18,-70,32,-92); c.line_to(62,-80); c.curve_to(84,-70,92,-50,100,-26)
    c.line_to(134,66); c.line_to(96,82); c.line_to(68,14); c.line_to(68,98); c.line_to(-68,98); c.line_to(-68,14)
    c.line_to(-96,82); c.line_to(-134,66); c.line_to(-100,-26); c.curve_to(-92,-50,-84,-70,-62,-80); c.close_path(); c.restore()
def prenda(cx,cy,s,delante):                           # delante: lista (raya, desde_x, hasta_x, y0, y1)
    c.save(); jersey(cx,cy,s); c.clip(); c.set_source_rgb(*LANA); c.paint()
    for k,a,b,y0,y1 in delante:
        c.save(); c.rectangle(0,y0,W,y1-y0); c.clip(); rayas(k,a,b); c.restore()
    c.restore()
JS=[(300,625,1.62,0),(660,945,1.62,1),(300,1265,1.62,2)]
QUITA=[9.0,10.5,12.0]; VUELVE=15.0
ZONA=[(0,770),(770,1130),(1130,H)]
def tres(t):
    for i,(x,y,s,k) in enumerate(JS):
        w=134*s; q=r(t,QUITA[i],1.1)-r(t,VUELVE+i*.18,.7)
        prenda(x,y,s,[(k,x-w-2+q*(2*w+4),W,0,H)])
def solo_y(t): return 610+345*r(t,18.3,1.5)+335*r(t,20.7,1.5)
def solo(t,x=485): prenda(x,solo_y(t),1.75,[(k,0,W,*ZONA[k]) for k in range(3)])
def fondo():
    for k in range(3): rayas(k)
LX,LY,LR,ZO=[(300,625),(660,945),(300,1265)],0,190,7
def lupa(t):
    a=r(t,22.6,.4)*(1-r(t,26.6,.4))
    if a<=0: return
    u=r(t,23.7,.7)+r(t,25.1,.7); i=min(1,int(u)); f=u-i
    px=LX[i][0]+(LX[i+1][0]-LX[i][0])*f; py=LX[i][1]+(LX[i+1][1]-LX[i][1])*f; R=LR*a
    c.save(); c.new_path(); c.arc(px,py,R,0,6.2832); c.clip()
    c.translate(px,py); c.scale(ZO,ZO); c.translate(-px,-py); fondo(); tres(8); c.restore()
    c.new_path(); c.arc(px,py,R+6,0,6.2832); c.set_source_rgb(*TIN); c.set_line_width(30*a); c.stroke()
    c.new_path(); c.arc(px,py,R+6,0,6.2832); c.set_source_rgb(*NAR); c.set_line_width(16*a); c.stroke()
    c.set_line_cap(C.LINE_CAP_ROUND)
    for z,col in ((58,TIN),(42,NAR)):
        c.set_source_rgb(*col); c.set_line_width(z*a); c.move_to(px+R*.80,py+R*.80); c.line_to(px+R*1.38,py+R*1.38); c.stroke()
def etiqueta(x,y,w,h):                                 # etiqueta de prenda cosida por las esquinas
    rr(x+6,y+9,w,h,16); c.set_source_rgba(*TIN,.55); c.fill(); rr(x,y,w,h,16); c.set_source_rgb(*PAP); c.fill()
    c.set_source_rgb(*NAR); c.set_line_width(8); c.set_line_cap(C.LINE_CAP_ROUND)
    for qx,qy in ((x+22,y+22),(x+w-22,y+22),(x+22,y+h-22),(x+w-22,y+h-22)):
        c.move_to(qx-9,qy-9); c.line_to(qx+9,qy+9); c.move_to(qx+9,qy-9); c.line_to(qx-9,qy+9); c.stroke()
TXT=[(0,4.5,"¿DE QUÉ COLOR SON?","Fíjate en la lana de cada jersey"),
 (4.5,9,"DILO EN VOZ ALTA","Uno, dos y tres…"),
 (9,15,"QUITAMOS LAS RAYAS","Los tres son del mismo beis"),
 (15,16.5,"LAS PONEMOS…","¡Y vuelven los colores!"),
 (16.5,22.5,"AHORA, UNO SOLO","Baja y cambia de color. La lana, no"),
 (22.5,27,"MÍRALO CON LUPA","Entre las rayas, siempre el mismo beis"),
 (27,99,"EL COLOR SE CONTAGIA","")]
def cuadro(t):
    c.set_source_rgb(*TIN); c.paint(); fondo()
    if t<16.5: tres(t)
    elif t<22.5: solo(t)
    else: tres(t if t>22.5 else 8)
    if 4.5<=t<9:
        for (n,x,y),a in zip((("¿ROSA?",700,625),("¿VERDE?",225,945),("¿LILA?",700,1265)),(4.6,6.0,7.5)):
            q=reb(t,a)*(1-r(t,8.7,.25))
            if q>.02:
                c.save(); c.translate(x,y); c.scale(q,q); rr(-150,-58,300,116,58); c.set_source_rgb(*TIN); c.fill(); tx(n,0,30,78,"Anton",PAP); c.restore()
    lupa(t)
    for a,b,l1,sub in TXT:
        if a<=t<b:
            al=1 if a==0 else r(t,a,.25)
            if sub: etiqueta(75,190,820,232); tx(l1,485,316,106,"Anton",TIN,al); tx(sub,485,383,43,"DM Sans",TIN,al,1)
            else:
                etiqueta(75,190,820,232); tx(l1,485,284,82,"Anton",TIN,al)
                tx("La vista capta mejor la forma que el color:",485,338,39,"DM Sans",TIN,al,1,770)
                tx("se cree que mezcla la lana con las rayas",485,388,39,"DM Sans",TIN,al,1,690)
                q=r(t,28.5,.4)
                if q>0:
                    c.push_group(); rr(532,1175,363,250,24); c.set_source_rgb(*NAR); c.fill()
                    tx("ALEJA EL MÓVIL",714,1262,66,"Anton",TIN,1,0,320); tx("¿Se tiñen aún más?",714,1326,40,"DM Sans",TIN,1,1,320); tx("Cuéntame qué ves",714,1382,40,"DM Sans",TIN,1,1,320)
                    c.pop_group_to_source(); c.paint_with_alpha(q)
# ---- audio: vals de pizzicatos y clarinete, con chasquido de agujas de punto
SR=44100; n=int(D*SR); L=np.zeros(n); Rr=np.zeros(n); rng=np.random.default_rng(24)
def suma(x,t,p=0):
    a=int(t*SR); k=min(n-a,len(x))
    if k>0: L[a:a+k]+=x[:k]*(1-p)/2; Rr[a:a+k]+=x[:k]*(1+p)/2
hz=lambda m:440*2**((m-69)/12)
def pizz(m,v,d=.9):                                    # cuerda pulsada, suma de armónicos
    x=np.arange(int(d*SR))/SR; f=hz(m); o=0
    for h in range(1,9): o=o+np.sin(2*np.pi*f*h*x)*abs(math.sin(h*.9))/h**1.15*np.exp(-(4+2.2*h)*x)
    return v*o*np.minimum(1,x/.002)*np.clip((d-x)/.05,0,1)
def clar(m,v,d):
    x=np.arange(int(d*SR))/SR; f=hz(m); vib=.004*np.minimum(1,x/.4)*np.sin(2*np.pi*5*x)/5*f
    ph=2*np.pi*(f*x+vib); o=np.sin(ph)+.32*np.sin(3*ph)+.12*np.sin(5*ph)+.05*np.sin(2*ph)
    return v*o*np.minimum(1,x/.045)*np.clip((d-x)/.09,0,1)
def aguja(v,f0=3100):
    x=np.arange(int(.05*SR))/SR; return v*np.exp(-110*x)*(np.sin(2*np.pi*f0*x)+.5*np.sin(2*np.pi*f0*1.47*x))
def roce(v,d):
    x=np.arange(int(d*SR))/SR; z=np.convolve(rng.standard_normal(len(x)),np.ones(9)/9,"same"); return v*z*np.sin(np.pi*x/d)**2
AC=[(50,(66,69)),(47,(66,71)),(43,(67,71)),(45,(67,73))]     # Re  Sim  Sol  La7
ME={0:[(0,78,1),(1,81,1),(2,78,1)],1:[(0,74,2),(2,76,1)],2:[(0,79,1),(1,78,1),(2,76,1)],3:[(0,73,1.5),(1.5,76,.5),(2,81,1)]}
for b in range(21):
    t=b*BAR; ra,ac=AC[b%4] if b<20 else AC[0]
    suma(pizz(ra-12 if b%8==4 else ra,.75,1.3),t,-.1)
    if b==20:
        for k,m in enumerate((62,66,69,74)): suma(pizz(m,.4,1.3),t+k*.06,.2)
        suma(clar(74,.17,1.2),t); continue
    for q in (1,2):
        for k,m in enumerate(ac): suma(pizz(m,.34,.6),t+q*N,-.4+.8*k)
    for q in range(6): suma(aguja(.09 if q%2 else .15,3100 if q%2 else 2600),t+q*N/2,.5 if q%2 else -.5)
    if b not in (3,4,5,15,16,17):
        for q,m,d in ME[b%4]: suma(clar(m,.17,d*N*.95),t+q*N,.12)
for a in (4.6,6.0,7.5): suma(pizz(86,.5,.5),a,.3); suma(pizz(81,.4,.5),a+.09,.3)
for i,a in enumerate(QUITA): suma(roce(1.1,1.1),a,(-.4,.4,-.4)[i])
suma(roce(1.1,1.0),VUELVE)
for a in (18.3,20.7):
    for k in range(6): suma(pizz(81-2*k,.22,.4),a+k*.25,.2)
for a in (22.6,23.7,25.1): suma(roce(.5,.6),a)
m=np.stack([L,Rr],1); m*=np.minimum(1,(D-np.arange(n)/SR)/.6)[:,None]; m=np.tanh(2.2*m/abs(m).max()); m=m/abs(m).max()*.86
if __name__=="__main__":
    if sys.argv[1]=="--foto": cuadro(float(sys.argv[2])); sf.write_to_png(sys.argv[3]); sys.exit()
    wav=os.path.join(tempfile.mkdtemp(),"a.wav")
    w=wave.open(wav,"wb"); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype("<i2").tobytes());w.close()
    ff=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {F} -i - -i {wav} -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -t {D} -movflags +faststart {sys.argv[1]}".split(),stdin=subprocess.PIPE)
    for i in range(round(D*F)):
        cuadro(i/F); sf.flush(); ff.stdin.write(bytes(sf.get_data()))
    ff.stdin.close(); sys.exit(ff.wait())
