"""Weekly Organ Drama compilation: joins episodes into one 16:9 long video (blurred background, question panel, SUBSCRIBE panel).
usage: python3 pipeline/compilation.py [N=8] [out=compilation.mp4]
Uses the newest N episodes in episodes/ (newest first). Titles come from episodes/titles.json (add each new episode there), else from the file slug.
Prints a timestamp list for the YouTube description."""
import subprocess, os, textwrap, sys, json, glob, tempfile
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E=ROOT+"/episodes/"
N=int(sys.argv[1]) if len(sys.argv)>1 else 8; OUT=os.path.abspath(sys.argv[2]) if len(sys.argv)>2 else os.path.abspath("compilation.mp4")
TMP=tempfile.mkdtemp(); os.chdir(TMP)
ANT="/usr/share/fonts/truetype/google-fonts/ofl/anton/"+[f for f in os.listdir("/usr/share/fonts/truetype/google-fonts/ofl/anton") if f.endswith(".ttf")][0]
MONT="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def mont(s):
    f=ImageFont.truetype(MONT,s)
    try: f.set_variation_by_name(b"Black")
    except Exception: pass
    return f
TT=json.load(open(E+"titles.json")) if os.path.exists(E+"titles.json") else {}
files=sorted(os.path.basename(f)[:-4] for f in glob.glob(E+"ep*.mp4"))[::-1][:N]
eps=[(f,TT.get(f, f.split("-",1)[1].replace("-"," ").capitalize()+"?")) for f in files]
def txt(d,xy,s,f,fill,sw=8,anchor="mm"):
    d.text((xy[0]+4,xy[1]+5),s,font=f,fill=(0,0,0),stroke_width=sw,stroke_fill=(0,0,0),anchor=anchor)
    d.text(xy,s,font=f,fill=fill,stroke_width=sw,stroke_fill=(0,0,0),anchor=anchor)
parts=[]
for i,(f,q) in enumerate(eps):
    ov=Image.new("RGBA",(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(ov)
    # left panel: episode number + question
    d.rounded_rectangle((70,90,580,150),radius=30,fill=(0,0,0)); d.text((325,120),"ORGAN DRAMA",font=mont(34),fill=(255,225,77),anchor="mm")
    txt(d,(325,260),f"#{i+1}",ImageFont.truetype(ANT,150),(255,225,77),10)
    y=420
    for ln in textwrap.wrap(q.upper(),14):
        txt(d,(325,y),ln,ImageFont.truetype(ANT,92),(255,255,255),9); y+=110
    # right panel: subscribe
    d.rounded_rectangle((1370,420,1850,540),radius=60,fill=(231,76,60),outline=(0,0,0),width=7)
    d.text((1610,480),"SUBSCRIBE",font=mont(54),fill=(255,255,255),anchor="mm")
    y=640
    for ln in ("A NEW ORGAN DRAMA","EVERY DAY"): d.text((1610,y),ln,font=mont(38),fill=(255,255,255),anchor="mm",stroke_width=6,stroke_fill=(0,0,0)); y+=60
    d.text((1610,1000),"For education only, not medical advice.",font=mont(22),fill=(255,255,255),anchor="mm",stroke_width=4,stroke_fill=(0,0,0))
    ov.save(f"ov{i}.png")
    out=f"part{i}.mp4"; parts.append(out)
    fc=("[0:v]scale=1920:-2,crop=1920:1080,boxblur=30:5,eq=brightness=-0.18[bg];[0:v]scale=-2:1080[fg];"
        "[bg][fg]overlay=(W-w)/2:0[v1];[v1][1:v]overlay=0:0,fps=30,format=yuv420p[v];[0:a]aresample=44100,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",E+f+".mp4","-i",f"ov{i}.png","-filter_complex",fc,"-map","[v]","-map","[a]",
                    "-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","192k","-ar","44100",out],check=True)
open("list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","list.txt","-c","copy",OUT],check=True)
t=0.0
for (f,q),p in zip(eps,parts):
    print("%d:%02d %s"%(int(t)//60,int(t)%60,q)); t+=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
