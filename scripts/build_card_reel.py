#!/usr/bin/env python3
"""Build the 'screenshot your card' angel-number reel (1080x1920 MP4)."""
import os, glob
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg, subprocess, sys

CARD_DIR = "/Users/kristiesteers/Documents/website/public/angel-cards"
OUT = "/Users/kristiesteers/Documents/website/public/reels/screenshot-your-card.mp4"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

W, H = 1080, 1920
FPS = 30

# brand
NAVY = (26, 58, 92)
TEAL = (61, 158, 150)
GOLD = (201, 162, 39)
CREAM = (247, 246, 244)

DIDOT = "/System/Library/Fonts/Supplemental/Didot.ttc"
BASK = "/System/Library/Fonts/Supplemental/Baskerville.ttc"

def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)

# desired spiritual order
ORDER = ["000","0000","111","222","333","444","555","666","777","888","999",
         "1010","1111","1212","1234","1313","1414","2222","3333","4444"]

def bg():
    """Soft vertical navy->teal gradient, muted/dark so cards pop."""
    img = Image.new("RGB", (W, H))
    px = img.load()
    top = (15, 30, 50)      # deep navy
    bot = (24, 55, 60)      # deep teal-navy
    for y in range(H):
        t = y / H
        r = int(top[0]*(1-t)+bot[0]*t)
        g = int(top[1]*(1-t)+bot[1]*t)
        b = int(top[2]*(1-t)+bot[2]*t)
        for x in range(W):
            px[x, y] = (r, g, b)
    return img

def draw_center(draw, text, f, y, fill, max_w=W-160, line_gap=14):
    """Word-wrap and draw centered. Returns bottom y."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=f) <= max_w:
            cur = test
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    for ln in lines:
        wln = draw.textlength(ln, font=f)
        asc, desc = f.getmetrics()
        draw.text(((W-wln)/2, y), ln, font=f, fill=fill)
        y += asc + desc + line_gap
    return y

def card_frame(card_path):
    frame = bg().copy()
    card = Image.open(card_path).convert("RGBA")
    # crop the card's built-in outer margin so the text fills more
    cw, ch = card.size
    m = int(cw * 0.06)
    card = card.crop((m, m, cw - m, ch - m))
    size = 1080
    card = card.resize((size, size), Image.LANCZOS)
    # soft rounded corners
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0,0,size,size], radius=44, fill=255)
    x = (W - size)//2
    y = (H - size)//2
    # subtle shadow
    shadow = Image.new("RGBA", (W,H), (0,0,0,0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([x+12,y+18,x+size+12,y+size+18], radius=44, fill=(0,0,0,90))
    shadow = shadow.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(18))
    frame = Image.alpha_composite(frame.convert("RGBA"), shadow)
    frame.paste(card, (x, y), mask)
    return frame.convert("RGB")

def draw_sun(img, cx, cy, r=70, fill=GOLD):
    """Elegant radiant-sun motif: ring + alternating rays."""
    import math
    d = ImageDraw.Draw(img, "RGBA")
    g = fill + (255,)
    gsoft = fill + (150,)
    # outer ring
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=g, width=4)
    # inner dot
    d.ellipse([cx-9, cy-9, cx+9, cy+9], fill=g)
    # rays
    n = 16
    for i in range(n):
        a = (2*math.pi/n)*i
        long = (i % 2 == 0)
        r1 = r + 22
        r2 = r + (78 if long else 44)
        x1, y1 = cx+math.cos(a)*r1, cy+math.sin(a)*r1
        x2, y2 = cx+math.cos(a)*r2, cy+math.sin(a)*r2
        d.line([x1, y1, x2, y2], fill=(g if long else gsoft), width=4 if long else 3)

def draw_sparkles(img, points, fill=GOLD):
    """Elegant 4-point twinkle stars with tapered points + soft glow."""
    base = Image.new("RGBA", img.size, (0,0,0,0))
    d = ImageDraw.Draw(base)
    for (x, y, s) in points:
        c = fill + (235,)
        # tapered 4-point star via thin diamonds
        d.polygon([(x, y-s), (x+s*0.28, y), (x, y+s), (x-s*0.28, y)], fill=c)  # vertical
        d.polygon([(x-s, y), (x, y-s*0.28), (x+s, y), (x, y+s*0.28)], fill=c)  # horizontal
        # tiny centre highlight
        d.ellipse([x-2, y-2, x+2, y+2], fill=(255,255,255,255))
    # soft glow then crisp sparkle, pasted onto RGB frame
    glow = base.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(6))
    img.paste(glow, (0, 0), glow)
    img.paste(base, (0, 0), base)

def intro_frame():
    img = bg()
    d = ImageDraw.Draw(img)
    f_eyebrow = font(BASK, 40)
    f_big = font(DIDOT, 96)
    f_sub = font(BASK, 42, index=2)  # italic-ish
    # radiant sun motif up top
    draw_sun(img, W//2, 360, r=72)
    # eyebrow
    eb = "P I C K   A   C A R D"
    w = d.textlength(eb, font=f_eyebrow)
    d.text(((W-w)/2, 540), eb, font=f_eyebrow, fill=GOLD)
    y = draw_center(d, "Screenshot to reveal", f_big, 630, CREAM)
    y = draw_center(d, "your angel number", f_big, y+4, CREAM)
    draw_center(d, "Take a breath. Trust the one you land on.", f_sub, y+50, (200,210,220))
    draw_sparkles(img, [(190,560,12),(900,640,14),(150,1120,11),(930,1180,13),(540,1320,12)])
    return img

def outro_frame():
    img = bg()
    d = ImageDraw.Draw(img)
    f_big = font(DIDOT, 76)
    f_sub = font(BASK, 44)
    f_brand = font(DIDOT, 64)
    draw_sun(img, W//2, 360, r=72)
    y = draw_center(d, "Whatever you landed on", f_big, 560, CREAM)
    y = draw_center(d, "is your message today", f_big, y+4, CREAM)
    draw_center(d, "i am ONE with", f_brand, y+70, GOLD)
    draw_center(d, "Comment your number below — follow for your daily card", f_sub, y+190, (200,210,220))
    draw_sparkles(img, [(180,640,12),(910,700,13),(160,1180,11),(920,1240,12)])
    return img

def main():
    cards = []
    for n in ORDER:
        p = os.path.join(CARD_DIR, f"{n}.png")
        if os.path.exists(p): cards.append(p)
    print(f"Using {len(cards)} cards")

    writer = imageio_ffmpeg.write_frames(
        OUT, (W, H), fps=FPS, codec="libx264", quality=6,
        macro_block_size=8, pix_fmt_in="rgb24", pix_fmt_out="yuv420p")
    writer.send(None)

    import numpy as np
    def hold(img, secs):
        arr = np.asarray(img.convert("RGB"), dtype="uint8")
        for _ in range(int(secs*FPS)):
            writer.send(arr)

    # pre-render each card frame once (expensive), then reuse
    import numpy as np, random
    rendered = {c: np.asarray(card_frame(c).convert("RGB"), dtype="uint8") for c in cards}

    # build shuffled deck: 7 copies of each card, mixed
    COPIES = 7
    FRAMES_PER_CARD = 2   # ~0.067s each -> fast, organic screenshot
    deck = cards * COPIES
    random.seed()
    random.shuffle(deck)
    # avoid the same card twice in a row where possible
    for i in range(1, len(deck)):
        if deck[i] == deck[i-1]:
            for j in range(i+1, len(deck)):
                if deck[j] != deck[i-1]:
                    deck[i], deck[j] = deck[j], deck[i]
                    break

    # intro 2.4s
    hold(intro_frame(), 2.4)
    # fast shuffled flash
    for c in deck:
        arr = rendered[c]
        for _ in range(FRAMES_PER_CARD):
            writer.send(arr)
    # outro 3.0s
    hold(outro_frame(), 3.0)
    writer.close()
    print(f"Deck: {len(deck)} card flashes ({COPIES} x {len(cards)})")
    print("WROTE", OUT)

if __name__ == "__main__":
    main()
