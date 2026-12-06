"""Generate original replacement assets; run from repository root.
Requires Python 3 and Pillow. Does not modify files unless --apply is supplied.
"""
import argparse, math, wave, struct
from pathlib import Path
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument("--apply",action="store_true")
args=p.parse_args()
root=Path("frontend/apps/artcraft/app/public/resources")
for i,f in enumerate(sorted((root/"sound").glob("*.wav"))):
    print(f)
    if not args.apply: continue
    rate=22050
    duration=.12+(i%5)*.045
    freq=330+37*(i%11)
    samples=[]
    for n in range(int(rate*duration)):
        t=n/rate
        env=min(1,t/.008)*math.exp(-6*t/duration)
        v=.23*env*(math.sin(2*math.pi*freq*t)+.25*math.sin(2*math.pi*freq*1.5*t))
        samples.append(struct.pack("<h",int(32767*v)))
    with wave.open(str(f),"wb") as w:
        w.setparams((1,2,rate,0,"NONE","not compressed"))
        w.writeframes(b"".join(samples))
# Continuous directional colour field, evaluated on each cubemap face.
faces=[lambda u,v:(u,-v,1),lambda u,v:(-u,-v,-1),lambda u,v:(1,-v,-u),lambda u,v:(-1,-v,u),lambda u,v:(u,1,v),lambda u,v:(u,-1,-v)]
for theme in ("gray","night"):
    for f in sorted((root/"skybox"/theme).glob("*.webp")):
        print(f)
        if not args.apply: continue
        face=int(f.name.split("_Cam_")[1].split("_")[0])
        size=256
        im=Image.new("RGB",(size,size))
        pixels=[]
        for j in range(size):
            for i in range(size):
                x,y,z=faces[face](2*i/(size-1)-1,2*j/(size-1)-1)
                length=math.sqrt(x*x+y*y+z*z)
                x,y,z=x/length,y/length,z/length
                h=(y+1)/2
                cloud=(math.sin(7*x+3*z)*math.sin(9*z-2*y)+1)/2
                base=(95+90*h+12*cloud,101+91*h+12*cloud,115+91*h+12*cloud) if theme=="gray" else (12+18*h,17+22*h,32+40*h+8*cloud)
                pixels.append(tuple(max(0,min(255,int(c))) for c in base))
        im.putdata(pixels)
        im.save(f,"WEBP",quality=90)

# Original abstract sample images, not replicas of the upstream memes.
from PIL import ImageDraw
for i,f in enumerate(sorted((root/"memes").glob("*.jpg"))):
    print(f)
    if not args.apply: continue
    im=Image.new("RGB",(640,640),(24,24,30))
    d=ImageDraw.Draw(im)
    palette=[(98,81,233),(201,250,69),(255,117,72),(75,210,190),(240,138,182),(120,170,255)]
    c=palette[i%len(palette)]
    for k in range(12):
        r=250-k*17
        d.ellipse((320-r,320-r,320+r,320+r),outline=c,width=3)
    d.polygon([(320,110),(530,460),(110,460)],fill=c)
    d.ellipse((250,250,390,390),fill=(24,24,30))
    im.save(f,"JPEG",quality=92)
