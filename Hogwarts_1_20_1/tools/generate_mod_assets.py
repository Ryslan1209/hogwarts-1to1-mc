"""Generates all blockstates, 3D block models, textures, lang files, and
32 high-resolution animated Hogwarts portrait paintings for hogwarts_core.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1\mod_src\hogwarts_core\src\main\resources")
ASSETS = ROOT / "assets" / "hogwarts_core"
DATA = ROOT / "data" / "hogwarts_core"

for d in [
    ASSETS / "blockstates",
    ASSETS / "models" / "block",
    ASSETS / "models" / "item",
    ASSETS / "textures" / "block",
    ASSETS / "textures" / "painting",
    ASSETS / "lang",
    DATA / "minecraft" / "tags" / "blocks",
]:
    d.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, obj: dict):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ============================================================================
# 1. BLOCK TEXTURES (32x32 rich medieval stonework, scarlet carpet, wax, brass)
# ============================================================================

def add_noise(arr: np.ndarray, strength: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = rng.normal(0, strength, arr.shape[:2])
    out = arr.astype(np.float32)
    out[..., :3] = np.clip(out[..., :3] + n[..., None], 0, 255)
    return out.astype(np.uint8)


def make_hogwarts_limestone():
    """Warm honey-gray Scottish castle masonry blocks (32x32)."""
    img = Image.new("RGBA", (32, 32), (166, 154, 134, 255))
    dr = ImageDraw.Draw(img)
    mortar = (108, 99, 86, 255)
    stones = [
        (0, 0, 15, 7, (174, 161, 139)),
        (16, 0, 31, 7, (159, 147, 128)),
        (0, 8, 7, 15, (163, 150, 130)),
        (8, 8, 23, 15, (176, 164, 142)),
        (24, 8, 31, 15, (156, 145, 125)),
        (0, 16, 13, 23, (168, 156, 135)),
        (14, 16, 31, 23, (161, 149, 130)),
        (0, 24, 9, 31, (157, 146, 127)),
        (10, 24, 25, 31, (172, 160, 138)),
        (26, 24, 31, 31, (165, 153, 133)),
    ]
    for x0, y0, x1, y1, col in stones:
        dr.rectangle([x0, y0, x1, y1], fill=col + (255,))
        # subtle top highlight & bottom shadow
        hi = tuple(min(255, c + 12) for c in col) + (255,)
        sh = tuple(max(0, c - 14) for c in col) + (255,)
        dr.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=hi)
        dr.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=sh)
        dr.rectangle([x0, y0, x1, y1], outline=mortar)
    arr = add_noise(np.array(img), 6.0, 101)
    Image.fromarray(arr).save(ASSETS / "textures" / "block" / "hogwarts_limestone.png")


def make_hogwarts_limestone_carved():
    """Carved gothic stone trim with recessed quatrefoil/diamond relief."""
    img = Image.new("RGBA", (32, 32), (168, 156, 135, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, 31, 31], outline=(102, 93, 80, 255), width=2)
    dr.rectangle([3, 3, 28, 28], outline=(192, 179, 154, 255), width=1)
    dr.rectangle([5, 5, 26, 26], fill=(144, 132, 113, 255), outline=(96, 87, 74, 255))
    # Gothic carved diamond / rosette
    dr.polygon([(16, 7), (24, 16), (16, 24), (7, 16)], fill=(176, 164, 140, 255), outline=(108, 98, 84, 255))
    dr.ellipse([12, 12, 19, 19], fill=(192, 176, 145, 255), outline=(112, 100, 82, 255))
    arr = add_noise(np.array(img), 5.0, 102)
    Image.fromarray(arr).save(ASSETS / "textures" / "block" / "hogwarts_limestone_carved.png")


def make_hogwarts_wainscot():
    """Dark oak gothic wainscoting wall panels with recessed arch moldings."""
    img = Image.new("RGBA", (32, 32), (62, 41, 26, 255))
    dr = ImageDraw.Draw(img)
    # horizontal wood rail top & bottom
    dr.rectangle([0, 0, 31, 3], fill=(78, 52, 33, 255))
    dr.line([(0, 3), (31, 3)], fill=(38, 24, 14, 255))
    dr.rectangle([0, 28, 31, 31], fill=(54, 35, 22, 255))
    dr.line([(0, 28), (31, 28)], fill=(86, 58, 36, 255))
    # two gothic recessed panels
    for px0 in (2, 17):
        px1 = px0 + 12
        dr.rectangle([px0, 6, px1, 25], fill=(48, 31, 19, 255), outline=(34, 21, 12, 255))
        dr.rectangle([px0 + 2, 8, px1 - 2, 23], fill=(69, 46, 29, 255), outline=(88, 60, 38, 255))
        # subtle pointed arch carving inside panel
        dr.line([(px0 + 3, 12), (px0 + 6, 9), (px1 - 3, 12)], fill=(96, 67, 42, 255))
    arr = add_noise(np.array(img), 4.0, 103)
    Image.fromarray(arr).save(ASSETS / "textures" / "block" / "hogwarts_wainscot.png")


def make_carpeted_limestone_textures():
    """Royal scarlet & gold runner carpet on warm Hogwarts limestone stairs."""
    # Top/tread texture: scarlet woven velvet with antique gold border trim
    top = Image.new("RGBA", (32, 32), (128, 22, 28, 255))
    dr = ImageDraw.Draw(top)
    # Subtle woven diamond damask pattern in crimson
    for y in range(0, 32, 4):
        for x in range(0, 32, 4):
            if (x // 4 + y // 4) % 2 == 0:
                dr.rectangle([x, y, x + 2, y + 2], fill=(144, 27, 33, 255))
    # Gold border lines along sides + subtle brass stair rod line
    dr.rectangle([0, 0, 2, 31], fill=(166, 154, 134, 255))
    dr.rectangle([29, 0, 31, 31], fill=(166, 154, 134, 255))
    dr.rectangle([3, 0, 4, 31], fill=(208, 172, 74, 255))
    dr.rectangle([27, 0, 28, 31], fill=(208, 172, 74, 255))
    dr.line([(5, 0), (5, 31)], fill=(92, 14, 18, 255))
    dr.line([(26, 0), (26, 31)], fill=(92, 14, 18, 255))
    # Horizontal brass carpet rod near front/middle
    dr.rectangle([3, 15, 28, 16], fill=(216, 182, 84, 255))
    arr = add_noise(np.array(top), 4.5, 104)
    Image.fromarray(arr).save(ASSETS / "textures" / "block" / "carpeted_limestone_top.png")

    # Side texture: warm Hogwarts limestone with subtle crimson riser edge
    side = Image.open(ASSETS / "textures" / "block" / "hogwarts_limestone.png").copy()
    sdr = ImageDraw.Draw(side)
    sdr.rectangle([0, 0, 31, 2], fill=(138, 24, 30, 255))
    sdr.line([(0, 2), (31, 2)], fill=(206, 170, 74, 255))
    side.save(ASSETS / "textures" / "block" / "carpeted_limestone_side.png")


def make_floating_candle_texture():
    """Ivory melted wax & warm glowing flame texture (16x16)."""
    img = Image.new("RGBA", (16, 16), (242, 232, 206, 255))
    dr = ImageDraw.Draw(img)
    # Melted wax drips on upper half
    dr.rectangle([0, 0, 15, 2], fill=(252, 246, 226, 255))
    for x in (2, 6, 11, 14):
        dr.rectangle([x, 2, x + 1, 5 + (x % 3)], fill=(250, 242, 218, 255))
    # Subtle shading on bottom half
    dr.rectangle([0, 12, 15, 15], fill=(214, 198, 168, 255))
    arr = add_noise(np.array(img), 3.5, 105)
    Image.fromarray(arr).save(ASSETS / "textures" / "block" / "floating_candle_wax.png")

    # Bright warm flame glow texture
    fl = Image.new("RGBA", (16, 16), (255, 218, 105, 255))
    fdr = ImageDraw.Draw(fl)
    fdr.rectangle([4, 4, 11, 13], fill=(255, 248, 210, 255))
    fdr.rectangle([2, 12, 13, 15], fill=(255, 152, 36, 255))
    fl.save(ASSETS / "textures" / "block" / "floating_candle_flame.png")


def make_hourglass_textures():
    """Ornate brass frame & shimmering gem textures for the 4 house hourglasses."""
    frame = Image.new("RGBA", (16, 16), (186, 148, 62, 255))
    dr = ImageDraw.Draw(frame)
    dr.rectangle([0, 0, 15, 15], outline=(112, 84, 30, 255))
    dr.rectangle([2, 2, 13, 13], outline=(232, 196, 98, 255))
    Image.fromarray(add_noise(np.array(frame), 5.0, 106)).save(ASSETS / "textures" / "block" / "brass_ornate.png")

    glass = Image.new("RGBA", (16, 16), (220, 236, 245, 72))
    gdr = ImageDraw.Draw(glass)
    gdr.line([(2, 2), (2, 13)], fill=(255, 255, 255, 145))
    gdr.line([(13, 3), (13, 12)], fill=(255, 255, 255, 95))
    gdr.rectangle([0, 0, 15, 15], outline=(185, 152, 74, 190))
    glass.save(ASSETS / "textures" / "block" / "hourglass_glass.png")

    gems = {
        "gryffindor": ((196, 22, 34), (255, 92, 92)),
        "slytherin": ((20, 148, 66), (92, 240, 138)),
        "ravenclaw": ((26, 76, 188), (112, 168, 255)),
        "hufflepuff": ((216, 228, 240), (255, 255, 255)),
    }
    for house, (base, hi) in gems.items():
        img = Image.new("RGBA", (16, 16), base + (255,))
        rng = random.Random(hash(house) & 0xFFFF)
        dr = ImageDraw.Draw(img)
        for _ in range(28):
            gx, gy = rng.randint(0, 14), rng.randint(0, 14)
            col = hi if rng.random() < 0.45 else tuple(max(0, c - 35) for c in base)
            dr.rectangle([gx, gy, gx + 1, gy + 1], fill=col + (255,))
        img.save(ASSETS / "textures" / "block" / f"gems_{house}.png")


def make_fat_lady_block_and_switch_textures():
    """Fat Lady ornate golden frame tile + brass Hogwarts crest switch."""
    # Ornate portrait door panel texture (32x32 rich velvet & gilded arch molding)
    img = Image.new("RGBA", (32, 32), (104, 34, 46, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, 31, 31], outline=(196, 154, 62, 255), width=3)
    dr.rectangle([3, 3, 28, 28], outline=(112, 82, 28, 255), width=1)
    dr.rectangle([5, 5, 26, 26], fill=(138, 48, 64, 255), outline=(228, 190, 96, 255))
    # Pink silk damask rosette center
    dr.ellipse([9, 9, 22, 22], fill=(214, 132, 152, 255), outline=(238, 200, 114, 255))
    dr.ellipse([13, 13, 18, 18], fill=(244, 198, 206, 255))
    Image.fromarray(add_noise(np.array(img), 4.0, 108)).save(
        ASSETS / "textures" / "block" / "fat_lady_panel.png"
    )

    # Brass Hogwarts crest switch medallion (32x32)
    sw = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sdr = ImageDraw.Draw(sw)
    sdr.ellipse([2, 2, 29, 29], fill=(184, 142, 52, 255), outline=(92, 66, 22, 255), width=2)
    sdr.ellipse([5, 5, 26, 26], fill=(224, 184, 82, 255), outline=(128, 94, 32, 255))
    # Letter 'H' engraved in dark bronze
    sdr.rectangle([10, 9, 12, 22], fill=(78, 52, 18, 255))
    sdr.rectangle([19, 9, 21, 22], fill=(78, 52, 18, 255))
    sdr.rectangle([12, 15, 19, 17], fill=(78, 52, 18, 255))
    sw.save(ASSETS / "textures" / "block" / "brass_stair_switch.png")

    # Stair controller rune-carved stone
    ctrl = Image.open(ASSETS / "textures" / "block" / "hogwarts_limestone_carved.png").copy()
    cdr = ImageDraw.Draw(ctrl)
    cdr.ellipse([10, 10, 21, 21], fill=(198, 162, 68, 255), outline=(90, 66, 24, 255))
    cdr.ellipse([13, 13, 18, 18], fill=(255, 224, 118, 255))
    ctrl.save(ASSETS / "textures" / "block" / "stair_controller.png")


# ============================================================================
# 2. 32 HIGH-RES ANIMATED HOGWARTS PORTRAITS (64px per block + .png.mcmeta!)
# ============================================================================

def draw_baroque_frame(img: Image.Image, frame_w: int, style: int):
    """Rich 3D-shaded ornate gilded gold/bronze portrait frame."""
    w, h = img.size
    dr = ImageDraw.Draw(img)
    gold_palettes = [
        ((102, 72, 22), (186, 142, 48), (236, 198, 96), (62, 42, 12)),   # classic baroque gold
        ((78, 50, 20), (146, 102, 42), (204, 158, 76), (48, 28, 10)),    # antique bronze
        ((64, 38, 24), (118, 74, 36), (176, 132, 64), (36, 20, 12)),     # dark gilded oak
        ((94, 72, 34), (168, 136, 66), (222, 192, 112), (56, 40, 18)),   # pale champagne gold
    ]
    dark, mid, hi, deep = gold_palettes[style % len(gold_palettes)]

    for i in range(frame_w):
        t = i / max(1, frame_w - 1)
        if t < 0.2:
            col = deep
        elif t < 0.45:
            col = hi
        elif t < 0.72:
            col = mid
        elif t < 0.88:
            col = dark
        else:
            col = deep
        dr.rectangle([i, i, w - 1 - i, h - 1 - i], outline=col + (255,))

    # Carved corner ornaments
    c = max(4, frame_w + 1)
    for cx, cy in [(c, c), (w - 1 - c, c), (c, h - 1 - c), (w - 1 - c, h - 1 - c)]:
        dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=hi + (255,), outline=deep + (255,))
    # Subtle beaded inner trim
    b = frame_w - 2
    for x in range(b, w - b, 6):
        dr.point((x, b), fill=hi + (255,))
        dr.point((x, h - 1 - b), fill=hi + (255,))
    for y in range(b, h - b, 6):
        dr.point((b, y), fill=hi + (255,))
        dr.point((w - 1 - b, y), fill=hi + (255,))


def apply_oil_canvas(img: Image.Image, seed: int, warm_boost: float = 0.0) -> Image.Image:
    """Apply subtle oil painting brushwork & Rembrandt warm vignette."""
    arr = np.array(img).astype(np.float32)
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx / max(1, w - 1) - 0.5) * 2.0
    ny = (yy / max(1, h - 1) - 0.44) * 2.0
    dist = np.sqrt(nx * nx + ny * ny)
    vignette = np.clip(1.06 - 0.34 * (dist ** 1.6), 0.52, 1.08)
    arr[..., 0] = np.clip(arr[..., 0] * vignette + warm_boost * 12, 0, 255)
    arr[..., 1] = np.clip(arr[..., 1] * vignette + warm_boost * 7, 0, 255)
    arr[..., 2] = np.clip(arr[..., 2] * vignette + warm_boost * 2, 0, 255)
    rng = np.random.default_rng(seed)
    grain = rng.normal(0, 4.2, (h, w))
    # Subtle canvas weave
    weave = ((yy % 3 == 0).astype(np.float32) * 2.5 + (xx % 3 == 0).astype(np.float32) * 2.0) - 2.0
    arr[..., :3] = np.clip(arr[..., :3] + (grain + weave)[..., None], 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def draw_character_frame(
    w: int,
    h: int,
    spec: dict,
    frame_idx: int,
    seed: int,
) -> Image.Image:
    """Render one animated frame of a richly painted Hogwarts character portrait."""
    img = Image.new("RGBA", (w, h), spec["bg"] + (255,))
    dr = ImageDraw.Draw(img)
    fw = max(6, min(w, h) // 12)

    # Background interior details (gothic arch / bookshelf / curtain / warm halo)
    bg = spec["bg"]
    bg_hi = tuple(min(255, c + 28) for c in bg)
    bg_lo = tuple(max(0, c - 18) for c in bg)
    # Warm candlelight radial glow behind head
    cx = w // 2
    cy = int(h * 0.38)
    flicker = (0, 6, -4, 4)[frame_idx]
    for r in range(int(min(w, h) * 0.48), 4, -4):
        t = 1.0 - r / (min(w, h) * 0.48)
        col = tuple(int(np.clip(bg[i] + (bg_hi[i] - bg[i]) * t + flicker * (0.6 if i == 0 else 0.35), 0, 255)) for i in range(3))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))

    # Architectural background motif (gothic window arch or tapestry drape)
    bg_type = spec.get("bg_type", "arch")
    if bg_type == "arch":
        dr.arc([fw + 8, fw + 8, w - fw - 8, int(h * 0.72)], 180, 360, fill=bg_lo + (255,), width=4)
        dr.line([(fw + 8, int(h * 0.4)), (fw + 8, h - fw)], fill=bg_lo + (255,), width=4)
        dr.line([(w - fw - 8, int(h * 0.4)), (w - fw - 8, h - fw)], fill=bg_lo + (255,), width=4)
    elif bg_type == "curtain":
        dr.polygon([(fw, fw), (int(w * 0.34), fw), (fw + 10, int(h * 0.62)), (fw, int(h * 0.68))],
                   fill=(94, 22, 30, 255))
        dr.polygon([(w - fw, fw), (int(w * 0.66), fw), (w - fw - 10, int(h * 0.62)), (w - fw, int(h * 0.68))],
                   fill=(94, 22, 30, 255))
    elif bg_type == "books":
        for sy in range(fw + 12, h - fw - 10, 18):
            dr.rectangle([fw + 2, sy, w - fw - 2, sy + 2], fill=(58, 36, 20, 255))
            rng = random.Random(seed + sy)
            bx = fw + 4
            while bx < w - fw - 8:
                bw = rng.randint(4, 8)
                bc = rng.choice([(112, 32, 28), (36, 68, 46), (42, 54, 96), (118, 86, 36), (82, 46, 28)])
                dr.rectangle([bx, sy - 13, bx + bw - 1, sy - 1], fill=bc + (255,))
                bx += bw + 1

    # Subtle breathing / pose shift between animation frames
    bob = (0, 0, 1, 0)[frame_idx]
    head_shift_x = (0, 1, 0, -1)[frame_idx]
    eye_dx = (0, 2, 0, -2)[frame_idx]
    blink = (frame_idx == 2)

    # Shoulders & Robes
    robe = spec["robe"]
    robe_hi = tuple(min(255, c + 24) for c in robe)
    robe_sh = tuple(max(0, c - 26) for c in robe)
    accent = spec.get("accent", (212, 174, 76))
    skin = spec.get("skin", (224, 188, 158))
    skin_sh = tuple(max(0, c - 28) for c in skin)
    hair = spec.get("hair", (88, 62, 42))
    hair_hi = tuple(min(255, c + 30) for c in hair)

    sh_w = int(w * (0.40 if spec.get("plump") else 0.34))
    sh_y = int(h * 0.56) + bob
    # Robe torso
    dr.polygon([
        (cx - sh_w, h - fw),
        (cx - int(sh_w * 0.85), sh_y + 8),
        (cx - int(sh_w * 0.35), sh_y - 4),
        (cx + int(sh_w * 0.35), sh_y - 4),
        (cx + int(sh_w * 0.85), sh_y + 8),
        (cx + sh_w, h - fw),
    ], fill=robe + (255,), outline=robe_sh + (255,))
    # Robe folds & trim
    dr.polygon([
        (cx - int(sh_w * 0.22), sh_y - 2),
        (cx + int(sh_w * 0.22), sh_y - 2),
        (cx + int(sh_w * 0.14), h - fw),
        (cx - int(sh_w * 0.14), h - fw),
    ], fill=robe_hi + (255,))
    # Gold/house trim scarf or collar
    dr.line([(cx - int(sh_w * 0.28), sh_y), (cx, sh_y + int(h * 0.14)), (cx + int(sh_w * 0.28), sh_y)],
            fill=accent + (255,), width=max(3, w // 32))
    if spec.get("ruff"):
        dr.ellipse([cx - int(w * 0.18), sh_y - 8, cx + int(w * 0.18), sh_y + 10],
                   fill=(238, 230, 214, 255), outline=(182, 168, 146, 255))

    # Neck
    nw = max(5, w // 14)
    head_r_x = max(10, int(min(w, h) * (0.17 if spec.get("plump") else 0.145)))
    head_r_y = int(head_r_x * 1.18)
    hx = cx + head_shift_x
    hy = sh_y - head_r_y - 2
    dr.rectangle([hx - nw, hy + head_r_y - 4, hx + nw, sh_y + 6], fill=skin_sh + (255,))

    # Hair back (for witches/ladies/long hair)
    if spec.get("long_hair"):
        dr.ellipse([hx - int(head_r_x * 1.45), hy - int(head_r_y * 1.05),
                    hx + int(head_r_x * 1.45), hy + int(head_r_y * 1.65)],
                   fill=hair + (255,))

    # Head oval with warm side shading
    dr.ellipse([hx - head_r_x, hy - head_r_y, hx + head_r_x, hy + head_r_y],
               fill=skin + (255,), outline=skin_sh + (255,))
    dr.arc([hx - head_r_x + 2, hy - head_r_y + 2, hx + head_r_x - 2, hy + head_r_y - 2],
           -50, 70, fill=skin_sh + (255,), width=max(2, head_r_x // 7))

    # Hair top
    dr.pieslice([hx - int(head_r_x * 1.08), hy - int(head_r_y * 1.12),
                 hx + int(head_r_x * 1.08), hy + int(head_r_y * 0.35)],
                185, 355, fill=hair + (255,))
    dr.arc([hx - head_r_x, hy - head_r_y, hx + head_r_x, hy], 200, 320, fill=hair_hi + (255,), width=2)

    # Eyes (animated glance + blink!)
    ey = hy - int(head_r_y * 0.08)
    esep = max(4, int(head_r_x * 0.42))
    er = max(2, head_r_x // 6)
    for side in (-1, 1):
        ex = hx + side * esep
        # Eyebrow
        dr.line([(ex - er - 1, ey - er - 2), (ex + er + 1, ey - er - 2)], fill=hair + (255,), width=max(1, er // 2))
        if blink:
            dr.line([(ex - er, ey), (ex + er, ey)], fill=(48, 32, 24, 255), width=max(1, er // 2))
        else:
            dr.ellipse([ex - er, ey - max(1, er - 1), ex + er, ey + max(1, er - 1)], fill=(246, 242, 232, 255))
            px = ex + max(-er + 1, min(er - 1, eye_dx))
            pr = max(1, er - 1)
            dr.ellipse([px - pr, ey - pr, px + pr, ey + pr], fill=(32, 26, 22, 255))
            dr.point((px - 1, ey - 1), fill=(255, 255, 255, 255))

    # Spectacles (Dumbledore / scholars)
    if spec.get("glasses"):
        gcol = (212, 182, 92, 255)
        for side in (-1, 1):
            ex = hx + side * esep
            dr.ellipse([ex - er - 2, ey - er - 1, ex + er + 2, ey + er + 2], outline=gcol, width=1)
        dr.line([(hx - esep + er + 2, ey), (hx + esep - er - 2, ey)], fill=gcol, width=1)

    # Nose & mouth
    dr.line([(hx, ey + 2), (hx - 1, hy + int(head_r_y * 0.28)), (hx + 2, hy + int(head_r_y * 0.28))],
            fill=skin_sh + (255,), width=1)
    my = hy + int(head_r_y * 0.52)
    dr.arc([hx - esep // 2, my - 2, hx + esep // 2, my + 3], 10, 170,
           fill=(146, 68, 66, 255) if spec.get("long_hair") else (112, 58, 48, 255), width=max(1, er // 2))

    # Beard
    beard = spec.get("beard")
    if beard == "long":
        dr.polygon([
            (hx - int(head_r_x * 0.85), hy + int(head_r_y * 0.25)),
            (hx + int(head_r_x * 0.85), hy + int(head_r_y * 0.25)),
            (hx + int(head_r_x * 0.45), sh_y + int(h * 0.22)),
            (hx, sh_y + int(h * 0.27)),
            (hx - int(head_r_x * 0.45), sh_y + int(h * 0.22)),
        ], fill=hair + (255,), outline=hair_hi + (255,))
    elif beard == "short":
        dr.pieslice([hx - int(head_r_x * 0.92), hy + int(head_r_y * 0.1),
                     hx + int(head_r_x * 0.92), hy + int(head_r_y * 1.35)],
                    15, 165, fill=hair + (255,))

    # Hat / Crown / Diadem
    hat = spec.get("hat")
    if hat == "wizard":
        hat_col = spec.get("hat_col", robe_sh)
        dr.ellipse([hx - int(head_r_x * 1.7), hy - head_r_y - 3,
                    hx + int(head_r_x * 1.7), hy - int(head_r_y * 0.45)],
                   fill=hat_col + (255,), outline=accent + (255,))
        dr.polygon([
            (hx - head_r_x, hy - int(head_r_y * 0.72)),
            (hx + head_r_x, hy - int(head_r_y * 0.72)),
            (hx + int(head_r_x * 0.25), max(fw + 4, hy - int(head_r_y * 2.5))),
        ], fill=hat_col + (255,))
        dr.line([(hx - head_r_x + 2, hy - int(head_r_y * 0.78)),
                 (hx + head_r_x - 2, hy - int(head_r_y * 0.78))], fill=accent + (255,), width=2)
    elif hat == "diadem":
        dr.polygon([(hx - head_r_x, hy - int(head_r_y * 0.7)),
                    (hx, hy - int(head_r_y * 1.25)),
                    (hx + head_r_x, hy - int(head_r_y * 0.7))],
                   fill=(206, 214, 232, 255), outline=(120, 146, 198, 255))
        dr.ellipse([hx - 3, hy - int(head_r_y * 1.05), hx + 3, hy - int(head_r_y * 0.85)], fill=(52, 118, 232, 255))
    elif hat == "velvet_cap":
        dr.pieslice([hx - int(head_r_x * 1.25), hy - int(head_r_y * 1.45),
                     hx + int(head_r_x * 1.25), hy - int(head_r_y * 0.25)],
                    180, 360, fill=robe + (255,), outline=accent + (255,))
    elif hat == "helm":
        dr.ellipse([hx - head_r_x - 2, hy - head_r_y - 2, hx + head_r_x + 2, hy + head_r_y + 2],
                   fill=(176, 184, 194, 255), outline=(92, 98, 108, 255))
        dr.rectangle([hx - head_r_x + 3, ey - 2, hx + head_r_x - 3, ey + 2], fill=(28, 30, 36, 255))
        # Red knight plume
        dr.polygon([(hx, hy - head_r_y - 2), (hx + head_r_x, hy - head_r_y - 14),
                    (hx + head_r_x + 6, hy - head_r_y + 2)], fill=(196, 36, 36, 255))

    # Handheld prop (sword / wand / goblet / owl / staff)
    prop = spec.get("prop")
    if prop == "sword":
        sx = hx + int(sh_w * 0.78)
        sy = sh_y + 12 - (3 if frame_idx == 2 else 0)
        dr.line([(sx, sy + 18), (sx + 6, sy - 28)], fill=(220, 228, 236, 255), width=3)
        dr.line([(sx - 5, sy + 6), (sx + 10, sy + 9)], fill=(214, 174, 68, 255), width=3)
    elif prop == "wand":
        wx, wy = hx + int(sh_w * 0.65), sh_y + 16
        dr.line([(wx - 6, wy + 12), (wx + 12, wy - 14)], fill=(104, 66, 36, 255), width=2)
        if frame_idx in (1, 3):
            dr.ellipse([wx + 8, wy - 19, wx + 17, wy - 10], fill=(255, 242, 168, 220))
    elif prop == "goblet":
        gx, gy = hx - int(sh_w * 0.55), sh_y + 18 + bob
        dr.polygon([(gx - 6, gy - 8), (gx + 6, gy - 8), (gx + 3, gy), (gx - 3, gy)], fill=(224, 184, 76, 255))
        dr.line([(gx, gy), (gx, gy + 8)], fill=(196, 154, 56, 255), width=2)
        dr.line([(gx - 4, gy + 8), (gx + 4, gy + 8)], fill=(224, 184, 76, 255), width=2)
    elif prop == "staff":
        sx = hx - int(sh_w * 0.72)
        dr.line([(sx, h - fw), (sx + 4, hy - 12)], fill=(72, 54, 34, 255), width=3)
        dr.ellipse([sx - 1, hy - 18, sx + 9, hy - 8], fill=(42, 198, 96, 255), outline=(204, 176, 78, 255))

    img = apply_oil_canvas(img, seed + frame_idx * 7, warm_boost=0.25 * (frame_idx % 2))
    draw_baroque_frame(img, fw, spec.get("frame", 0))
    return img


def draw_scene_frame(w: int, h: int, kind: str, frame_idx: int, seed: int) -> Image.Image:
    """Render grand animated wizarding paintings (Hogwarts dusk, Patronus forest, Quidditch, etc.)."""
    img = Image.new("RGBA", (w, h), (22, 26, 46, 255))
    dr = ImageDraw.Draw(img)
    fw = max(7, min(w, h) // 13)

    if kind == "hogwarts_castle_dusk":
        # Twilight purple-amber sky gradient
        for y in range(fw, h - fw):
            t = (y - fw) / max(1, h - 2 * fw)
            if t < 0.62:
                k = t / 0.62
                col = (int(24 + 98 * k), int(26 + 52 * k), int(68 + 44 * (1 - k)))
            else:
                # Black Lake reflection
                k = (t - 0.62) / 0.38
                col = (int(18 + 26 * (1 - k)), int(26 + 22 * (1 - k)), int(48 + 20 * (1 - k)))
            dr.line([(fw, y), (w - fw, y)], fill=col + (255,))
        # Full moon
        dr.ellipse([int(w * 0.74), int(h * 0.16), int(w * 0.85), int(h * 0.30)], fill=(250, 240, 206, 255))
        # Cliff & Hogwarts castle silhouette with glowing golden windows!
        lake_y = int(h * 0.65)
        dr.polygon([(fw, lake_y), (int(w * 0.22), int(h * 0.50)), (int(w * 0.68), int(h * 0.48)),
                    (int(w * 0.82), lake_y)], fill=(22, 20, 28, 255))
        # Great Hall + Grand Staircase Tower + Spires
        towers = [
            (0.26, 0.34, 0.12, 0.52),  # Great Hall
            (0.39, 0.16, 0.10, 0.52),  # Grand Staircase Tower
            (0.51, 0.24, 0.08, 0.52),  # Astronomy Tower
            (0.61, 0.28, 0.07, 0.50),  # Gryffindor Tower
            (0.18, 0.38, 0.06, 0.54),  # Clock Tower
        ]
        for tx, ty, tw_r, tb in towers:
            x0, x1 = int(w * tx), int(w * (tx + tw_r))
            y0, y1 = int(h * ty), int(h * tb)
            dr.rectangle([x0, y0, x1, y1], fill=(28, 26, 36, 255))
            dr.polygon([(x0 - 2, y0), ((x0 + x1) // 2, y0 - int(h * 0.11)), (x1 + 2, y0)], fill=(18, 18, 26, 255))
            # Warm twinkling golden windows!
            rng = random.Random(seed + x0)
            for wy in range(y0 + 6, y1 - 6, 8):
                for wx in range(x0 + 4, x1 - 4, 6):
                    if rng.random() < 0.65:
                        bright = 255 if (wx + wy + frame_idx) % 3 != 0 else 210
                        dr.rectangle([wx, wy, wx + 2, wy + 4], fill=(bright, int(bright * 0.82), 96, 255))
        # Shimmering reflections in the Black Lake
        for rx in range(int(w * 0.24), int(w * 0.68), 8):
            ry = lake_y + 6 + ((rx + frame_idx * 5) % 24)
            dr.line([(rx, ry), (rx + 5, ry)], fill=(242, 198, 96, 180), width=1)

    elif kind == "forbidden_forest_moon":
        for y in range(fw, h - fw):
            t = (y - fw) / max(1, h - 2 * fw)
            dr.line([(fw, y), (w - fw, y)], fill=(int(14 + 14 * t), int(22 + 24 * t), int(44 + 28 * t), 255))
        dr.ellipse([w // 2 - 18, fw + 10, w // 2 + 18, fw + 46], fill=(232, 242, 255, 255))
        # Dark pine trees
        for px in range(fw + 4, w - fw, 16):
            th = 42 + ((px * 7) % 24)
            dr.polygon([(px, h - fw - th), (px - 12, h - fw), (px + 12, h - fw)], fill=(12, 20, 24, 255))
        # Glowing silver Stag Patronus in center!
        gx, gy = w // 2, int(h * 0.68)
        glow_r = 18 + (frame_idx % 2) * 5
        for r in range(glow_r, 3, -3):
            a = int(35 + 140 * (1 - r / glow_r))
            dr.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(165, 224, 255, a))
        # Stag silhouette
        dr.ellipse([gx - 10, gy - 4, gx + 8, gy + 6], fill=(238, 250, 255, 255))
        dr.line([(gx + 6, gy - 2), (gx + 11, gy - 14)], fill=(238, 250, 255, 255), width=3)
        dr.line([(gx + 11, gy - 14), (gx + 17, gy - 22)], fill=(215, 244, 255, 255), width=2)
        dr.line([(gx + 11, gy - 14), (gx + 7, gy - 23)], fill=(215, 244, 255, 255), width=2)

    elif kind == "quidditch_skies":
        for y in range(fw, h - fw):
            t = (y - fw) / max(1, h - 2 * fw)
            dr.line([(fw, y), (w - fw, y)], fill=(int(96 + 112 * t), int(78 + 78 * t), int(124 - 44 * t), 255))
        # Pitch towers & 3 golden hoops
        dr.rectangle([fw, int(h * 0.72), w - fw, h - fw], fill=(38, 72, 34, 255))
        for hx, hy in [(int(w * 0.32), int(h * 0.44)), (int(w * 0.50), int(h * 0.34)), (int(w * 0.68), int(h * 0.44))]:
            dr.line([(hx, hy + 10), (hx, int(h * 0.74))], fill=(186, 146, 54, 255), width=2)
            dr.ellipse([hx - 8, hy - 8, hx + 8, hy + 8], outline=(240, 202, 86, 255), width=3)
        # Animated Golden Snitch & Seeker!
        sx = int(w * (0.28 + 0.14 * frame_idx))
        sy = int(h * (0.30 + 0.05 * math.sin(frame_idx * 1.5)))
        dr.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 224, 92, 255))
        dr.line([(sx - 10, sy - 4), (sx - 3, sy)], fill=(255, 248, 220, 255), width=2)
        dr.line([(sx + 3, sy), (sx + 10, sy - 4)], fill=(255, 248, 220, 255), width=2)

    elif kind == "astronomical_chart":
        dr.rectangle([fw, fw, w - fw, h - fw], fill=(16, 28, 58, 255))
        cx, cy = w // 2, h // 2
        for r in (16, 28, 40, 48):
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(196, 162, 74, 255), width=1)
        ang = frame_idx * 0.35
        for r, col in [(28, (242, 204, 88)), (40, (176, 208, 248)), (16, (226, 114, 72))]:
            px = int(cx + r * math.cos(ang + r))
            py = int(cy + r * math.sin(ang + r))
            dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col + (255,))
        rng = random.Random(seed)
        for _ in range(36):
            dr.point((rng.randint(fw + 4, w - fw - 4), rng.randint(fw + 4, h - fw - 4)), fill=(255, 246, 198, 255))

    elif kind == "ancient_library":
        dr.rectangle([fw, fw, w - fw, h - fw], fill=(44, 28, 18, 255))
        # Arched shelves & warm chandelier glow
        for x0 in range(fw + 6, w - fw - 12, 28):
            dr.rectangle([x0, fw + 8, x0 + 22, h - fw - 6], fill=(64, 42, 24, 255), outline=(92, 62, 34, 255))
            for sy in range(fw + 16, h - fw - 10, 14):
                dr.line([(x0 + 2, sy), (x0 + 20, sy)], fill=(38, 22, 12, 255), width=2)
        # Floating candles in library
        for cx_r, cy_r in [(0.3, 0.25), (0.5, 0.20), (0.7, 0.26)]:
            fx, fy = int(w * cx_r), int(h * cy_r) + (frame_idx % 2)
            dr.ellipse([fx - 8, fy - 8, fx + 8, fy + 8], fill=(255, 214, 110, 120))
            dr.rectangle([fx - 1, fy, fx + 1, fy + 7], fill=(246, 238, 214, 255))
            dr.ellipse([fx - 2, fy - 4, fx + 2, fy], fill=(255, 238, 130, 255))

    elif kind == "snowy_owl_perch":
        dr.rectangle([fw, fw, w - fw, h - fw], fill=(24, 32, 52, 255))
        # Moonlit arch window behind Hedwig
        dr.pieslice([w // 4, fw + 10, 3 * w // 4, int(h * 0.65)], 180, 360, fill=(52, 74, 112, 255))
        dr.rectangle([w // 4, int(h * 0.37), 3 * w // 4, int(h * 0.68)], fill=(52, 74, 112, 255))
        # Dark oak perch
        dr.rectangle([fw + 12, int(h * 0.72), w - fw - 12, int(h * 0.77)], fill=(76, 48, 28, 255))
        # Snowy owl body & animated head tilt + golden amber eyes!
        ox, oy = w // 2, int(h * 0.56)
        dr.ellipse([ox - 20, oy - 16, ox + 20, oy + 28], fill=(242, 244, 248, 255), outline=(188, 194, 206, 255))
        # Owl speckled wing bars
        for wy in range(oy - 4, oy + 20, 6):
            dr.line([(ox - 12, wy), (ox - 4, wy)], fill=(120, 126, 138, 255), width=2)
            dr.line([(ox + 4, wy), (ox + 12, wy)], fill=(120, 126, 138, 255), width=2)
        hx = ox + (0, 2, 0, -2)[frame_idx]
        hy = oy - 24
        dr.ellipse([hx - 15, hy - 14, hx + 15, hy + 14], fill=(248, 250, 252, 255), outline=(194, 200, 210, 255))
        for side in (-1, 1):
            ex = hx + side * 6
            if frame_idx == 2:
                dr.line([(ex - 3, hy), (ex + 3, hy)], fill=(38, 32, 24, 255), width=2)
            else:
                dr.ellipse([ex - 3, hy - 3, ex + 3, hy + 3], fill=(244, 186, 36, 255))
                dr.ellipse([ex - 1, hy - 1, ex + 1, hy + 1], fill=(18, 16, 14, 255))
        dr.polygon([(hx - 3, hy + 3), (hx + 3, hy + 3), (hx, hy + 8)], fill=(48, 42, 38, 255))
        # Wax-sealed Hogwarts letter on perch
        dr.rectangle([ox + 12, int(h * 0.66), ox + 30, int(h * 0.74)], fill=(238, 224, 188, 255), outline=(168, 148, 108, 255))
        dr.ellipse([ox + 19, int(h * 0.69), ox + 24, int(h * 0.73)], fill=(168, 24, 28, 255))

    img = apply_oil_canvas(img, seed + frame_idx * 11, warm_boost=0.2)
    draw_baroque_frame(img, fw, 0)
    return img


PORTRAIT_SPECS = [
    # (name, wBlocks, hBlocks, kind, spec_dict)
    ("fat_lady", 3, 4, "char", dict(bg=(68, 28, 36), bg_type="curtain", robe=(214, 118, 144), accent=(246, 214, 148), skin=(242, 206, 186), hair=(142, 66, 38), long_hair=True, plump=True, ruff=True, prop="goblet", frame=0)),
    ("founder_gryffindor", 2, 3, "char", dict(bg=(62, 18, 20), bg_type="arch", robe=(146, 24, 28), accent=(224, 184, 68), skin=(226, 188, 156), hair=(136, 62, 32), beard="short", prop="sword", frame=0)),
    ("founder_slytherin", 2, 3, "char", dict(bg=(16, 46, 32), bg_type="arch", robe=(22, 74, 48), accent=(196, 206, 212), skin=(214, 194, 174), hair=(54, 56, 58), beard="long", prop="staff", frame=1)),
    ("founder_ravenclaw", 2, 3, "char", dict(bg=(18, 32, 66), bg_type="arch", robe=(28, 56, 118), accent=(196, 146, 78), skin=(234, 202, 182), hair=(36, 34, 46), long_hair=True, hat="diadem", frame=3)),
    ("founder_hufflepuff", 2, 3, "char", dict(bg=(64, 50, 22), bg_type="books", robe=(186, 142, 36), accent=(42, 34, 26), skin=(236, 200, 172), hair=(128, 86, 42), long_hair=True, plump=True, prop="goblet", frame=0)),

    ("headmaster_albus", 2, 3, "char", dict(bg=(34, 24, 54), bg_type="books", robe=(78, 42, 116), accent=(224, 188, 92), skin=(232, 198, 174), hair=(232, 234, 240), beard="long", glasses=True, hat="velvet_cap", prop="wand", frame=0)),
    ("headmaster_armando", 2, 3, "char", dict(bg=(42, 34, 26), bg_type="books", robe=(68, 48, 36), accent=(202, 166, 86), skin=(222, 192, 168), hair=(198, 194, 188), beard="short", glasses=True, frame=1)),
    ("headmaster_phineas", 2, 3, "char", dict(bg=(20, 38, 30), bg_type="curtain", robe=(28, 52, 42), accent=(172, 184, 178), skin=(218, 192, 172), hair=(42, 42, 48), beard="short", ruff=True, frame=2)),
    ("headmaster_dilys", 2, 3, "char", dict(bg=(48, 28, 44), bg_type="arch", robe=(98, 46, 76), accent=(224, 196, 126), skin=(234, 204, 186), hair=(212, 210, 214), long_hair=True, glasses=True, frame=3)),
    ("sir_cadogan", 2, 2, "char", dict(bg=(52, 74, 56), bg_type="arch", robe=(156, 166, 176), accent=(196, 42, 38), skin=(220, 186, 158), hair=(72, 54, 38), hat="helm", prop="sword", frame=1)),

    ("wizard_scholar_1", 1, 2, "char", dict(bg=(44, 30, 24), bg_type="books", robe=(86, 36, 32), accent=(206, 170, 74), skin=(224, 188, 160), hair=(168, 162, 154), beard="long", hat="wizard", frame=0)),
    ("wizard_scholar_2", 1, 2, "char", dict(bg=(24, 36, 52), bg_type="arch", robe=(36, 54, 92), accent=(196, 168, 92), skin=(212, 174, 142), hair=(64, 48, 34), beard="short", glasses=True, frame=1)),
    ("wizard_scholar_3", 2, 3, "char", dict(bg=(36, 42, 30), bg_type="books", robe=(48, 72, 46), accent=(212, 176, 84), skin=(228, 196, 168), hair=(112, 76, 44), beard="long", prop="wand", frame=2)),
    ("wizard_scholar_4", 2, 2, "char", dict(bg=(54, 32, 26), bg_type="curtain", robe=(118, 48, 34), accent=(228, 192, 98), skin=(230, 194, 166), hair=(192, 186, 178), hat="wizard", prop="goblet", frame=0)),
    ("wizard_scholar_5", 2, 3, "char", dict(bg=(28, 24, 44), bg_type="arch", robe=(62, 38, 86), accent=(214, 180, 96), skin=(188, 146, 114), hair=(38, 32, 30), beard="short", prop="staff", frame=3)),
    ("wizard_scholar_6", 1, 2, "char", dict(bg=(46, 38, 26), bg_type="books", robe=(88, 66, 34), accent=(222, 186, 92), skin=(224, 190, 162), hair=(218, 214, 206), beard="long", glasses=True, frame=1)),

    ("witch_portrait_1", 1, 2, "char", dict(bg=(52, 24, 34), bg_type="curtain", robe=(122, 34, 56), accent=(232, 198, 112), skin=(236, 204, 184), hair=(54, 36, 26), long_hair=True, hat="wizard", frame=0)),
    ("witch_portrait_2", 2, 3, "char", dict(bg=(22, 42, 42), bg_type="arch", robe=(32, 86, 78), accent=(216, 184, 96), skin=(228, 196, 176), hair=(146, 68, 34), long_hair=True, prop="wand", frame=3)),
    ("witch_portrait_3", 2, 2, "char", dict(bg=(42, 26, 48), bg_type="books", robe=(86, 44, 96), accent=(226, 194, 114), skin=(234, 202, 182), hair=(186, 142, 74), long_hair=True, ruff=True, frame=0)),
    ("witch_portrait_4", 1, 2, "char", dict(bg=(26, 34, 54), bg_type="arch", robe=(38, 56, 104), accent=(218, 190, 118), skin=(196, 154, 124), hair=(32, 28, 32), long_hair=True, hat="diadem", frame=1)),
    ("witch_portrait_5", 2, 3, "char", dict(bg=(54, 34, 24), bg_type="curtain", robe=(134, 58, 36), accent=(234, 196, 94), skin=(236, 204, 182), hair=(74, 48, 30), long_hair=True, hat="wizard", prop="goblet", frame=2)),
    ("witch_portrait_6", 2, 2, "char", dict(bg=(34, 44, 32), bg_type="books", robe=(64, 92, 54), accent=(224, 192, 102), skin=(232, 198, 174), hair=(202, 196, 188), long_hair=True, glasses=True, frame=0)),

    ("medieval_noble_1", 2, 2, "char", dict(bg=(58, 22, 24), bg_type="curtain", robe=(132, 28, 34), accent=(228, 190, 82), skin=(228, 192, 166), hair=(62, 44, 30), ruff=True, hat="velvet_cap", frame=0)),
    ("medieval_noble_2", 2, 2, "char", dict(bg=(24, 34, 52), bg_type="arch", robe=(34, 58, 96), accent=(218, 186, 96), skin=(234, 202, 182), hair=(136, 96, 52), long_hair=True, ruff=True, frame=3)),
    ("medieval_noble_3", 1, 2, "char", dict(bg=(38, 30, 22), bg_type="books", robe=(78, 52, 32), accent=(212, 172, 74), skin=(220, 184, 154), hair=(88, 62, 40), beard="short", ruff=True, frame=1)),
    ("medieval_noble_4", 1, 2, "char", dict(bg=(24, 44, 34), bg_type="curtain", robe=(34, 78, 56), accent=(224, 188, 92), skin=(232, 198, 176), hair=(46, 34, 26), long_hair=True, hat="velvet_cap", frame=2)),

    ("hogwarts_castle_dusk", 4, 3, "scene", {}),
    ("forbidden_forest_moon", 3, 2, "scene", {}),
    ("quidditch_skies", 3, 2, "scene", {}),
    ("astronomical_chart", 2, 2, "scene", {}),
    ("ancient_library", 3, 2, "scene", {}),
    ("snowy_owl_perch", 2, 3, "scene", {}),
]


def generate_all_paintings():
    px_per_block = 64
    for idx, (name, wb, hb, kind, spec) in enumerate(PORTRAIT_SPECS):
        w, h = wb * px_per_block, hb * px_per_block
        strip = Image.new("RGBA", (w, h * 4))
        for f in range(4):
            if kind == "char":
                fr = draw_character_frame(w, h, spec, f, seed=500 + idx * 31)
            else:
                fr = draw_scene_frame(w, h, name, f, seed=900 + idx * 37)
            strip.paste(fr, (0, f * h))
        out_png = ASSETS / "textures" / "painting" / f"{name}.png"
        strip.save(out_png)
        # Varied organic frame timings so the 100 portraits never blink in sync!
        hold0 = 36 + (idx * 13) % 48
        hold1 = 22 + (idx * 7) % 28
        hold3 = 20 + (idx * 11) % 30
        mcmeta = {
            "animation": {
                "frametime": 20,
                "frames": [
                    {"index": 0, "time": hold0},
                    {"index": 1, "time": hold1},
                    {"index": 2, "time": 5},
                    {"index": 0, "time": 26 + (idx * 5) % 24},
                    {"index": 3, "time": hold3},
                    {"index": 2, "time": 4},
                ],
            }
        }
        write_json(ASSETS / "textures" / "painting" / f"{name}.png.mcmeta", mcmeta)


# ============================================================================
# 3. BLOCKSTATES, 3D MODELS, ITEMS, LANG
# ============================================================================

def stair_blockstate(model_base: str) -> dict:
    variants = {}
    rot_y = {"east": 0, "south": 90, "west": 180, "north": 270}
    for facing, ry in rot_y.items():
        for half in ("bottom", "top"):
            rx = 180 if half == "top" else 0
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                if shape == "straight":
                    m = model_base
                    y = ry
                elif shape == "inner_right":
                    m = model_base + "_inner"
                    y = ry if half == "bottom" else (ry + 90) % 360
                elif shape == "inner_left":
                    m = model_base + "_inner"
                    y = (ry + 270) % 360 if half == "bottom" else ry
                elif shape == "outer_right":
                    m = model_base + "_outer"
                    y = ry if half == "bottom" else (ry + 90) % 360
                else:  # outer_left
                    m = model_base + "_outer"
                    y = (ry + 270) % 360 if half == "bottom" else ry
                entry = {"model": m}
                if rx:
                    entry["x"] = rx
                if y:
                    entry["y"] = y
                if rx or y:
                    entry["uvlock"] = True
                variants[f"facing={facing},half={half},shape={shape}"] = entry
    return {"variants": variants}


def generate_models_and_jsons():
    # Simple full cubes
    for name in ("hogwarts_limestone", "hogwarts_limestone_carved", "hogwarts_wainscot"):
        write_json(ASSETS / "blockstates" / f"{name}.json", {
            "variants": {"": {"model": f"hogwarts_core:block/{name}"}}
        })
        write_json(ASSETS / "models" / "block" / f"{name}.json", {
            "parent": "minecraft:block/cube_all",
            "textures": {"all": f"hogwarts_core:block/{name}"},
        })
        write_json(ASSETS / "models" / "item" / f"{name}.json", {
            "parent": f"hogwarts_core:block/{name}"
        })

    # Carpeted limestone stair + identical-looking Trick Step
    for name in ("carpeted_limestone_stair", "trick_step"):
        write_json(ASSETS / "blockstates" / f"{name}.json",
                   stair_blockstate("hogwarts_core:block/carpeted_limestone_stair"))
        write_json(ASSETS / "models" / "item" / f"{name}.json", {
            "parent": "hogwarts_core:block/carpeted_limestone_stair"
        })
    tex = {
        "bottom": "hogwarts_core:block/hogwarts_limestone",
        "top": "hogwarts_core:block/carpeted_limestone_top",
        "side": "hogwarts_core:block/carpeted_limestone_side",
    }
    write_json(ASSETS / "models" / "block" / "carpeted_limestone_stair.json",
               {"parent": "minecraft:block/stairs", "textures": tex})
    write_json(ASSETS / "models" / "block" / "carpeted_limestone_stair_inner.json",
               {"parent": "minecraft:block/inner_stairs", "textures": tex})
    write_json(ASSETS / "models" / "block" / "carpeted_limestone_stair_outer.json",
               {"parent": "minecraft:block/outer_stairs", "textures": tex})

    # Floating Candle 3D model (3 staggered hovering cream-wax candles + warm flames!)
    write_json(ASSETS / "blockstates" / "floating_candle.json", {
        "variants": {"": {"model": "hogwarts_core:block/floating_candle"}}
    })
    write_json(ASSETS / "models" / "block" / "floating_candle.json", {
        "render_type": "minecraft:cutout",
        "textures": {
            "wax": "hogwarts_core:block/floating_candle_wax",
            "flame": "hogwarts_core:block/floating_candle_flame",
            "particle": "hogwarts_core:block/floating_candle_wax",
        },
        "elements": [
            # Candle 1 (left-front, mid height)
            {"from": [4, 5, 4.5], "to": [6, 11.5, 6.5], "faces": {d: {"texture": "#wax"} for d in ("north", "south", "east", "west", "up", "down")}},
            {"from": [4.5, 11.7, 5.0], "to": [5.5, 13.4, 6.0], "shade": False, "faces": {d: {"texture": "#flame"} for d in ("north", "south", "east", "west", "up", "down")}},
            # Candle 2 (right-mid, tall)
            {"from": [10, 7.5, 6], "to": [12, 14, 8], "faces": {d: {"texture": "#wax"} for d in ("north", "south", "east", "west", "up", "down")}},
            {"from": [10.5, 14.2, 6.5], "to": [11.5, 15.8, 7.5], "shade": False, "faces": {d: {"texture": "#flame"} for d in ("north", "south", "east", "west", "up", "down")}},
            # Candle 3 (center-back, lower)
            {"from": [6.5, 2.5, 10.5], "to": [8.5, 8.5, 12.5], "faces": {d: {"texture": "#wax"} for d in ("north", "south", "east", "west", "up", "down")}},
            {"from": [7.0, 8.7, 11.0], "to": [8.0, 10.3, 12.0], "shade": False, "faces": {d: {"texture": "#flame"} for d in ("north", "south", "east", "west", "up", "down")}},
        ],
    })
    write_json(ASSETS / "models" / "item" / "floating_candle.json", {
        "parent": "hogwarts_core:block/floating_candle"
    })

    # 4 House Point Hourglasses (3D brass frame + glass chamber + glowing house gems!)
    for house in ("gryffindor", "slytherin", "ravenclaw", "hufflepuff"):
        name = f"{house}_hourglass"
        write_json(ASSETS / "blockstates" / f"{name}.json", {
            "variants": {"": {"model": f"hogwarts_core:block/{name}"}}
        })
        write_json(ASSETS / "models" / "block" / f"{name}.json", {
            "render_type": "minecraft:translucent",
            "textures": {
                "brass": "hogwarts_core:block/brass_ornate",
                "glass": "hogwarts_core:block/hourglass_glass",
                "gems": f"hogwarts_core:block/gems_{house}",
                "particle": f"hogwarts_core:block/gems_{house}",
            },
            "elements": [
                # Brass base & crown
                {"from": [3, 0, 3], "to": [13, 2, 13], "faces": {d: {"texture": "#brass"} for d in ("north", "south", "east", "west", "up", "down")}},
                {"from": [3, 14, 3], "to": [13, 16, 13], "faces": {d: {"texture": "#brass"} for d in ("north", "south", "east", "west", "up", "down")}},
                # 4 brass corner rods
                {"from": [3.5, 2, 3.5], "to": [4.5, 14, 4.5], "faces": {d: {"texture": "#brass"} for d in ("north", "south", "east", "west")}},
                {"from": [11.5, 2, 3.5], "to": [12.5, 14, 4.5], "faces": {d: {"texture": "#brass"} for d in ("north", "south", "east", "west")}},
                {"from": [3.5, 2, 11.5], "to": [4.5, 14, 12.5], "faces": {d: {"texture": "#brass"} for d in ("north", "south", "east", "west")}},
                {"from": [11.5, 2, 11.5], "to": [12.5, 14, 12.5], "faces": {d: {"texture": "#brass"} for d in ("north", "south", "east", "west")}},
                # Glowing gems inside lower & waist chambers
                {"from": [5.2, 2.2, 5.2], "to": [10.8, 7.6, 10.8], "shade": False, "faces": {d: {"texture": "#gems"} for d in ("north", "south", "east", "west", "up", "down")}},
                {"from": [6.5, 7.6, 6.5], "to": [9.5, 10.4, 9.5], "shade": False, "faces": {d: {"texture": "#gems"} for d in ("north", "south", "east", "west", "up", "down")}},
                # Glass bulb outer shell
                {"from": [4.5, 2, 4.5], "to": [11.5, 14, 11.5], "faces": {d: {"texture": "#glass"} for d in ("north", "south", "east", "west", "up", "down")}},
            ],
        })
        write_json(ASSETS / "models" / "item" / f"{name}.json", {
            "parent": f"hogwarts_core:block/{name}"
        })

    # Fat Lady Interactive Portrait Frame (closed panel vs open arch-lintel)
    fl_vars = {}
    for facing, ry in (("north", 180), ("south", 0), ("west", 90), ("east", 270)):
        fl_vars[f"facing={facing},open=false"] = {"model": "hogwarts_core:block/fat_lady_frame_closed", "y": ry}
        fl_vars[f"facing={facing},open=true"] = {"model": "hogwarts_core:block/fat_lady_frame_open", "y": ry}
    write_json(ASSETS / "blockstates" / "fat_lady_frame.json", {"variants": fl_vars})
    write_json(ASSETS / "models" / "block" / "fat_lady_frame_closed.json", {
        "textures": {
            "panel": "hogwarts_core:block/fat_lady_panel",
            "brass": "hogwarts_core:block/brass_ornate",
            "particle": "hogwarts_core:block/fat_lady_panel",
        },
        "elements": [{
            "from": [0, 0, 0], "to": [16, 16, 4],
            "faces": {
                "south": {"texture": "#panel"},
                "north": {"texture": "#panel"},
                "east": {"texture": "#brass"},
                "west": {"texture": "#brass"},
                "up": {"texture": "#brass"},
                "down": {"texture": "#brass"},
            },
        }],
    })
    write_json(ASSETS / "models" / "block" / "fat_lady_frame_open.json", {
        "textures": {"brass": "hogwarts_core:block/brass_ornate", "particle": "hogwarts_core:block/brass_ornate"},
        "elements": [{
            "from": [0, 14.5, 0], "to": [16, 16, 4],
            "faces": {d: {"texture": "#brass"} for d in ("north", "south", "east", "west", "up", "down")},
        }],
    })
    write_json(ASSETS / "models" / "item" / "fat_lady_frame.json", {
        "parent": "hogwarts_core:block/fat_lady_frame_closed"
    })

    # Stair Controller
    write_json(ASSETS / "blockstates" / "stair_controller.json", {
        "variants": {
            "powered=false": {"model": "hogwarts_core:block/stair_controller"},
            "powered=true": {"model": "hogwarts_core:block/stair_controller"},
        }
    })
    write_json(ASSETS / "models" / "block" / "stair_controller.json", {
        "parent": "minecraft:block/cube_all",
        "textures": {"all": "hogwarts_core:block/stair_controller"},
    })
    write_json(ASSETS / "models" / "item" / "stair_controller.json", {
        "parent": "hogwarts_core:block/stair_controller"
    })

    # Brass Stair Switch medallion
    sw_vars = {}
    for facing, ry in (("south", 0), ("west", 90), ("north", 180), ("east", 270)):
        sw_vars[f"facing={facing}"] = {"model": "hogwarts_core:block/brass_stair_switch", "y": ry}
    write_json(ASSETS / "blockstates" / "brass_stair_switch.json", {"variants": sw_vars})
    write_json(ASSETS / "models" / "block" / "brass_stair_switch.json", {
        "render_type": "minecraft:cutout",
        "textures": {
            "medallion": "hogwarts_core:block/brass_stair_switch",
            "brass": "hogwarts_core:block/brass_ornate",
            "particle": "hogwarts_core:block/brass_ornate",
        },
        "elements": [{
            "from": [4, 4, 0], "to": [12, 12, 1.5],
            "faces": {
                "south": {"texture": "#medallion", "uv": [0, 0, 16, 16]},
                "north": {"texture": "#brass"},
                "east": {"texture": "#brass"},
                "west": {"texture": "#brass"},
                "up": {"texture": "#brass"},
                "down": {"texture": "#brass"},
            },
        }],
    })
    write_json(ASSETS / "models" / "item" / "brass_stair_switch.json", {
        "parent": "hogwarts_core:block/brass_stair_switch"
    })

    # Tags (mineable with pickaxe / stairs tag)
    write_json(DATA / "minecraft" / "tags" / "blocks" / "stairs.json", {
        "replace": False,
        "values": ["hogwarts_core:carpeted_limestone_stair", "hogwarts_core:trick_step"],
    })

    # Language files
    write_json(ASSETS / "lang" / "ru_ru.json", {
        "block.hogwarts_core.hogwarts_limestone": "Хогвартский тёсаный известняк",
        "block.hogwarts_core.hogwarts_limestone_carved": "Резной готический камень Хогвартса",
        "block.hogwarts_core.hogwarts_wainscot": "Дубовые стеновые панели Хогвартса",
        "block.hogwarts_core.carpeted_limestone_stair": "Парадная ступень с алым ковром",
        "block.hogwarts_core.trick_step": "Исчезающая ступенька-ловушка",
        "block.hogwarts_core.floating_candle": "Парящие свечи Хогвартса",
        "block.hogwarts_core.fat_lady_frame": "Портрет Полной Дамы (вход в Гриффиндор)",
        "block.hogwarts_core.gryffindor_hourglass": "Песочные часы Гриффиндора",
        "block.hogwarts_core.slytherin_hourglass": "Песочные часы Слизерина",
        "block.hogwarts_core.ravenclaw_hourglass": "Песочные часы Когтеврана",
        "block.hogwarts_core.hufflepuff_hourglass": "Песочные часы Пуффендуя",
        "block.hogwarts_core.stair_controller": "Магический контроллер лестницы",
        "block.hogwarts_core.brass_stair_switch": "Латунный медальон переключения лестницы",
    })
    write_json(ASSETS / "lang" / "en_us.json", {
        "block.hogwarts_core.hogwarts_limestone": "Hogwarts Limestone Masonry",
        "block.hogwarts_core.hogwarts_limestone_carved": "Hogwarts Carved Gothic Stone",
        "block.hogwarts_core.hogwarts_wainscot": "Hogwarts Dark Oak Wainscoting",
        "block.hogwarts_core.carpeted_limestone_stair": "Hogwarts Carpeted Limestone Stairs",
        "block.hogwarts_core.trick_step": "Trick Vanishing Stair Step",
        "block.hogwarts_core.floating_candle": "Hogwarts Floating Candles",
        "block.hogwarts_core.fat_lady_frame": "Portrait of the Fat Lady",
        "block.hogwarts_core.gryffindor_hourglass": "Gryffindor House Hourglass",
        "block.hogwarts_core.slytherin_hourglass": "Slytherin House Hourglass",
        "block.hogwarts_core.ravenclaw_hourglass": "Ravenclaw House Hourglass",
        "block.hogwarts_core.hufflepuff_hourglass": "Hufflepuff House Hourglass",
        "block.hogwarts_core.stair_controller": "Grand Staircase Mechanism Controller",
        "block.hogwarts_core.brass_stair_switch": "Brass Staircase Medallion Switch",
    })


def main():
    make_hogwarts_limestone()
    make_hogwarts_limestone_carved()
    make_hogwarts_wainscot()
    make_carpeted_limestone_textures()
    make_floating_candle_texture()
    make_hourglass_textures()
    make_fat_lady_block_and_switch_textures()
    generate_all_paintings()
    generate_models_and_jsons()
    paintings = list((ASSETS / "textures" / "painting").glob("*.png"))
    print(f"Generated all hogwarts_core assets: {len(paintings)} animated portraits + 13 custom blocks.")


if __name__ == "__main__":
    main()
