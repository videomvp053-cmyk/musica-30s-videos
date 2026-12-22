import math,subprocess,wave,sys
import numpy as np, cairocffi as C
W,H,F=1080,1920,30; D=29.0
PAPEL=(.965,.945,.90); TINTA=(.09,.09,.11); ROJO=(.95,.27,.13); G=.5
FT=sys.argv[1]; FB=sys.argv[2]
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def r(t,a,d=.6): return ez((t-a)/d)
# --- audio: marimba original
SR=44100; n=int(D*SR); o=np.zeros(n)
def nota(m,t,v=.2,d=.9):
    s=int(t*SR); k=min(n-s,int(d*SR))
    if k<=0: return
    x=np.arange(k)/SR; f=440*2**((m-69)/12)
    o[s:s+k]+=v*np.minimum(1,x/.004)*(np.exp(-5*x)*np.sin(2*np.pi*f*x)+.25*np.exp(-14*x)*np.sin(2*np.pi*4*f*x))
arp=[[57,64,69,72,76,72,69,64],[53,60,65,69,72,69,65,60],[55,62,67,71,74,71,67,62],[52,59,64,68,71,68,64,59]]
t=0;i=0
while t<D-1.5:
    if not 4.4<=t<8:
        nota(arp[(i//8)%4][i%8],t,.17)
        if i%8==0: nota(arp[(i//8)%4][0]-12,t,.28,1.6)
    t+=.25;i+=1
for k in range(3): nota(81,4.6+k*1.05,.3,.5)
for k,m in enumerate((69,73,76,81)): nota(m,7.9+k*.07,.24,1.6)
o*=np.minimum(1,(D-np.arange(n)/SR)/1.2); o=o/abs(o).max()*.8
w=wave.open("a.wav","wb"); w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype("<i2").tobytes());w.close()
sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf)
def tx(s,x,y,z,f,col,a=1,cen=False,b=0):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(s)
    while e[4]>W-150: z-=2; c.set_font_size(z); e=c.text_extents(s)
    c.move_to(x-e[4]/2 if cen else x,y); c.set_source_rgba(*col,a); c.show_text(s)
T=[(0,4.4,["¿CUÁL ES MÁS","OSCURO?"],"Mira los dos cuadrados: A y B"),
   (4.4,7.9,["ELIGE UNO"],"No vale cambiar de opinión"),
   (7.9,12.4,["NINGUNO"],"Quitamos el fondo… y son iguales"),
   (12.4,17.6,["ES EL MISMO","GRIS"],"Los unimos: no cambia de tono"),
   (17.6,24.4,["TU CEREBRO","COMPARA"],"Juzga cada tono según lo que lo rodea"),
   (24.4,99,["¿CUÁL ELEGISTE?","A O B"],"Dilo en los comentarios, sin trampas")]
AY,AH=700,800; CY=AY+AH/2; S=220; XA,XB=250,830
ff=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s {W}x{H} -r {F} -i - -i a.wav -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart muestra.mp4".split(),stdin=subprocess.PIPE)
def sq(x,cy=CY): c.set_source_rgb(G,G,G); c.rectangle(x-S/2,cy-S/2,S,S); c.fill()
for i in range(int(D*F)):
    t=i/F
    c.set_source_rgb(*PAPEL); c.paint()
    k=1-r(t,8.1,1.2)+r(t,11.2,1.2) # contraste del fondo
    lo,hi=.72+(.06-.72)*k,.72+(.96-.72)*k
    g=C.LinearGradient(0,0,W,0); g.add_color_stop_rgb(.12,lo,lo,lo); g.add_color_stop_rgb(.88,hi,hi,hi)
    c.set_source(g); c.rectangle(0,AY,W,AH); c.fill()
    if t<17.6 or t>=24.4:
        sq(XA); sq(XB)
        p=r(t,13,2.4)*(1-r(t,16.8,.7))
        if p>0: c.set_source_rgb(G,G,G); c.rectangle(XA,CY-S/2,(XB-XA)*p,S); c.fill()
        for l,x in (("A",XA),("B",XB)):
            v=lo if l=="A" else hi
            tx(l,x,CY+S/2+110,84,FT,(1,1,1) if v<.5 else TINTA,1,True)
    else:
        u=(1-math.cos((t-17.6)*2*math.pi/6.8*1.0))/2; sq(XA+(XB-XA)*u)
    if 4.6<=t<7.75:
        q=(t-4.6)/1.05; j=int(q); fr=q-j
        c.new_path(); c.set_source_rgb(*ROJO); c.arc(W/2,CY,105,0,7); c.fill()
        tx(str(3-j),W/2,CY+48,140,FT,PAPEL,1,True)
    for a,b,ls,sub in T:
        if a<=t<b:
            al=1 if a==0 else r(t,a,.3)
            y=330 if len(ls)==2 else 440; dy=(1-al)*30
            for m,l in enumerate(ls): tx(l,75,y+m*135+dy,128,FT,ROJO if m==len(ls)-1 else TINTA,al)
            tx(sub,78,y+(len(ls)-1)*135+88+dy,46,FB,TINTA,al)
    sf.flush(); ff.stdin.write(bytes(sf.get_data()))
ff.stdin.close(); ff.wait()
