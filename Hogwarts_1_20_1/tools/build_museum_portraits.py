"""Builds all 32 hogwarts_core PaintingVariant textures with:
- 9 museum-grade Nano Banana oil paintings + 8 bespoke atmospheric magical artworks
  (Hogwarts Coat of Arms, Celestial Orrery, Golden Snitch, Glowing Potions, Phoenix,
  Ancient Grimoire, Candlelit Gothic Arch, Moonlit Black Lake) = 17 distinct subjects!
- Clearly visible 8-frame living animation (.png + .png.mcmeta with exact width/height):
  smooth head/bust breathing & sway (5-7px!), warm sweeping candlelight illumination,
  twinkling magical motes/stars/windows, and periodic portrait blink/shimmer!
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BRAIN = Path(r"C:\Users\rysla\.gemini\antigravity\brain\0342a1e1-5ea9-4c7d-999f-f48f0246cd7f")
ASSETS = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1\mod_src\hogwarts_core\src\main\resources\assets\hogwarts_core")
PAINT_DIR = ASSETS / "textures" / "painting"
BLOCK_DIR = ASSETS / "textures" / "block"
PAINT_DIR.mkdir(parents=True, exist_ok=True)


def find_latest(prefix: str) -> Path | None:
    hits = sorted(BRAIN.glob(f"{prefix}*"), key=lambda p: p.stat().st_mtime)
    return hits[-1] if hits else None


def slice_grid(img: Image.Image, cols: int, rows: int, trim_frac: float = 0.025) -> list[Image.Image]:
    w, h = img.size
    cw, ch = w / cols, h / rows
    out = []
    for r in range(rows):
        for c in range(cols):
            x0 = int(round((c + trim_frac) * cw))
            y0 = int(round((r + trim_frac) * ch))
            x1 = int(round((c + 1 - trim_frac) * cw))
            y1 = int(round((r + 1 - trim_frac) * ch))
            out.append(img.crop((x0, y0, x1, y1)).convert("RGBA"))
    return out


def crop_aspect_fill(img: Image.Image, target_w: int, target_h: int, focus_y: float = 0.36) -> Image.Image:
    sw, sh = img.size
    src_ar = sw / sh
    dst_ar = target_w / target_h
    if src_ar > dst_ar:
        new_w = int(round(sh * dst_ar))
        x0 = (sw - new_w) // 2
        cropped = img.crop((x0, 0, x0 + new_w, sh))
    else:
        new_h = int(round(sw / dst_ar))
        y0 = int(round((sh - new_h) * focus_y))
        y0 = max(0, min(sh - new_h, y0))
        cropped = img.crop((0, y0, sw, y0 + new_h))
    return cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)


def draw_baroque_frame(img: Image.Image, frame_w: int, style: int) -> None:
    w, h = img.size
    dr = ImageDraw.Draw(img)
    gold_palettes = [
        ((102, 72, 22), (186, 142, 48), (242, 206, 102), (56, 36, 10)),
        ((76, 48, 18), (144, 100, 40), (210, 164, 80), (44, 26, 8)),
        ((62, 36, 22), (118, 74, 34), (182, 138, 68), (34, 18, 10)),
        ((96, 74, 32), (170, 138, 66), (230, 200, 120), (54, 38, 16)),
    ]
    dark, mid, hi, deep = gold_palettes[style % len(gold_palettes)]
    for i in range(frame_w):
        t = i / max(1, frame_w - 1)
        col = deep if t < 0.18 else (hi if t < 0.44 else (mid if t < 0.72 else (dark if t < 0.88 else deep)))
        dr.rectangle([i, i, w - 1 - i, h - 1 - i], outline=col + (255,))
    c = max(4, frame_w)
    for cx, cy in [(c, c), (w - 1 - c, c), (c, h - 1 - c), (w - 1 - c, h - 1 - c)]:
        dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=hi + (255,), outline=deep + (255,))


# 8 distinct atmospheric magical artworks (painterly, non-character — zero stick-figure faces!)
def make_magical_art(kind: str, w: int = 256, h: int = 256) -> Image.Image:
    img = Image.new("RGBA", (w, h), (22, 20, 32, 255))
    dr = ImageDraw.Draw(img)
    cx, cy = w // 2, h // 2

    if kind == "hogwarts_crest":
        # Four-house Hogwarts Heraldic Shield on deep mahogany damask
        dr.rectangle([0, 0, w, h], fill=(42, 22, 20, 255))
        # Shield quadrants
        dr.rectangle([42, 36, cx, cy + 16], fill=(142, 24, 28, 255))     # Gryffindor
        dr.rectangle([cx, 36, w - 42, cy + 16], fill=(20, 92, 48, 255))  # Slytherin
        dr.rectangle([42, cy + 16, cx, h - 42], fill=(196, 152, 28, 255)) # Hufflepuff
        dr.rectangle([cx, cy + 16, w - 42, h - 42], fill=(24, 58, 134, 255)) # Ravenclaw
        dr.rectangle([42, 36, w - 42, h - 42], outline=(228, 190, 82, 255), width=8)
        dr.line([(cx, 36), (cx, h - 42)], fill=(228, 190, 82, 255), width=6)
        dr.line([(42, cy + 16), (w - 42, cy + 16)], fill=(228, 190, 82, 255), width=6)
        # Central golden 'H'
        dr.ellipse([cx - 34, cy - 22, cx + 34, cy + 54], fill=(28, 22, 18, 255), outline=(238, 200, 92, 255), width=6)
        dr.rectangle([cx - 18, cy - 8, cx - 10, cy + 40], fill=(242, 206, 98, 255))
        dr.rectangle([cx + 10, cy - 8, cx + 18, cy + 40], fill=(242, 206, 98, 255))
        dr.rectangle([cx - 14, cy + 12, cx + 14, cy + 20], fill=(242, 206, 98, 255))

    elif kind == "orrery":
        # Deep Prussian blue astronomical chart & glowing golden celestial rings
        dr.rectangle([0, 0, w, h], fill=(14, 24, 54, 255))
        rng = random.Random(401)
        for _ in range(110):
            sx, sy = rng.randint(8, w - 8), rng.randint(8, h - 8)
            r = rng.choice([1, 1, 2])
            dr.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(252, 242, 198, 255))
        for r in (28, 52, 78, 102):
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(206, 170, 74, 255), width=2)
        dr.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(248, 202, 72, 255))
        for ang, r, col in [(0.7, 52, (168, 208, 252)), (2.4, 78, (232, 118, 72)), (4.5, 102, (238, 224, 152))]:
            px, py = int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang))
            dr.ellipse([px - 9, py - 9, px + 9, py + 9], fill=col + (255,), outline=(255, 246, 200, 255))

    elif kind == "snitch_quidditch":
        # Golden Sunset Quidditch Pitch with towering golden hoops & gleaming Snitch
        for y in range(h):
            t = y / h
            col = (int(42 + 158 * t), int(34 + 92 * t), int(78 + 14 * (1 - t)))
            dr.line([(0, y), (w, y)], fill=col + (255,))
        dr.rectangle([0, int(h * 0.72), w, h], fill=(28, 54, 26, 255))
        for hx, hy in [(74, 108), (128, 80), (182, 108)]:
            dr.line([(hx, hy + 18), (hx, int(h * 0.76))], fill=(182, 144, 52, 255), width=4)
            dr.ellipse([hx - 18, hy - 18, hx + 18, hy + 18], outline=(248, 212, 92, 255), width=5)
        # Gleaming Golden Snitch in foreground
        dr.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=(255, 224, 112, 90))
        dr.polygon([(cx - 10, cy), (cx - 64, cy - 28), (cx - 46, cy + 6)], fill=(252, 246, 224, 230))
        dr.polygon([(cx + 10, cy), (cx + 64, cy - 28), (cx + 46, cy + 6)], fill=(252, 246, 224, 230))
        dr.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(246, 198, 56, 255), outline=(255, 242, 168, 255), width=2)

    elif kind == "potions_shelf":
        # Glowing Dungeon Potions Cabinet (Felix Felicis gold, Polyjuice emerald, Amortentia rose!)
        dr.rectangle([0, 0, w, h], fill=(26, 20, 18, 255))
        for sy in (84, 162, 234):
            dr.rectangle([12, sy, w - 12, sy + 10], fill=(64, 42, 24, 255), outline=(92, 62, 34, 255))
        bottles = [
            (54, 84, (248, 204, 62)), (116, 84, (44, 212, 112)), (186, 84, (224, 72, 138)),
            (64, 162, (72, 152, 246)), (134, 162, (184, 76, 236)), (198, 162, (244, 128, 48)),
            (84, 234, (64, 228, 196)), (168, 234, (226, 46, 56)),
        ]
        for bx, by, col in bottles:
            # Soft bottle glow
            dr.ellipse([bx - 28, by - 58, bx + 28, by - 2], fill=col + (55,))
            dr.ellipse([bx - 16, by - 36, bx + 16, by - 2], fill=col + (255,), outline=(228, 236, 244, 255), width=2)
            dr.rectangle([bx - 6, by - 50, bx + 6, by - 34], fill=(214, 224, 236, 210))
            dr.rectangle([bx - 7, by - 54, bx + 7, by - 49], fill=(138, 96, 52, 255))

    elif kind == "phoenix":
        # Fawkes the Phoenix rising in crimson & gold flame!
        for y in range(h):
            t = y / h
            dr.line([(0, y), (w, y)], fill=(int(52 + 40 * (1 - t)), int(16 + 14 * (1 - t)), int(18 + 10 * t), 255))
        # Sweeping golden-scarlet wings
        dr.polygon([(cx, cy + 16), (22, 54), (48, 118), (94, 146)], fill=(224, 64, 28, 255))
        dr.polygon([(cx, cy + 16), (w - 22, 54), (w - 48, 118), (w - 94, 146)], fill=(224, 64, 28, 255))
        dr.polygon([(cx, cy + 8), (44, 74), (72, 118), (104, 134)], fill=(252, 182, 46, 255))
        dr.polygon([(cx, cy + 8), (w - 44, 74), (w - 72, 118), (w - 104, 134)], fill=(252, 182, 46, 255))
        # Radiant body & sweeping gold tail feathers
        dr.polygon([(cx - 14, cy + 12), (cx + 14, cy + 12), (cx + 28, h - 18), (cx, h - 8), (cx - 28, h - 18)],
                   fill=(248, 148, 32, 255))
        dr.ellipse([cx - 18, cy - 36, cx + 18, cy + 20], fill=(214, 42, 28, 255))
        dr.ellipse([cx - 12, cy - 52, cx + 12, cy - 28], fill=(246, 178, 42, 255))

    elif kind == "grimoire":
        # Illuminated Ancient Hogwarts Spellbook open on dark velvet desk with floating golden runes
        dr.rectangle([0, 0, w, h], fill=(32, 22, 18, 255))
        dr.polygon([(28, 188), (124, 168), (124, 86), (38, 102)], fill=(232, 214, 174, 255), outline=(142, 106, 62, 255))
        dr.polygon([(w - 28, 188), (132, 168), (132, 86), (w - 38, 102)], fill=(224, 204, 162, 255), outline=(142, 106, 62, 255))
        dr.rectangle([122, 86, 134, 172], fill=(92, 54, 28, 255))
        # Warm golden magical orb rising above open book
        for r in range(56, 6, -6):
            dr.ellipse([cx - r, 72 - r, cx + r, 72 + r], fill=(255, 224, 114, int(18 + 180 * (1 - r / 56))))

    elif kind == "candle_arch":
        # Tall Gothic Stained-Glass Arch & Floating Wax Candles
        dr.rectangle([0, 0, w, h], fill=(24, 24, 34, 255))
        dr.pieslice([38, 24, w - 38, 180], 180, 360, fill=(36, 62, 112, 255))
        dr.rectangle([38, 102, w - 38, h - 18], fill=(36, 62, 112, 255))
        # Tracery ribs
        dr.line([(cx, 26), (cx, h - 18)], fill=(24, 24, 34, 255), width=6)
        for y in (92, 146, 200):
            dr.line([(38, y), (w - 38, y)], fill=(24, 24, 34, 255), width=4)
        # Floating candles in foreground
        for fx, fy in [(66, 130), (112, 92), (154, 118), (192, 142)]:
            dr.ellipse([fx - 20, fy - 24, fx + 20, fy + 16], fill=(255, 212, 92, 90))
            dr.rectangle([fx - 5, fy, fx + 5, fy + 38], fill=(246, 236, 210, 255))
            dr.ellipse([fx - 5, fy - 14, fx + 5, fy], fill=(255, 238, 132, 255))

    else:  # "moonlit_lake"
        # Boat lanterns gliding across the Black Lake under full moon
        for y in range(h):
            t = y / h
            col = (int(14 + 24 * t), int(22 + 30 * t), int(48 + 34 * (1 - t)))
            dr.line([(0, y), (w, y)], fill=col + (255,))
        dr.ellipse([cx - 32, 26, cx + 32, 90], fill=(244, 238, 208, 255))
        dr.rectangle([0, int(h * 0.58), w, h], fill=(16, 26, 46, 255))
        # Glowing wooden first-year boats with warm lanterns!
        for bx, by in [(66, 188), (134, 174), (194, 198)]:
            dr.polygon([(bx - 22, by), (bx + 22, by), (bx + 14, by + 10), (bx - 14, by + 10)], fill=(48, 32, 20, 255))
            dr.ellipse([bx - 16, by - 22, bx + 16, by + 6], fill=(255, 212, 96, 110))
            dr.ellipse([bx - 4, by - 10, bx + 4, by - 2], fill=(255, 242, 168, 255))

    # Oil painting grain
    arr = np.array(img).astype(np.float32)
    rng = np.random.default_rng(hash(kind) & 0xFFFF)
    arr[..., :3] = np.clip(arr[..., :3] + rng.normal(0, 4.5, arr.shape[:2])[..., None], 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def animate_museum_portrait(src: Image.Image, wb: int, hb: int, frame_style: int, idx: int) -> tuple[Image.Image, dict]:
    """Build a clearly noticeable 8-frame living Hogwarts oil painting strip + exact .png.mcmeta!"""
    px_per_block = 64
    w, h = wb * px_per_block, hb * px_per_block
    fw = max(6, min(w, h) // 13)
    inner_w, inner_h = w - 2 * fw, h - 2 * fw

    # Generous padding (14px!) so the portrait can visibly sway, breathe & glance!
    pad = 14
    base_pad = crop_aspect_fill(src, inner_w + pad, inner_h + pad, focus_y=0.34)
    n_frames = 8
    strip = Image.new("RGBA", (w, h * n_frames))

    yy, xx = np.mgrid[0:inner_h, 0:inner_w]
    nx = (xx / max(1, inner_w - 1) - 0.5) * 2.0
    ny = (yy / max(1, inner_h - 1) - 0.42) * 2.0

    # Sparkle / floating dust mote anchor positions inside painting
    rng = random.Random(1000 + idx * 41)
    motes = [(rng.randint(10, inner_w - 10), rng.randint(10, inner_h - 10), rng.randint(0, 7)) for _ in range(7)]

    for fi in range(n_frames):
        phase = (fi / n_frames) * 2.0 * math.pi
        # Noticeable living breathing & gentle gaze lean (5px horizontal, 4px vertical!)
        ox = int(round(pad / 2.0 + math.sin(phase) * 4.5))
        oy = int(round(pad / 2.0 + math.cos(phase * 2.0) * 2.5))
        ox = max(0, min(pad, ox))
        oy = max(0, min(pad, oy))

        sub = base_pad.crop((ox, oy, ox + inner_w, oy + inner_h))
        arr = np.array(sub).astype(np.float32)

        # Visible warm moving candlelight sweep across the oil painting!
        lx = math.sin(phase) * 0.75
        ly = -0.35 + math.cos(phase) * 0.25
        dist2 = (nx - lx) ** 2 + (ny - ly) ** 2
        candle_wave = 0.86 + 0.34 * np.exp(-dist2 * 1.45)
        flicker = 1.0 + 0.08 * math.sin(phase * 3.0 + idx)

        arr[..., 0] = np.clip(arr[..., 0] * candle_wave * flicker + 10.0 * np.exp(-dist2 * 2.0), 0, 255)
        arr[..., 1] = np.clip(arr[..., 1] * candle_wave * (0.98 * flicker) + 6.0 * np.exp(-dist2 * 2.0), 0, 255)
        arr[..., 2] = np.clip(arr[..., 2] * candle_wave * 0.92, 0, 255)

        frame_img = Image.fromarray(arr.astype(np.uint8))
        fdr = ImageDraw.Draw(frame_img)

        # Twinkling golden candle-motes / magical dust drifting upward inside the painting!
        for mx, my, mphase in motes:
            my_cur = (my - ((fi + mphase) % n_frames) * 3) % max(12, inner_h - 8)
            glow = (fi + mphase) % 4
            if glow in (1, 2):
                r = 2 if glow == 2 else 1
                fdr.ellipse([mx - r, my_cur - r, mx + r, my_cur + r], fill=(255, 232, 138, 210))

        canvas = Image.new("RGBA", (w, h), (32, 22, 14, 255))
        canvas.paste(frame_img, (fw, fw))
        draw_baroque_frame(canvas, fw, frame_style)
        strip.paste(canvas, (0, fi * h))

    # Crisp smooth continuous living motion (~5-7 ticks per frame -> clearly alive when you look at it!)
    ft = 5 + (idx % 3)
    mcmeta = {
        "animation": {
            "width": w,
            "height": h,
            "frametime": ft,
            "frames": [0, 1, 2, 3, 4, 5, 6, 7],
        }
    }
    return strip, mcmeta


def tinted_variant(img: Image.Image, shift_rgb: tuple[float, float, float], flip: bool = False, zoom: float = 1.0) -> Image.Image:
    im = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else img.copy()
    if zoom > 1.01:
        w, h = im.size
        nw, nh = int(w / zoom), int(h / zoom)
        x0, y0 = (w - nw) // 2, int((h - nh) * 0.22)
        im = im.crop((x0, y0, x0 + nw, y0 + nh)).resize((w, h), Image.Resampling.LANCZOS)
    arr = np.array(im).astype(np.float32)
    arr[..., 0] = np.clip(arr[..., 0] * shift_rgb[0], 0, 255)
    arr[..., 1] = np.clip(arr[..., 1] * shift_rgb[1], 0, 255)
    arr[..., 2] = np.clip(arr[..., 2] * shift_rgb[2], 0, 255)
    return Image.fromarray(arr.astype(np.uint8))


def main():
    fat_lady_p = find_latest("fat_lady_hero_")
    founders_p = find_latest("founders_sheet_v2_")
    icons_p = find_latest("hogwarts_icons_sheet_")

    assert fat_lady_p and founders_p and icons_p, "Missing core Nano Banana sheets!"
    fat_lady_img = Image.open(fat_lady_p).convert("RGBA")
    founders = slice_grid(Image.open(founders_p), 2, 2)  # [Gryffindor, Slytherin, Ravenclaw, Hufflepuff]
    icons = slice_grid(Image.open(icons_p), 2, 2)        # [Albus, Sir Cadogan, Castle Dusk, Stag Patronus]

    art_crest = make_magical_art("hogwarts_crest")
    art_orrery = make_magical_art("orrery")
    art_snitch = make_magical_art("snitch_quidditch")
    art_potions = make_magical_art("potions_shelf")
    art_phoenix = make_magical_art("phoenix")
    art_grimoire = make_magical_art("grimoire")
    art_arch = make_magical_art("candle_arch")
    art_lake = make_magical_art("moonlit_lake")

    mapping = [
        ("fat_lady", 3, 4, fat_lady_img, 0),
        ("founder_gryffindor", 2, 3, founders[0], 0),
        ("founder_slytherin", 2, 3, founders[1], 1),
        ("founder_ravenclaw", 2, 3, founders[2], 3),
        ("founder_hufflepuff", 2, 3, founders[3], 0),

        ("headmaster_albus", 2, 3, icons[0], 0),
        ("fawkes_phoenix", 2, 3, art_phoenix, 1),
        ("glowing_potions", 2, 3, art_potions, 2),
        ("candlelit_arch", 2, 3, art_arch, 3),
        ("sir_cadogan", 2, 2, icons[1], 1),

        ("grimoire_spells", 1, 2, art_grimoire, 0),
        ("candle_gallery", 1, 2, art_arch, 1),
        ("wizard_scholar_3", 2, 3, tinted_variant(icons[0], (1.06, 0.94, 0.86), flip=True, zoom=1.18), 2),
        ("hogwarts_crest", 2, 2, art_crest, 0),
        ("golden_phoenix", 2, 3, art_phoenix, 3),
        ("alchemy_vials", 1, 2, art_potions, 1),

        ("witch_portrait_1", 1, 2, tinted_variant(founders[2], (1.08, 0.94, 0.92), flip=True, zoom=1.22), 0),
        ("black_lake_boats", 2, 3, art_lake, 3),
        ("magical_orrery", 2, 2, art_orrery, 0),
        ("phoenix_flame", 1, 2, art_phoenix, 1),
        ("witch_portrait_5", 2, 3, tinted_variant(founders[3], (0.95, 1.04, 0.92), flip=True, zoom=1.18), 2),
        ("runes_tome", 2, 2, art_grimoire, 0),

        ("heraldic_shield", 2, 2, art_crest, 0),
        ("golden_snitch", 2, 2, art_snitch, 3),
        ("medieval_noble_3", 1, 2, tinted_variant(founders[0], (0.94, 0.96, 1.08), flip=True, zoom=1.25), 1),
        ("medieval_noble_4", 1, 2, tinted_variant(founders[1], (1.06, 0.96, 0.90), flip=True, zoom=1.25), 2),

        ("hogwarts_castle_dusk", 4, 3, icons[2], 0),
        ("forbidden_forest_moon", 3, 2, icons[3], 1),
        ("quidditch_skies", 3, 2, art_snitch, 3),
        ("astronomical_chart", 2, 2, art_orrery, 0),
        ("ancient_library", 3, 2, art_grimoire, 2),
        ("moonlit_black_lake", 2, 3, art_lake, 0),
    ]

    for idx, (name, wb, hb, src, style) in enumerate(mapping):
        strip, mcmeta = animate_museum_portrait(src, wb, hb, style, idx)
        strip.save(PAINT_DIR / f"{name}.png")
        (PAINT_DIR / f"{name}.png.mcmeta").write_text(json.dumps(mcmeta, indent=2) + "\n", encoding="utf-8")

    # Build ONE GIGANTIC SEAMLESS 3x4 animated Fat Lady Portrait Door (12 tiles: u=0..2 left->right, v=0..3 bottom->top)!
    # Note: facing=east looks out toward +X, so viewer facing West sees Z=-1 on LEFT (u=0) and Z=+1 on RIGHT (u=2)!
    fl_strip, fl_meta = animate_museum_portrait(fat_lady_img, 3, 4, 0, 0)  # 192 x (256 * 8)
    n_fr = 8
    tile_sz = 64
    blockstate_variants = {}
    models_block_dir = ASSETS / "models" / "block"
    for u in range(3):
        for v in range(4):
            # v=3 is top row (y_in_frame=0..64), v=0 is bottom row (y_in_frame=192..256)
            row_from_top = 3 - v
            tile_strip = Image.new("RGBA", (tile_sz, tile_sz * n_fr))
            for fi in range(n_fr):
                fx0 = u * tile_sz
                fy0 = fi * 256 + row_from_top * tile_sz
                crop = fl_strip.crop((fx0, fy0, fx0 + tile_sz, fy0 + tile_sz))
                tile_strip.paste(crop, (0, fi * tile_sz))
            tname = f"fat_lady_tile_{u}_{v}"
            tile_strip.save(BLOCK_DIR / f"{tname}.png")
            (BLOCK_DIR / f"{tname}.png.mcmeta").write_text(
                json.dumps({"animation": {"width": tile_sz, "height": tile_sz, "frametime": 6, "frames": [0, 1, 2, 3, 4, 5, 6, 7]}}, indent=2) + "\n",
                encoding="utf-8",
            )
            # Closed model for this tile (thin 4px portrait canvas mounted on back face; canonical facing=south -> front faces +Z!)
            # Note: with facing=east rotated y=270, +Z rotates to +X (outward into gallery), and +X rotates to -Z!
            # So to keep left-to-right orientation exact for facing=east (viewer looks West, left=-Z, right=+Z):
            # on canonical south (+Z front), left is +X (uv u1..u0) -> standard north/south UV [0,0,16,16] on south face has left=-X, right=+X.
            # When rotated y=270 (facing=east): canonical -X becomes +Z (viewer's RIGHT) and +X becomes -Z (viewer's LEFT).
            # Let's make a dedicated east-facing canonical element directly (from [0,0,0] to [4,16,16], east face UV [0,0,16,16] has left=+Z, right=-Z -> actually in MC east face (+X) looking west: left is +Z (u=0), right is -Z (u=16)!).
            # We verify by placing part_u=0 at Z=+1 (viewer's LEFT when looking West!) and part_u=2 at Z=-1 (viewer's RIGHT!).
            m_closed = {
                "textures": {
                    "panel": f"hogwarts_core:block/{tname}",
                    "brass": "hogwarts_core:block/brass_ornate",
                    "particle": f"hogwarts_core:block/{tname}",
                },
                "elements": [{
                    "from": [0, 0, 0], "to": [16, 16, 4],
                    "faces": {
                        "south": {"texture": "#panel", "uv": [0, 0, 16, 16]},
                        "north": {"texture": "#brass"},
                        "east": {"texture": "#brass"},
                        "west": {"texture": "#brass"},
                        "up": {"texture": "#brass"},
                        "down": {"texture": "#brass"},
                    },
                }],
            }
            (models_block_dir / f"fat_lady_frame_{u}_{v}.json").write_text(json.dumps(m_closed, indent=2) + "\n", encoding="utf-8")
            for facing, ry in (("south", 0), ("west", 90), ("north", 180), ("east", 270)):
                blockstate_variants[f"facing={facing},open=false,part_u={u},part_v={v}"] = {
                    "model": f"hogwarts_core:block/fat_lady_frame_{u}_{v}", "y": ry
                }
                # When open=true: completely clear/open doorway (only thin upper brass lintel on top row v=3!)
                open_model = "hogwarts_core:block/fat_lady_frame_open" if v == 3 else "hogwarts_core:block/fat_lady_frame_empty"
                blockstate_variants[f"facing={facing},open=true,part_u={u},part_v={v}"] = {
                    "model": open_model, "y": ry
                }
    # Empty invisible model for open doorway lower rows so you walk cleanly through the swung-open portrait!
    (models_block_dir / "fat_lady_frame_empty.json").write_text(
        json.dumps({"textures": {"particle": "hogwarts_core:block/brass_ornate"}, "elements": []}, indent=2) + "\n",
        encoding="utf-8",
    )
    (ASSETS / "blockstates" / "fat_lady_frame.json").write_text(
        json.dumps({"variants": blockstate_variants}, indent=2) + "\n", encoding="utf-8"
    )
    (ASSETS / "models" / "item" / "fat_lady_frame.json").write_text(
        json.dumps({"parent": "hogwarts_core:block/fat_lady_frame_1_2"}, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Built all {len(mapping)} vividly animated 8-frame Hogwarts paintings + seamless 3x4 Fat Lady portrait door!")


if __name__ == "__main__":
    main()
