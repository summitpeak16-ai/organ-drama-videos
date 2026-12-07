import os; os.environ["OD_BUILD"]="sn_build"
from render_sneeze import *
TW,TH=1280,720; s=cairo.ImageSurface(cairo.FORMAT_RGB24,TW,TH); c=cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_BEST)
g=cairo.RadialGradient(TW*0.3,TH*0.55,40,TW*0.3,TH*0.55,900); g.add_color_stop_rgb(0,*hexc("#FF6B6B")[:3]); g.add_color_stop_rgb(1,*hexc("#7A1F2B")[:3]); c.set_source(g); c.paint()
c.save(); c.translate(TW*0.3,TH*0.55)
for k in range(16):
    a=k*math.pi/8; c.move_to(0,0); c.arc(0,0,1400,a,a+0.13); c.close_path(); c.set_source_rgba(1,1,1,0.08); c.fill()
c.restore(); t=99.0
nose_char(c,250,440,0.72,t,"shock",look=(0.4,-0.3),arms="up")
dust_char(c,560,690,0.6,t,"happy",look=(-1,-0.4),arms="up")
burst(c,140,150,90,"#FFE14D")
buf=np.ndarray((TH,TW,4),np.uint8,s.get_data()); img=Image.fromarray(buf[:,:,[2,1,0]].copy()); d=ImageDraw.Draw(img)
for k,(txt,col,sz) in enumerate((("8 WEIRD BODY",(255,255,255),120),("QUESTIONS",(255,225,77),150),("ANSWERED!",(255,255,255),120))):
    f=ImageFont.truetype(ANT,sz); tw=d.textlength(txt,font=f); x=1240-tw; y=70+k*200
    d.text((x+8,y+10),txt,font=f,fill=(0,0,0),stroke_width=15,stroke_fill=(0,0,0)); d.text((x,y),txt,font=f,fill=col,stroke_width=14,stroke_fill=(0,0,0))
hic_text(img,140,155,60,1,"x8",(231,60,76))
img.save("cthumb.jpg",quality=92)
