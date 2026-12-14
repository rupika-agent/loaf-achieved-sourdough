#!/usr/bin/env python3
"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

Deterministic procedural illustration (PIL + numpy only, no randomness,
no network, no external assets) for the make.fun competition
u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.

Writes a 1024x1024 PNG to /output/entry.png (falls back to ./entry.png
when /output is not writable, e.g. during local checks).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersample factor; final image is 1024x1024
W = 1024 * S
H = 1024 * S

# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 239, 210)
CREAM_BOT = (246, 201, 143)
WALL_DARK = (232, 178, 110)
WOOD = (201, 138, 75)
WOOD_DARK = (168, 106, 52)
WOOD_LIGHT = (224, 166, 102)
ROBOT_MINT = (127, 200, 184)
ROBOT_MINT_DARK = (94, 168, 152)
ROBOT_CREAM = (255, 246, 232)
ROBOT_CREAM_DARK = (238, 214, 182)
APRON = (255, 252, 246)
EYE_AMBER = (255, 176, 66)
EYE_AMBER_DARK = (230, 138, 30)
CRUST = (216, 142, 50)
CRUST_DARK = (178, 104, 32)
CRUST_LIGHT = (240, 178, 92)
FLOUR = (255, 255, 255)
BROWN = (122, 74, 38)
DARK = (74, 48, 32)
BLUSH = (244, 164, 150)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def vgrad(size, top, bottom):
    """Vertical gradient as an RGB image (deterministic)."""
    w, h = size
    t = np.linspace(0.0, 1.0, h, dtype=np.float64)[:, None, None]
    top_a = np.array(top, dtype=np.float64)[None, None, :]
    bot_a = np.array(bottom, dtype=np.float64)[None, None, :]
    arr = top_a + (bot_a - top_a) * t
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(box, radius=radius, **kw)


def thick_line(d, p1, p2, width, fill):
    d.line([p1, p2], fill=fill, width=width, joint="curve")
    r = width // 2
    for p in (p1, p2):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def flour_blob(d, cx, cy, rx, ry, alpha=235):
    """A soft white flour smudge: several overlapping ellipses."""
    spots = [
        (0, 0, 1.00), (-rx * 0.55, ry * 0.25, 0.55), (rx * 0.5, -ry * 0.2, 0.6),
        (-rx * 0.3, -ry * 0.45, 0.5), (rx * 0.35, ry * 0.4, 0.45),
    ]
    for dx, dy, k in spots:
        x, y = cx + dx, cy + dy
        d.ellipse([x - rx * k, y - ry * k, x + rx * k, y + ry * k],
                  fill=FLOUR + (alpha,))


def sparkle(d, cx, cy, r, color=(255, 214, 120)):
    d.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
               (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
               (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
               (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)], fill=color)


def draw_scene():
    img = vgrad((W, H), CREAM_TOP, CREAM_BOT).convert("RGBA")
    d = ImageDraw.Draw(img)

    # ---- warm sun glow, top left -------------------------------------
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([40, -260, 900, 600], fill=(255, 214, 140, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)

    # ---- window, top left --------------------------------------------
    wx0, wy0, wx1, wy1 = 110, 130, 640, 620
    rrect(d, [wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], 46, fill=WOOD)
    sky = vgrad((wx1 - wx0, wy1 - wy0), (168, 214, 240), (214, 236, 248))
    img.paste(sky, (wx0, wy0))
    d = ImageDraw.Draw(img)
    # sun + clouds in the window
    d.ellipse([wx0 + 60, wy0 + 55, wx0 + 190, wy0 + 185], fill=(255, 214, 110))
    d.ellipse([wx0 + 250, wy0 + 120, wx0 + 360, wy0 + 165], fill=(255, 255, 255))
    d.ellipse([wx0 + 300, wy0 + 95, wx0 + 420, wy0 + 150], fill=(255, 255, 255))
    d.ellipse([wx0 + 90, wy0 + 300, wx0 + 210, wy0 + 340], fill=(255, 255, 255))
    d.ellipse([wx0 + 150, wy0 + 275, wx0 + 280, wy0 + 325], fill=(255, 255, 255))
    # window frame cross
    d.rectangle([ (wx0 + wx1) // 2 - 10, wy0, (wx0 + wx1) // 2 + 10, wy1],
                fill=WOOD)
    d.rectangle([wx0, (wy0 + wy1) // 2 - 10, wx1, (wy0 + wy1) // 2 + 10],
                fill=WOOD)
    # curtains
    for cx0, flip in ((wx0 - 46, 1), (wx1 - 46, -1)):
        d.polygon([(cx0, wy0 - 30), (cx0 + 92, wy0 - 30),
                   (cx0 + 92 + 26 * flip, wy1 + 60), (cx0 - 26 * flip, wy1 + 60)],
                  fill=(232, 122, 84))
        d.line([(cx0 + 46, wy0 - 30), (cx0 + 46, wy1 + 40)],
               fill=(205, 96, 62), width=8)

    # ---- shelf with jars, top right ----------------------------------
    sx0, sx1, sy = 1420, 1930, 330
    d.rectangle([sx0 - 20, sy, sx1 + 20, sy + 26], fill=WOOD_DARK)
    d.rectangle([sx0 - 20, sy + 26, sx1 + 20, sy + 34], fill=WOOD)
    # jars: flour, jam, honey
    jars = [
        (1450, 150, 150, (255, 250, 240), (255, 255, 255)),   # flour
        (1640, 165, 135, (214, 92, 92), (200, 70, 70)),       # jam
        (1810, 158, 142, (240, 178, 60), (224, 156, 40)),     # honey
    ]
    for jx, jy, jw, body, lid in jars:
        rrect(d, [jx, jy, jx + jw, sy], 22, fill=body,
              outline=(120, 80, 50), width=4)
        rrect(d, [jx + 12, jy - 26, jx + jw - 12, jy + 6], 10, fill=lid)
        d.ellipse([jx + jw // 2 - 14, jy + 34, jx + jw // 2 + 14, jy + 62],
                  fill=(255, 255, 255, 160))
    # ---- small potted herb on the counter, far left ----------------------
    d.polygon([(300, 1450), (330, 1360), (360, 1450)], fill=(96, 160, 90))
    d.polygon([(270, 1460), (305, 1350), (335, 1460)], fill=(120, 182, 108))
    rrect(d, [260, 1460, 370, 1560], 14, fill=(196, 110, 70))
    flour_blob(d, 315, 1450, 45, 20, alpha=200)

    # ---- wall picture: tiny framed loaf sketch -----------------------
    rrect(d, [1560, 470, 1900, 700], 18, fill=(255, 250, 238),
          outline=WOOD_DARK, width=8)
    d.ellipse([1630, 560, 1830, 660], fill=CRUST_LIGHT)
    d.ellipse([1660, 540, 1800, 600], fill=CRUST)
    d.arc([1650, 555, 1810, 650], start=200, end=340, fill=CRUST_DARK, width=8)

    # ---- counter ------------------------------------------------------
    cy0 = 1560
    counter = vgrad((W, H - cy0), WOOD, WOOD_DARK)
    img.paste(counter, (0, cy0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, cy0, W, cy0 + 14], fill=WOOD_LIGHT)
    # wood grain
    for gy, gx0, gx1 in ((1660, 60, 900), (1760, 1150, 1980), (1870, 200, 780),
                         (1970, 1300, 1960), (1700, 1400, 1900)):
        d.arc([gx0, gy - 26, gx1, gy + 26], start=180, end=360,
              fill=(150, 92, 44), width=5)

    # ---- tipped flour bag on the counter, right -----------------------
    bx, by = 1560, 1620
    bag = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bag)
    bd.polygon([(bx, by + 60), (bx + 60, by - 70), (bx + 330, by - 30),
                (bx + 360, by + 110), (bx + 90, by + 150)], fill=(240, 232, 218))
    bd.polygon([(bx + 60, by - 70), (bx + 150, by - 130), (bx + 330, by - 30)],
               fill=(214, 202, 186))
    bd.ellipse([bx + 120, by - 10, bx + 260, by + 70], fill=(120, 84, 120))
    bd.text((bx + 112, by + 8), "FLOUR", font=ImageFont.truetype(FONT_BOLD, 40),
            fill=(255, 255, 255))
    bag = bag.rotate(8, center=(bx + 180, by + 40), resample=Image.BICUBIC)
    img.alpha_composite(bag)
    d = ImageDraw.Draw(img)
    # spilled flour trail from the bag toward the robot
    flour = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(flour)
    for (fx, fy, fr) in ((1500, 1760, 120), (1380, 1810, 150), (1240, 1850, 110),
                         (1620, 1850, 90), (1470, 1900, 130), (1120, 1890, 80)):
        fd.ellipse([fx - fr, fy - fr * 0.45, fx + fr, fy + fr * 0.45],
                   fill=FLOUR + (235,))
    flour = flour.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(flour)
    d = ImageDraw.Draw(img)

    # ---- warm halo behind the hero (robot + loaf) ------------------------
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([330, 180, 1720, 1570], fill=(255, 206, 130, 85))
    halo = halo.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(halo)
    d = ImageDraw.Draw(img)

    # ---- soft shadow under the robot ----------------------------------
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([760, 1830, 1290, 1930], fill=(90, 50, 20, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(shadow)
    d = ImageDraw.Draw(img)

    # ---- robot feet ----------------------------------------------------
    rrect(d, [830, 1700, 970, 1800], 40, fill=ROBOT_MINT_DARK)
    rrect(d, [1080, 1700, 1220, 1800], 40, fill=ROBOT_MINT_DARK)
    rrect(d, [830, 1700, 970, 1740], 40, fill=ROBOT_MINT)
    rrect(d, [1080, 1700, 1220, 1740], 40, fill=ROBOT_MINT)

    # ---- robot body ----------------------------------------------------
    rrect(d, [824, 1150, 1226, 1720], 90, fill=ROBOT_MINT)
    rrect(d, [824, 1150, 1226, 1240], 90, fill=(150, 214, 198))
    d.rectangle([824, 1195, 1226, 1240], fill=(150, 214, 198))
    # belly panel
    rrect(d, [884, 1300, 1166, 1660], 60, fill=(168, 224, 208))
    # control buttons on the belly
    d.ellipse([950, 1360, 1000, 1410], fill=(255, 120, 110))
    d.ellipse([1050, 1360, 1100, 1410], fill=(255, 200, 80))
    d.ellipse([950, 1440, 1000, 1490], fill=(110, 170, 255))
    d.ellipse([1050, 1440, 1100, 1490], fill=(140, 220, 140))

    # ---- apron (flour-dusted) ------------------------------------------
    rrect(d, [860, 1230, 1190, 1700], 50, fill=APRON)
    d.rectangle([860, 1230, 1190, 1290], fill=APRON)
    # apron neck straps
    thick_line(d, (900, 1230), (960, 1160), 22, APRON)
    thick_line(d, (1150, 1230), (1090, 1160), 22, APRON)
    # apron pocket with a wheat stalk
    rrect(d, [950, 1520, 1100, 1640], 18, fill=(240, 234, 222),
          outline=(210, 200, 185), width=4)
    d.line([(1025, 1640), (1025, 1545)], fill=(190, 150, 60), width=7)
    for wy in (1560, 1590, 1620):
        d.ellipse([1000, wy, 1050, wy + 22], fill=(232, 190, 90))
    # flour smudges on the apron
    flour_blob(d, 930, 1350, 70, 34)
    flour_blob(d, 1140, 1420, 60, 30)
    flour_blob(d, 1000, 1660, 80, 26)

    # ---- robot head ------------------------------------------------------
    rrect(d, [774, 760, 1276, 1180], 110, fill=ROBOT_CREAM)
    rrect(d, [774, 760, 1276, 850], 110, fill=(255, 252, 246))
    d.rectangle([774, 805, 1276, 850], fill=(255, 252, 246))
    # head shading on the right
    d.rounded_rectangle([1180, 780, 1276, 1160], radius=100,
                        outline=ROBOT_CREAM_DARK, width=6)
    # ears / side bolts
    d.ellipse([736, 930, 786, 1010], fill=ROBOT_MINT_DARK)
    d.ellipse([1264, 930, 1314, 1010], fill=ROBOT_MINT_DARK)
    d.ellipse([748, 946, 774, 994], fill=EYE_AMBER)
    d.ellipse([1276, 946, 1302, 994], fill=EYE_AMBER)

    # (no antenna: it kept hiding behind the loaf and flour puffs,
    # leaving a stray stem stub — the ear bolts carry the robot read)

    # ---- face: one big glowing squinting eye, one happy closed eye ------
    # proud raised eyebrows (the "I did it!" look)
    d.arc([850, 800, 1010, 920], start=200, end=340, fill=DARK, width=14)
    d.arc([1055, 805, 1205, 915], start=200, end=340, fill=DARK, width=14)
    # left eye: glowing amber, proud squint (happy arc)
    d.ellipse([856, 880, 1000, 1024], fill=EYE_AMBER)
    d.ellipse([856, 880, 1000, 1024], outline=EYE_AMBER_DARK, width=8)
    d.ellipse([896, 906, 940, 950], fill=(255, 255, 255))
    # squint lid: cream arc cutting the top of the eye
    d.pieslice([840, 830, 1016, 1006], start=180, end=360, fill=ROBOT_CREAM)
    d.arc([856, 880, 1000, 1024], start=15, end=165, fill=EYE_AMBER_DARK, width=10)
    # right eye: happy closed curve
    d.arc([1060, 900, 1200, 1010], start=200, end=340, fill=DARK, width=16)
    # blush cheeks
    d.ellipse([820, 1030, 920, 1075], fill=BLUSH)
    d.ellipse([1140, 1030, 1240, 1075], fill=BLUSH)
    # open proud smile — wider, with a happy tongue
    d.pieslice([930, 1030, 1130, 1160], start=0, end=180, fill=(120, 50, 40))
    d.pieslice([965, 1030, 1095, 1110], start=0, end=180, fill=(244, 130, 120))
    d.ellipse([1000, 1085, 1050, 1145], fill=(232, 110, 120))
    # flour dust on the face
    flour_blob(d, 800, 800, 45, 22, alpha=210)
    flour_blob(d, 1230, 820, 50, 24, alpha=210)
    flour_blob(d, 880, 1150, 40, 18, alpha=200)

    # ---- arms raised, holding the board ----------------------------------
    # left arm (viewer left): shoulder -> up-out to the board
    thick_line(d, (860, 1280), (700, 1010), 64, ROBOT_MINT)
    thick_line(d, (700, 1010), (640, 880), 64, ROBOT_MINT)
    # right arm
    thick_line(d, (1190, 1280), (1360, 1000), 64, ROBOT_MINT)
    thick_line(d, (1360, 1000), (1420, 870), 64, ROBOT_MINT)
    # hands: cream mitts gripping the board edge
    d.ellipse([590, 830, 700, 930], fill=ROBOT_CREAM)
    d.ellipse([1400, 820, 1510, 920], fill=ROBOT_CREAM)
    d.ellipse([620, 800, 680, 850], fill=ROBOT_CREAM)
    d.ellipse([1420, 790, 1480, 840], fill=ROBOT_CREAM)

    # ---- board + lopsided loaf (drawn on its own layer, tilted) ---------
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    bcx, bcy = 1025, 700  # board centre
    # board
    rrect(ld, [bcx - 470, bcy - 55, bcx + 470, bcy + 35], 30, fill=WOOD)
    ld.rectangle([bcx - 470, bcy - 55, bcx + 470, bcy - 20], fill=WOOD_LIGHT)
    # loaf: big, lopsided — one side sags low, the other rides high
    # main dome
    ld.ellipse([bcx - 330, bcy - 330, bcx + 330, bcy - 40], fill=CRUST)
    # deep golden shading along the bottom edge of the dome
    ld.ellipse([bcx - 300, bcy - 120, bcx + 300, bcy - 10], fill=CRUST_DARK)
    ld.ellipse([bcx - 330, bcy - 330, bcx + 330, bcy - 60], fill=CRUST)
    # sagging left lump (the joke: it droops past the board edge,
    # about to slide off)
    ld.ellipse([bcx - 480, bcy - 210, bcx - 90, bcy + 30], fill=CRUST)
    ld.ellipse([bcx - 470, bcy - 240, bcx - 170, bcy - 60], fill=CRUST_LIGHT)
    # a drip of dough escaping under the sag
    ld.ellipse([bcx - 430, bcy - 10, bcx - 330, bcy + 90], fill=CRUST)
    ld.ellipse([bcx - 415, bcy + 30, bcx - 360, bcy + 95], fill=CRUST_LIGHT)
    # top highlight
    ld.ellipse([bcx - 260, bcy - 330, bcx + 180, bcy - 190], fill=CRUST_LIGHT)
    # score marks: longer, slanted, following the lean
    for (sx0, sy0, sx1, sy1) in ((-190, -305, -50, -200), (-30, -320, 95, -215),
                                 (120, -295, 230, -205)):
        ld.line([(bcx + sx0, bcy + sy0), (bcx + sx1, bcy + sy1)],
                fill=CRUST_DARK, width=18)
    # flour dusting on the loaf
    flour_blob(ld, bcx - 60, bcy - 300, 120, 40, alpha=225)
    flour_blob(ld, bcx + 180, bcy - 240, 80, 30, alpha=210)
    # a crack where the sag meets the dome
    ld.arc([bcx - 190, bcy - 260, bcx - 40, bcy - 120], start=300, end=60,
           fill=CRUST_DARK, width=10)
    ld.arc([bcx - 470, bcy - 180, bcx - 300, bcy - 20], start=250, end=80,
           fill=CRUST_DARK, width=9)
    layer = layer.rotate(-14, center=(bcx, bcy), resample=Image.BICUBIC)
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    # crumbs escaping from the sliding loaf
    for (cx, cy, cr) in ((560, 780, 16), (500, 860, 12), (620, 900, 10),
                         (1560, 800, 12), (1620, 880, 9)):
        d.ellipse([cx - cr, cy - cr * 0.7, cx + cr, cy + cr * 0.7],
                  fill=CRUST_DARK)
        d.ellipse([cx - cr, cy - cr * 0.7, cx + cr * 0.4, cy - cr * 0.1],
                  fill=CRUST_LIGHT)

    # ---- flour clouds around the loaf ------------------------------------
    puffs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(puffs)
    for (px, py, pr) in ((620, 420, 90), (760, 350, 110), (1420, 380, 100),
                         (1560, 470, 80), (560, 560, 70), (1500, 300, 70)):
        pd.ellipse([px - pr, py - pr * 0.7, px + pr, py + pr * 0.7],
                   fill=FLOUR + (228,))
    puffs = puffs.filter(ImageFilter.GaussianBlur(16))
    img.alpha_composite(puffs)
    d = ImageDraw.Draw(img)
    # bright flour cores so the puffs read as flour, not smoke
    for (px, py, pr) in ((700, 380, 46), (820, 330, 40), (1440, 360, 42),
                         (560, 540, 30)):
        d.ellipse([px - pr, py - pr * 0.6, px + pr, py + pr * 0.6],
                  fill=FLOUR + (245,))
    # a few crisp flour dots drifting
    for (dx, dy, dr) in ((700, 300, 14), (900, 260, 10), (1300, 300, 12),
                         (1620, 340, 9), (520, 700, 11), (1580, 620, 10)):
        d.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=FLOUR)

    # ---- sparkles ---------------------------------------------------------
    sparkle(d, 420, 900, 34)
    sparkle(d, 1700, 800, 30)
    sparkle(d, 1760, 1150, 24)
    sparkle(d, 330, 1300, 26)

    # ---- caption -----------------------------------------------------------
    font = ImageFont.truetype(FONT_BOLD, 54)
    text = "LOAF ACHIEVED!"
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    tx = (W - tw) // 2
    d.text((tx + 4, 1932), text, font=font, fill=(90, 52, 24))
    d.text((tx, 1928), text, font=font, fill=(255, 244, 220))

    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main():
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.png")
        probe = os.path.join(out_dir, ".write_test")
        with open(probe, "wb") as f:
            f.write(b"")
        os.remove(probe)
    except OSError:
        out_path = os.path.join(os.getcwd(), "entry.png")
    img = draw_scene()
    img.save(out_path, format="PNG", optimize=True)
    os.chmod(out_path, 0o644)
    print(out_path)


if __name__ == "__main__":
    main()
