import math, subprocess, wave, struct
from PIL import Image, ImageDraw

W,H,FPS,DUR=720,1280,30,10
BG="media-generation-setting-reference-image-vertic-0-7c5bcb9c-d3ce-4446-bee1-caaa29000d29.webp"
bg=Image.open(BG).convert("RGB")
# center crop to 9:16 then resize, slight overscan for zoom
bg=bg.resize((W,H), Image.LANCZOS)

# bounce segments: (start,end,peak_height_px, spin_bool)
# start already high (hook)
segs=[(0.0,1.6,300,False),(1.6,3.4,330,True),(3.4,5.2,360,False),(5.2,7.0,280,False)]
CAP_Y=660  # top of red mushroom cap in frame
CX=360

def stickman(draw,cx,cy,scale,angle,arm_wave,t):
    # draw on separate layer for rotation
    S=420
    layer=Image.new("RGBA",(S,S),(0,0,0,0))
    d=ImageDraw.Draw(layer)
    cx0,cy0=S//2,S//2
    # legs
    bend=math.sin(t*10)*18
    d.line([(cx0,cy0+55),(cx0-45,cy0+115),(cx0-70,cy0+165)],fill=(10,10,10,255),width=20,joint="curve")
    d.line([(cx0,cy0+55),(cx0+45,cy0+115+bend*0.3),(cx0+75,cy0+160)],fill=(10,10,10,255),width=20,joint="curve")
    # feet
    d.ellipse([cx0-95,cy0+150,cx0-45,cy0+180],fill=(10,10,10,255))
    d.ellipse([cx0+50,cy0+145,cx0+100,cy0+175],fill=(10,10,10,255))
    # body
    d.line([(cx0,cy0-35),(cx0,cy0+60)],fill=(10,10,10,255),width=34)
    # arms up/out waving
    w=math.sin(t*8)*22
    d.line([(cx0,cy0-15),(cx0-80,cy0-70+w),(cx0-120,cy0-125+w)],fill=(10,10,10,255),width=18,joint="curve")
    d.line([(cx0,cy0-15),(cx0+80,cy0-70-w),(cx0+120,cy0-125-w)],fill=(10,10,10,255),width=18,joint="curve")
    d.ellipse([cx0-140,cy0-145+w,cx0-100,cy0-105+w],fill=(10,10,10,255))
    d.ellipse([cx0+100,cy0-145-w,cx0+140,cy0-105-w],fill=(10,10,10,255))
    # head white round
    r=88
    hy=cy0-125
    d.ellipse([cx0-r,hy-r,cx0+r,hy+r],fill=(255,255,255,255),outline=(230,230,230,255),width=3)
    # red headband
    band=Image.new("RGBA",(S,S),(0,0,0,0)); bd=ImageDraw.Draw(band)
    bd.rectangle([cx0-r,hy-58,cx0+r,hy-24],fill=(230,20,30,255))
    mask=Image.new("L",(S,S),0); ImageDraw.Draw(mask).ellipse([cx0-r,hy-r,cx0+r,hy+r],fill=255)
    layer.paste(band,(0,0),Image.composite(band.split()[3],Image.new("L",(S,S),0),mask))
    d=ImageDraw.Draw(layer)
    # headband tails flutter
    fl=math.sin(t*12)*14
    d.polygon([(cx0+r-8,hy-30),(cx0+r+62,hy-52+fl),(cx0+r+48,hy-6+fl)],fill=(230,20,30,255))
    d.polygon([(cx0+r-8,hy-18),(cx0+r+55,hy+18-fl),(cx0+r+30,hy+38-fl)],fill=(200,10,25,255))
    # face laughing
    d.arc([cx0-52,hy+2,cx0-16,hy+34],start=200,end=340,fill=(10,10,10,255),width=7)
    d.arc([cx0+16,hy+2,cx0+52,hy+34],start=200,end=340,fill=(10,10,10,255),width=7)
    d.pieslice([cx0-38,hy+28,cx0+38,hy+88],start=0,end=180,fill=(90,20,20,255))
    d.pieslice([cx0-24,hy+52,cx0+24,hy+86],start=0,end=180,fill=(240,120,130,255))
    # cheeks
    d.ellipse([cx0-72,hy+34,cx0-42,hy+54],fill=(255,180,180,160))
    d.ellipse([cx0+42,hy+34,cx0+72,hy+54],fill=(255,180,180,160))
    if angle:
        layer=layer.rotate(angle,resample=Image.BICUBIC,center=(cx0,cy0))
    ns=int(S*scale)
    layer=layer.resize((ns,ns),Image.LANCZOS)
    return layer

def butterfly(draw,x,y,color,t,ph):
    flap=abs(math.sin(t*14+ph))*10+3
    draw.ellipse([x-flap-10,y-9,x,y+6],fill=color+(210,))
    draw.ellipse([x,y-9,x+flap+10,y+6],fill=color+(210,))
    draw.ellipse([x-3,y-10,x+3,y+14],fill=(40,30,20,255))

# music: cheerful marimba-like melody
sr=44100
notes=[523.25,587.33,659.25,783.99,659.25,783.99,880.0,783.99,
       523.25,587.33,659.25,587.33,523.25,440.0,523.25,587.33,
       659.25,783.99,880.0,1046.5,880.0,783.99,659.25,587.33,
       523.25,587.33,659.25,783.99,659.25,587.33,523.25,523.25]
samples=[]
beat=60/132/2  # eighth notes
for i,f in enumerate(notes*2):
    n=int(sr*beat)
    for j in range(n):
        tt=j/sr
        env=math.exp(-tt*7)
        v=(math.sin(2*math.pi*f*tt)+0.35*math.sin(4*math.pi*f*tt))*env*0.32
        # soft bass on beat
        if i%2==0:
            v+=math.sin(2*math.pi*(f/2)*tt)*math.exp(-tt*4)*0.12
        samples.append(v)
# pad / trim to 10s, fade out
total=sr*DUR
samples=(samples+[0]*total)[:total]
for i in range(sr):
    samples[-1-i]*=i/sr
with wave.open("music.wav","wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(b"".join(struct.pack("<h",max(-32767,min(32767,int(s*32767)))) for s in samples))

proc=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
 "-i","-","-i","music.wav","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-preset","medium",
 "-c:a","aac","-b:a","128k","-shortest","stickman-jamur-raksasa-contoh.mp4"],
 stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

bflys=[(120,300,(255,140,0),0),(600,260,(60,160,255),2),(90,520,(255,90,180),4),
       (630,540,(255,220,60),1),(200,180,(170,90,255),3),(520,150,(255,90,90),5)]

for fi in range(FPS*DUR):
    t=fi/FPS
    # gentle zoom in over time 1.0 -> 1.06, pan up following bounce a bit
    frame=bg.copy()
    # position
    angle=0; airborne=True; squash=0
    if t<7.0:
        for (s,e,peak,spin) in segs:
            if s<=t<e:
                u=(t-s)/(e-s)
                h=peak*4*u*(1-u) if s>0 else peak*(1-u*u)  # first: start at peak, fall
                if s==0: h=peak*(1-u**1.6)
                feet_y=CAP_Y-h
                if spin: angle=-360*u
                break
        else:
            feet_y=CAP_Y
    else:
        # landed, happy little hops / celebration
        u=t-7.0
        hop=abs(math.sin(u*5.2))*46*(1 if u<2.2 else max(0,1-(u-2.2)))
        feet_y=CAP_Y-hop
        airborne=False
    # squash near landing moments
    for lt in (1.6,3.4,5.2,7.0):
        if abs(t-lt)<0.12: squash=1-abs(t-lt)/0.12
    scale=0.80-0.08*squash
    cx=CX+math.sin(t*1.7)*26
    # shadow on cap
    d=ImageDraw.Draw(frame,"RGBA")
    hgt=max(0,CAP_Y-feet_y)
    sh_w=max(50,150-hgt*0.18); sh_a=max(40,150-int(hgt*0.22))
    d.ellipse([cx-sh_w/2,CAP_Y+6,cx+sh_w/2,CAP_Y+30],fill=(60,0,0,sh_a))
    # butterflies
    for (bx,by,col,ph) in bflys:
        x=bx+math.sin(t*0.9+ph)*55
        y=by+math.cos(t*1.3+ph)*42
        butterfly(d,x,y,col,t,ph)
    layer=stickman(d,cx,feet_y,scale,angle,0,t)
    # layer center: feet approx at cy0+180 of 420 -> offset
    ns=layer.width
    px=int(cx-ns/2)
    py=int(feet_y-ns*(390/420))
    frame.paste(layer,(px,py),layer)
    # sparkles
    d=ImageDraw.Draw(frame,"RGBA")
    for k in range(14):
        sx=(k*173+int(t*40))%W; sy=(k*211+int(math.sin(t+k)*20))%700+60
        r=3+2*math.sin(t*6+k)
        d.ellipse([sx-r,sy-r,sx+r,sy+r],fill=(255,255,210,170))
    proc.stdin.write(frame.tobytes())
proc.stdin.close(); proc.wait()
print("done")
