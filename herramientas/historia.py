"""Historia de Instagram que anuncia un vídeo: avance corto dentro de un marco con texto.
Uso: python3 herramientas/historia.py VIDEO.mp4 SALIDA.mp4 --color F24521 [--inicio 0] [--dur 9]
     [--arriba "NUEVO VÍDEO"] [--abajo "Míralo entero en el perfil"]
Zona segura de historias: nada importante por encima de y=250 ni por debajo de y=1580."""
import argparse, os, subprocess, tempfile
import cairocffi as cairo
p=argparse.ArgumentParser(); p.add_argument("video"); p.add_argument("salida")
p.add_argument("--color",default="F24521"); p.add_argument("--inicio",type=float,default=0); p.add_argument("--dur",type=float,default=9)
p.add_argument("--arriba",default="NUEVO VÍDEO"); p.add_argument("--abajo",default="Míralo entero en el perfil")
a=p.parse_args()
col=tuple(int(a.color[i:i+2],16)/255 for i in(0,2,4))
W,H=1080,1920; VW,VH=594,1056; VX,VY=(W-VW)//2,410
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
def rr(x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-1.5708,0); c.arc(x+w-r,y+h-r,r,0,1.5708); c.arc(x+r,y+h-r,r,1.5708,3.1416); c.arc(x+r,y+r,r,3.1416,4.7124); c.close_path()
def texto(t,y,z,f,b,rgb,maxw):
    c.select_font_face(f,0,b); c.set_font_size(z); e=c.text_extents(t)
    while e[2]>maxw: z-=2; c.set_font_size(z); e=c.text_extents(t)
    c.set_source_rgb(*rgb); c.move_to(W/2-e[2]/2-e[0],y); c.show_text(t); return e[2]
rr(VX-7,VY-7,VW+14,VH+14,14); c.set_source_rgb(*col); c.set_line_width(14); c.stroke()
texto(a.arriba,372,104,"Anton",0,(1,1,1),860)
c.select_font_face("DM Sans",0,1); c.set_font_size(42); w=min(c.text_extents(a.abajo)[2],800)+90
rr(W/2-w/2,1490,w,84,42); c.set_source_rgb(*col); c.fill()
lum=.2126*col[0]+.7152*col[1]+.0722*col[2]
texto(a.abajo,1546,42,"DM Sans",1,(1,1,1) if lum<.3 else (.08,.08,.08),800)
png=tempfile.mktemp(suffix=".png"); s.write_to_png(png)
fc=(f"[0:v]split[b][v];[b]scale=270:480,gblur=sigma=14,scale={W}:{H},format=gbrp,lutrgb=r=val*0.55:g=val*0.55:b=val*0.55[bg];"
    f"[v]scale={VW}:{VH}[m];[bg][m]overlay={VX}:{VY}[x];[x][1:v]overlay=0:0,format=yuv420p[o];"
    f"[0:a]afade=t=in:d=0.2,afade=t=out:st={a.dur-0.6}:d=0.6[s]")
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a.inicio),"-t",str(a.dur),"-i",a.video,"-i",png,"-filter_complex",fc,"-map","[o]","-map","[s]","-r","30","-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","128k","-ar","44100","-ac","2","-movflags","+faststart",a.salida],check=True)
os.remove(png)
