#!/usr/bin/env python3
"""Build a 'message' text reel in the daily-card style (navy bg + wings + text)."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg, numpy as np

OUT_DIR = "/Users/kristiesteers/Documents/website/public/reels/messages"
os.makedirs(OUT_DIR, exist_ok=True)
W,H=1080,1920; FPS=30; DUR=9.0
NAVY=(26,58,92); GOLD=(201,162,39); CREAM=(247,246,244)
DIDOT="/System/Library/Fonts/Supplemental/Didot.ttc"
BASK ="/System/Library/Fonts/Supplemental/Baskerville.ttc"
def font(p,s,i=0): return ImageFont.truetype(p,s,index=i)

def bg(w,h):
    img=Image.new("RGB",(w,h)); px=img.load()
    top=(15,30,50); bot=(24,55,60)
    for y in range(h):
        t=y/h
        r=int(top[0]*(1-t)+bot[0]*t);g=int(top[1]*(1-t)+bot[1]*t);b=int(top[2]*(1-t)+bot[2]*t)
        for x in range(w): px[x,y]=(r,g,b)
    return img

def _qbez(p0,p1,p2,n=24):
    out=[]
    for i in range(n+1):
        t=i/n
        out.append(((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],
                    (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]))
    return out

def draw_wings(d,cx,cy,scale=1.0):
    col=GOLD+(235,)
    feathers=[(2,185),(11,168),(21,146),(33,120),(47,92)]
    for side in (1,-1):
        ax=cx+side*14
        for ang,length in feathers:
            a=math.radians(ang); L=length*scale
            tip=(ax+side*L*math.cos(a), cy+L*math.sin(a))
            ca=math.radians(ang-45)
            ctrl=(ax+side*0.5*L*math.cos(ca), cy+0.5*L*math.sin(ca))
            d.line(_qbez((ax,cy),ctrl,tip),fill=col,width=3,joint="curve")
    d.ellipse([cx-16,cy-46,cx+16,cy-22],outline=col,width=3)

def draw_sparkles(img,points):
    from PIL import ImageFilter
    base=Image.new("RGBA",img.size,(0,0,0,0)); d=ImageDraw.Draw(base)
    for (x,y,s) in points:
        c=GOLD+(240,)
        d.polygon([(x,y-s),(x+s*0.42,y),(x,y+s),(x-s*0.42,y)],fill=c)
        d.polygon([(x-s,y),(x,y-s*0.42),(x+s,y),(x,y+s*0.42)],fill=c)
        d.ellipse([x-3,y-3,x+3,y+3],fill=(255,250,235,255))
    glow=base.filter(ImageFilter.GaussianBlur(8))
    img.paste(glow,(0,0),glow); img.paste(base,(0,0),base)

def clean(t):
    return t.replace("—","-").replace("–","-").replace("…","...").replace("  "," ").strip()

def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines

def still(message):
    img=bg(W,H); d=ImageDraw.Draw(img,"RGBA")
    draw_wings(d,W//2,300,scale=1.0)
    f_eye=font(BASK,38)
    eb="A  M E S S A G E  F O R  Y O U"
    w=d.textlength(eb,font=f_eye); d.text(((W-w)/2,400),eb,font=f_eye,fill=GOLD+(255,))
    # body
    f=font(DIDOT,64)
    lines=wrap(d,clean(message),f,W-200)
    asc,desc=f.getmetrics(); lh=asc+desc+18
    total=lh*len(lines)
    y=(H-total)//2+40
    for ln in lines:
        wl=d.textlength(ln,font=f)
        d.text(((W-wl)/2,y),ln,font=f,fill=CREAM+(255,)); y+=lh
    draw_sparkles(img,[(150,560,18),(930,640,22),(160,1280,17),(920,1340,20),(540,1520,16)])
    # footer
    f_b=font(DIDOT,46); ft="i am ONE with"
    w2=d.textlength(ft,font=f_b); d.text(((W-w2)/2,H-180),ft,font=f_b,fill=CREAM+(230,))
    f_s=font(BASK,32); s="iamonewith.com.au"
    w3=d.textlength(s,font=f_s); d.text(((W-w3)/2,H-122),s,font=f_s,fill=(190,200,210,220))
    return img

def build(message,out):
    # render slightly larger, then slow zoom for gentle life
    big=still(message)
    writer=imageio_ffmpeg.write_frames(out,(W,H),fps=FPS,codec="libx264",
        quality=7,macro_block_size=8,pix_fmt_in="rgb24",pix_fmt_out="yuv420p")
    writer.send(None)
    n=int(DUR*FPS)
    for i in range(n):
        t=i/(n-1); scale=1.0+0.05*t
        sw,sh=int(W*scale),int(H*scale)
        fr=big.resize((sw,sh),Image.LANCZOS)
        x=(sw-W)//2; y=(sh-H)//2
        fr=fr.crop((x,y,x+W,y+H))
        writer.send(np.asarray(fr,dtype="uint8"))
    writer.close()

MESSAGES={
 "1":"I manifest that this reaches only those it's meant for. So if this landed on your For You page — know it's for you. The Universe is trying to communicate with you.",
 "2":"This is intentionally sent to only those it's meant for. If you're seeing this, it's not by chance — the Universe placed it on your feed for a reason. It's speaking to you.",
 "3":"If this found its way to your For You page… it's for you. The Universe doesn't do coincidences. It's trying to tell you something.",
}
if __name__=="__main__":
    keys=sys.argv[1:] or list(MESSAGES)
    for k in keys:
        o=os.path.join(OUT_DIR,f"message-{k}.mp4")
        build(MESSAGES[k],o); print("WROTE",o)
