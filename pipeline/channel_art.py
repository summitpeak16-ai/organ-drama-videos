import os; os.environ["OD_BUILD"]="sn_build"
from render_sneeze import *
def bg(c,TW,TH):
    g=cairo.RadialGradient(TW*0.5,TH*0.5,40,TW*0.5,TH*0.5,max(TW,TH)*0.7)
    g.add_color_stop_rgb(0,*hexc("#FF8A8A")[:3]); g.add_color_stop_rgb(1,*hexc("#8A2433")[:3]); c.set_source(g); c.paint()
    c.save(); c.translate(TW*0.5,TH*0.5)
    for k in range(20):
        a=k*math.pi/10; c.move_to(0,0); c.arc(0,0,3000,a,a+0.1); c.close_path(); c.set_source_rgba(1,1,1,0.07); c.fill()
    c.restore()
def out(surf,TW,TH): buf=np.ndarray((TH,TW,4),np.uint8,surf.get_data()); return Image.fromarray(buf[:,:,[2,1,0]].copy())
t=99.0
# banner 2560x1440, safe area 1546x423 centred (507..2053, 508..931)
TW,TH=2560,1440; s=cairo.ImageSurface(cairo.FORMAT_RGB24,TW,TH); c=cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_BEST); bg(c,TW,TH)
nose_char(c,700,760,0.62,t,"happy",look=(0.5,0),arms="wave")
dust_char(c,1870,930,0.62,t,"happy",look=(-1,-0.3),arms="up")
for (x,y,r) in ((560,560,24),(2000,560,20),(1500,560,16),(1060,900,18)): sparkle(c,x,y,r)
im=out(s,TW,TH); d=ImageDraw.Draw(im)
f=ImageFont.truetype(ANT,170); txt="ORGAN DRAMA"; tw=d.textlength(txt,font=f)
d.text((1290-tw/2+8,560+10),txt,font=f,fill=(0,0,0),stroke_width=16,stroke_fill=(0,0,0)); d.text((1290-tw/2,560),txt,font=f,fill=(255,225,77),stroke_width=16,stroke_fill=(0,0,0))
f2=mont(52); m="YOUR ORGANS EXPLAIN YOUR BODY"; tw=d.textlength(m,font=f2); d.text((1290-tw/2,775),m,font=f2,fill=(255,255,255),stroke_width=8,stroke_fill=(0,0,0))
f3=mont(44); m="NEW SHORT EVERY DAY  •  SUBSCRIBE"; tw=d.textlength(m,font=f3)
d.rounded_rectangle((1290-tw/2-30,850,1290+tw/2+30,925),radius=38,fill=(231,76,60),outline=(0,0,0),width=6); d.text((1290-tw/2,862),m,font=f3,fill=(255,255,255))
im.save("banner.png")
# profile 800x800
TW=TH=800; s=cairo.ImageSurface(cairo.FORMAT_RGB24,TW,TH); c=cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_BEST); bg(c,TW,TH)
nose_char(c,400,410,0.78,t,"happy",look=(0,0.2),arms="up")
out(s,TW,TH).save("profile.png")
