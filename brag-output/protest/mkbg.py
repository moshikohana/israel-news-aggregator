import subprocess, os
from PIL import Image, ImageFilter, ImageEnhance
U="/root/.claude/uploads/2acaf6ee-5f1d-5563-a836-dcd9bee40ced/"
T="media/tmp/"
W,H=1080,1920
def run(c): subprocess.run(c,check=True,stderr=subprocess.DEVNULL)
def comp(src,out,mode):
    im=Image.open(src).convert("RGB")
    def cover(i,w,h):
        s=max(w/i.width,h/i.height); i=i.resize((int(i.width*s)+1,int(i.height*s)+1),Image.LANCZOS)
        l=(i.width-w)//2; t=(i.height-h)//2; return i.crop((l,t,l+w,t+h))
    if mode=="cover": cover(im,W,H).save(out,quality=92); return
    bg=cover(im,W,H).filter(ImageFilter.GaussianBlur(40)); bg=ImageEnhance.Brightness(bg).enhance(.45)
    fw=W; fh=int(im.height*W/im.width); fg=im.resize((fw,fh),Image.LANCZOS)
    bg.paste(fg,(0,(H-fh)//2)); bg.save(out,quality=92)
def img_seg(src,mode,dur,out,zin=True):
    comp(src,T+"c.jpg",mode)
    n=int(dur*30)+2
    z="min(zoom+0.0012,1.2)" if zin else "if(eq(on,1),1.2,max(zoom-0.0012,1.0))"
    run(["ffmpeg","-y","-loglevel","error","-i",T+"c.jpg","-vf",f"scale=2160:3840,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30,format=yuv420p","-t",str(dur),"-c:v","libx264","-crf","18","-g","15","-r","30",out])
def vid_seg(src,ss,dur,out,mode="cover",croptop=0):
    pre=f"crop=iw:ih*{1-croptop}:0:ih*{croptop}," if croptop else ""
    if mode=="cover":
        vf=f"{pre}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=contrast=1.08:saturation=1.1,format=yuv420p"
        run(["ffmpeg","-y","-loglevel","error","-ss",str(ss),"-i",src,"-t",str(dur),"-vf",vf,"-an","-r","30","-c:v","libx264","-crf","18","-g","15",out])
    else:
        fc=f"[0:v]{pre}split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:5,eq=brightness=-0.25[bg];[b]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,eq=contrast=1.08:saturation=1.1,format=yuv420p"
        run(["ffmpeg","-y","-loglevel","error","-ss",str(ss),"-i",src,"-t",str(dur),"-filter_complex",fc,"-an","-r","30","-c:v","libx264","-crf","18","-g","15",out])
V6=U+"d324aad5-VID-20261212-WA0048.mp4"; V4=U+"03222620-VID-20261212-WA0089.mp4"
V1=U+"12c8cc06-VID-20261223-WA0087.mp4"; V5=U+"1dfc97b9-VID-20261212-WA0085.mp4"
I1=U+"a735095d-image.jpg"; I2=U+"39d4724c-image.jpg"; I3=U+"58d50687-image.jpg"; I4=U+"739e84a7-image.jpg"
segs=[("s1",lambda o:vid_seg(V6,6,3.1,o,croptop=0.24),3.1),
("s2",lambda o:img_seg(I1,"cover",3.0,o),3.0),
("s3",lambda o:vid_seg(V4,2,2.96,o),2.96),
("s4",lambda o:vid_seg(V1,10,3.34,o,mode="fit"),3.34),
("s5",lambda o:img_seg(I3,"cover",1.6,o),1.6),
("s6",lambda o:img_seg(I2,"cover",1.85,o,zin=False),1.85),
("s7",lambda o:vid_seg(V6,15,3.15,o,croptop=0.24),3.15),
("s8",lambda o:vid_seg(V5,24,3.3,o),3.3),
("s9",lambda o:img_seg(I4,"fit",3.64,o),3.64)]
names=[]
for n,f,d in segs:
    o=T+n+".mp4"; f(o); names.append(o)
open(T+"list.txt","w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in names))
run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",T+"list.txt","-c:v","libx264","-crf","20","-g","15","-r","30","-pix_fmt","yuv420p","-t","25.94","assets/bg.mp4"])
print("ok")
