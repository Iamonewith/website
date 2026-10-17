#!/usr/bin/env python3
"""Build individual 'daily angel number' reels — one per card, gentle slow zoom."""
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg, numpy as np

CARD_DIR = "/Users/kristiesteers/Documents/website/public/angel-cards"
OUT_DIR = "/Users/kristiesteers/Documents/website/public/reels/daily"
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 1080, 1920
FPS = 30
DUR = 14.0  # seconds — long enough to read the full card

NAVY=(26,58,92); TEAL=(61,158,150); GOLD=(201,162,39); CREAM=(247,246,244)
DIDOT = "/System/Library/Fonts/Supplemental/Didot.ttc"
BASK  = "/System/Library/Fonts/Supplemental/Baskerville.ttc"

def font(p,s,i=0): return ImageFont.truetype(p,s,index=i)

def bg():
    img = Image.new("RGB",(W,H)); px = img.load()
    top=(15,30,50); bot=(24,55,60)
    for y in range(H):
        t=y/H
        r=int(top[0]*(1-t)+bot[0]*t); g=int(top[1]*(1-t)+bot[1]*t); b=int(top[2]*(1-t)+bot[2]*t)
        for x in range(W): px[x,y]=(r,g,b)
    return img

BG = bg()  # reuse

import math
def _qbez(p0,p1,p2,n=24):
    pts=[]
    for i in range(n+1):
        t=i/n
        x=(1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0]
        y=(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]
        pts.append((x,y))
    return pts

def draw_wings(img, cx, cy, scale=1.0, fill=GOLD):
    """Elegant minimal line-art angel wings, mirrored around (cx,cy).
    Each wing sweeps outward & slightly down; feathers curve (concave up)."""
    d = ImageDraw.Draw(img,"RGBA")
    col = fill+(235,)
    # feathers near-horizontal, longest at top, shorter going down -> wing shape
    # (downward angle from horizontal, length)
    feathers = [(2,185),(11,168),(21,146),(33,120),(47,92)]
    for side in (1,-1):  # right, left
        # inner anchor for each wing slightly offset from centre
        ax = cx + side*14
        for (ang,length) in feathers:
            a=math.radians(ang)
            L=length*scale
            tip=(ax+side*L*math.cos(a), cy+L*math.sin(a))
            # control lifts curve upward for a graceful feather sweep
            ca=math.radians(ang-45)
            ctrl=(ax+side*0.5*L*math.cos(ca), cy+0.5*L*math.sin(ca))
            pts=_qbez((ax,cy),ctrl,tip)
            d.line(pts, fill=col, width=3, joint="curve")
    # tiny halo above centre (angelic touch)
    d.ellipse([cx-16,cy-46,cx+16,cy-22], outline=col, width=3)

def overlay(img):
    """Static text overlay: eyebrow top + wings + footer."""
    d = ImageDraw.Draw(img,"RGBA")
    f_eye = font(BASK, 38)
    eb = "T O D A Y ' S   A N G E L   N U M B E R"
    w = d.textlength(eb, font=f_eye)
    d.text(((W-w)/2, 150), eb, font=f_eye, fill=GOLD+(255,))
    draw_wings(img, W//2, 250, scale=0.95)
    f_foot = font(DIDOT, 44)
    ft = "i am ONE with"
    w2 = d.textlength(ft, font=f_foot)
    d.text(((W-w2)/2, H-180), ft, font=f_foot, fill=CREAM+(230,))
    f_sub = font(BASK, 32)
    sub = "reveal yours daily · iamonewith.com.au"
    w3 = d.textlength(sub, font=f_sub)
    d.text(((W-w3)/2, H-120), sub, font=f_sub, fill=(190,200,210,220))

def build(card_path, out):
    card = Image.open(card_path).convert("RGB")
    cw,ch = card.size
    m=int(cw*0.06); card=card.crop((m,m,cw-m,ch-m))
    base_size = 1000  # inset so zoom never pushes text past the frame edges
    writer = imageio_ffmpeg.write_frames(out,(W,H),fps=FPS,codec="libx264",
        quality=7,macro_block_size=8,pix_fmt_in="rgb24",pix_fmt_out="yuv420p")
    writer.send(None)
    nframes=int(DUR*FPS)
    # rounded mask at base
    for i in range(nframes):
        t=i/(nframes-1)
        scale=1.0+0.04*t  # very gentle zoom; max 1040px stays inside 1080 frame
        s=int(base_size*scale)
        c=card.resize((s,s),Image.LANCZOS)
        frame=BG.copy()
        x=(W-s)//2; y=(H-s)//2
        frame.paste(c,(x,y))
        overlay(frame)
        writer.send(np.asarray(frame,dtype="uint8"))
    writer.close()

if __name__=="__main__":
    args = sys.argv[1:]
    if args:
        for n in args:
            p=os.path.join(CARD_DIR,f"{n}.png")
            o=os.path.join(OUT_DIR,f"daily-{n}.mp4")
            build(p,o); print("WROTE",o)
    else:
        for p in sorted(glob.glob(f"{CARD_DIR}/*.png")):
            n=os.path.basename(p).replace(".png","")
            o=os.path.join(OUT_DIR,f"daily-{n}.mp4")
            build(p,o); print("WROTE",o)
