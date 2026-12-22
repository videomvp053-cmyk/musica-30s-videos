import cairocffi as C, math
P=(.965,.945,.90);T=(.09,.09,.11);R=(.95,.27,.13)
def grad(c,x0,x1):
    g=C.LinearGradient(x0,0,x1,0); g.add_color_stop_rgb(0,.05,.05,.05); g.add_color_stop_rgb(1,.97,.97,.97); c.set_source(g)
def tx(c,s,x,y,z,f,col):
    c.select_font_face(f); c.set_font_size(z); c.move_to(x,y); c.set_source_rgb(*col); c.show_text(s); return c.text_extents(s)[4]
# perfil: ojo con degradado e iris de un solo gris
N=1024; s=C.ImageSurface(C.FORMAT_RGB24,N,N); c=C.Context(s)
c.set_source_rgb(*R); c.paint(); m=N/2
def ojo(w,h):
    c.new_path(); c.move_to(m-w,m); c.curve_to(m-w*.45,m-h*1.33,m+w*.45,m-h*1.33,m+w,m); c.curve_to(m+w*.45,m+h*1.33,m-w*.45,m+h*1.33,m-w,m); c.close_path()
ojo(400,262); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_width(44); c.set_source_rgb(*P); c.stroke()
ojo(400,262); grad(c,m-260,m+260); c.fill()
c.new_path(); c.arc(m,m,142,0,7); c.set_line_width(78); c.set_source_rgb(.5,.5,.5); c.stroke()
c.arc(m,m,62,0,7); c.set_source_rgb(*R); c.fill()
s.write_to_png("Ojo al Engano - perfil.png")
# banner: zona segura x 508-2052, y 508-932
W,H=2560,1440; s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s)
c.set_source_rgb(*P); c.paint()
x=tx(c,"OJO AL ",540,702,165,"Anton",T); x2=tx(c,"ENGAÑO",540+x+4,702,165,"Anton",R); e=540+x+4+x2
print("fin titulo",e)
for i,l in enumerate(("La barra del centro","es de un solo gris.","Tu cerebro no opina igual.")): tx(c,l,e+45,592+i*54,38,"DM Sans",T)
c.select_font_face("DM Sans"); c.set_font_size(38); print("fin nota",e+45+c.text_extents("Tu cerebro no opina igual.")[4])
grad(c,560,2000); c.rectangle(0,752,W,172); c.fill()
c.set_source_rgb(.5,.5,.5); c.rectangle(560,806,1440,64); c.fill()
s.write_to_png("Ojo al Engano - banner.png")
