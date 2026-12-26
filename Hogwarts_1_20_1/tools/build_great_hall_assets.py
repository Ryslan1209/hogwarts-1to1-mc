"""Generate high-craft 32x32 textures, animated Enchanted Ceiling, 3D JSON models,
blockstates, and Russian/English lang entries for Object #2 Great Hall custom blocks:
- hogwarts_core:enchanted_ceiling (8-frame twinkling night sky + drifting silver clouds)
- hogwarts_core:owl_lectern (3D Dumbledore golden spread-wing owl lectern + parchment)
- hogwarts_core:sorting_hat (3D weathered leather Sorting Hat atop 3-legged oak stool)
- hogwarts_core:feast_platter (3D golden banquet platter with roast, potatoes, pie, grapes)
- hogwarts_core:house_banner_gryffindor / hufflepuff / ravenclaw / slytherin
  (3-block-tall heraldic velvet banners with gold embroidery & crest emblems!)
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1")
RES = ROOT / "mod_src" / "hogwarts_core" / "src" / "main" / "resources" / "assets" / "hogwarts_core"
TEX = RES / "textures" / "block"
BS = RES / "blockstates"
MB = RES / "models" / "block"
MI = RES / "models" / "item"
LANG = RES / "lang"


def save_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ============================================================================
# 1. ENCHANTED CEILING (8-FRAME ANIMATED TWINKLING NIGHT SKY + SILVER CLOUDS)
# ============================================================================

def build_enchanted_ceiling() -> None:
    w, h = 32, 32
    frames = 8
    strip = Image.new("RGBA", (w, h * frames), (10, 12, 30, 255))

    rng = random.Random(19910901)
    # Fixed starfield (x, y, base_brightness, phase, color)
    stars = []
    for _ in range(28):
        sx = rng.randint(1, w - 2)
        sy = rng.randint(1, h - 2)
        phase = rng.uniform(0, math.tau)
        col = rng.choice([(255, 248, 210), (220, 236, 255), (255, 224, 150), (200, 220, 255)])
        size = 2 if rng.random() < 0.22 else 1
        stars.append((sx, sy, phase, col, size))

    for f in range(frames):
        t = f / frames * math.tau
        img = Image.new("RGBA", (w, h), (11, 14, 34, 255))
        px = img.load()
        # Seamless drifting twilight nebula / nocturnal silver clouds (tileable in x & y!)
        for y in range(h):
            for x in range(w):
                ax = x / w * math.tau
                ay = y / h * math.tau
                c1 = math.sin(ax + t) * math.cos(ay - t * 0.5)
                c2 = math.sin(ax * 2.0 - ay + t) * 0.5
                c3 = math.cos(ay * 2.0 + ax * 0.5 - t) * 0.35
                cloud = max(0.0, (c1 + c2 + c3 + 0.65) / 2.5)
                # Deep midnight velvet indigo -> mystical silver-violet mist
                r = int(min(255, 11 + cloud * 44))
                g = int(min(255, 15 + cloud * 52))
                b = int(min(255, 38 + cloud * 88))
                px[x, y] = (r, g, b, 255)

        # Twinkling stars with gentle halo
        for sx, sy, phase, (sr, sg, sb), size in stars:
            twinkle = 0.48 + 0.52 * math.sin(t + phase)
            r0, g0, b0, _ = px[sx, sy]
            nr = int(min(255, r0 + (sr - r0) * twinkle))
            ng = int(min(255, g0 + (sg - g0) * twinkle))
            nb = int(min(255, b0 + (sb - b0) * twinkle))
            px[sx, sy] = (nr, ng, nb, 255)
            if size == 2 and twinkle > 0.62:
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = (sx + ox) % w, (sy + oy) % h
                    br, bg, bb, _ = px[nx, ny]
                    glow = (twinkle - 0.5) * 0.65
                    px[nx, ny] = (
                        int(min(255, br + (sr - br) * glow)),
                        int(min(255, bg + (sg - bg) * glow)),
                        int(min(255, bb + (sb - bb) * glow)),
                        255,
                    )

        strip.paste(img, (0, f * h))

    strip.save(TEX / "enchanted_ceiling.png")
    save_json(TEX / "enchanted_ceiling.png.mcmeta", {
        "animation": {"frametime": 5, "interpolate": True, "width": w, "height": h}
    })
    save_json(MB / "enchanted_ceiling.json", {
        "parent": "minecraft:block/cube_all",
        "textures": {"all": "hogwarts_core:block/enchanted_ceiling"},
    })
    save_json(BS / "enchanted_ceiling.json", {
        "variants": {"": {"model": "hogwarts_core:block/enchanted_ceiling"}}
    })
    save_json(MI / "enchanted_ceiling.json", {"parent": "hogwarts_core:block/enchanted_ceiling"})


# ============================================================================
# 2. SHARED HIGH-CRAFT MATERIAL TEXTURES (BURNISHED GOLD, CARVED OAK, LEATHER, FEAST)
# ============================================================================

def build_craft_textures() -> None:
    rng = random.Random(4207)

    # Burnished antique Hogwarts gold (for Owl Lectern & Feast Platter)
    gold = Image.new("RGBA", (32, 32))
    gpx = gold.load()
    for y in range(32):
        for x in range(32):
            v = math.sin(x * 0.45) * 8 + math.cos(y * 0.4) * 8 + rng.randint(-6, 6)
            edge = -22 if (x in (0, 31) or y in (0, 31)) else (16 if (x in (1, 30) or y in (1, 30)) else 0)
            r = max(120, min(255, int(218 + v + edge)))
            g = max(85, min(230, int(172 + v * 0.8 + edge)))
            b = max(20, min(115, int(52 + v * 0.4 + edge * 0.5)))
            gpx[x, y] = (r, g, b, 255)
    gold.save(TEX / "hogwarts_gold.png")

    # Illuminated Hogwarts parchment scroll
    parch = Image.new("RGBA", (32, 32), (236, 220, 182, 255))
    d = ImageDraw.Draw(parch)
    d.rectangle([0, 0, 31, 31], outline=(168, 132, 74, 255), width=2)
    for row in range(5, 27, 4):
        d.line([(5, row), (26 if row != 25 else 18, row)], fill=(72, 50, 34, 255), width=1)
    # Crimson wax seal
    d.ellipse([21, 21, 27, 27], fill=(168, 26, 26, 255), outline=(218, 174, 62, 255))
    parch.save(TEX / "hogwarts_parchment.png")

    # Weathered stitched Sorting Hat leather
    hat = Image.new("RGBA", (32, 32))
    hpx = hat.load()
    for y in range(32):
        for x in range(32):
            grain = math.sin(x * 0.3 + y * 0.2) * 7 + rng.randint(-8, 8)
            patch = -12 if (10 <= x <= 20 and 12 <= y <= 20) else 0
            r = max(35, min(140, int(88 + grain + patch)))
            g = max(24, min(105, int(60 + grain * 0.7 + patch)))
            b = max(14, min(75, int(38 + grain * 0.5 + patch)))
            hpx[x, y] = (r, g, b, 255)
    hd = ImageDraw.Draw(hat)
    # Stitches + expressive Sorting Hat crease
    for sx in range(4, 28, 4):
        hd.line([(sx, 18), (sx + 2, 18)], fill=(42, 26, 16, 255))
    hd.line([(7, 22), (14, 25), (24, 21)], fill=(30, 18, 10, 255), width=2)
    hat.save(TEX / "sorting_hat_leather.png")

    # Golden roasted banquet feast texture
    roast = Image.new("RGBA", (32, 32))
    rpx = roast.load()
    for y in range(32):
        for x in range(32):
            g = math.sin(x * 0.5) * 10 + rng.randint(-8, 8)
            r = max(110, min(230, int(176 + g)))
            gr = max(55, min(150, int(98 + g * 0.7)))
            b = max(20, min(70, int(40 + g * 0.4)))
            rpx[x, y] = (r, gr, b, 255)
    roast.save(TEX / "feast_roast.png")

    # Warm ivory beeswax candle texture & bright golden flame texture (for animated FloatingCandleRenderer)
    wax = Image.new("RGBA", (16, 16))
    wpx = wax.load()
    for y in range(16):
        for x in range(16):
            drip = -14 if (y < 4 and (x + y) % 5 == 0) else 0
            v = rng.randint(-6, 6) + drip
            wpx[x, y] = (
                max(180, min(255, 248 + v)),
                max(165, min(248, 236 + v)),
                max(130, min(225, 206 + v)),
                255,
            )
    wax.save(TEX / "candle_wax.png")

    flame = Image.new("RGBA", (16, 16))
    fpx = flame.load()
    for y in range(16):
        for x in range(16):
            t = 1.0 - (y / 15.0)
            r = 255
            g = int(175 + 75 * t)
            b = int(45 + 150 * (t ** 1.6))
            fpx[x, y] = (r, g, b, 255)
    flame.save(TEX / "candle_flame.png")


# ============================================================================
# 3. 3D MODELS & BLOCKSTATES: OWL LECTERN, SORTING HAT, FEAST PLATTER
# ============================================================================

def _horizontal_bs(name: str) -> None:
    save_json(BS / f"{name}.json", {
        "variants": {
            "facing=north": {"model": f"hogwarts_core:block/{name}", "y": 180},
            "facing=east":  {"model": f"hogwarts_core:block/{name}", "y": 270},
            "facing=south": {"model": f"hogwarts_core:block/{name}", "y": 0},
            "facing=west":  {"model": f"hogwarts_core:block/{name}", "y": 90},
        }
    })
    save_json(MI / f"{name}.json", {"parent": f"hogwarts_core:block/{name}"})


def build_owl_lectern() -> None:
    # Sculpted 3D Dumbledore Golden Owl Lectern (base, pillar, spread golden owl wings, angled parchment desk!)
    save_json(MB / "owl_lectern.json", {
        "textures": {
            "oak": "hogwarts_core:block/hogwarts_wainscot",
            "gold": "hogwarts_core:block/hogwarts_gold",
            "paper": "hogwarts_core:block/hogwarts_parchment",
            "particle": "hogwarts_core:block/hogwarts_gold",
        },
        "elements": [
            # Stepped dark-oak base
            {"from": [2, 0, 2], "to": [14, 2, 14], "faces": {f: {"texture": "#oak"} for f in ("north","south","east","west","up","down")}},
            {"from": [4, 2, 4], "to": [12, 4, 12], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            # Central golden carved column
            {"from": [6, 4, 6], "to": [10, 12, 10], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            # Golden Owl body & sculpted head looking south (+Z)
            {"from": [5.5, 6, 9], "to": [10.5, 11.5, 12], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [6.5, 11, 9.5], "to": [9.5, 13.5, 12.2], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            # Spread golden Owl wings (left & right swept back & outward!)
            {"from": [0.5, 8.5, 7], "to": [6, 13, 10], "rotation": {"origin": [6, 10, 8.5], "axis": "z", "angle": 22.5},
             "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [10, 8.5, 7], "to": [15.5, 13, 10], "rotation": {"origin": [10, 10, 8.5], "axis": "z", "angle": -22.5},
             "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            # Slanted oak reading shelf + golden rim
            {"from": [2, 12, 3], "to": [14, 13.5, 13], "rotation": {"origin": [8, 12.5, 8], "axis": "x", "angle": 22.5},
             "faces": {f: {"texture": "#oak"} for f in ("north","south","east","west","up","down")}},
            # Illuminated parchment speech scroll resting on lectern
            {"from": [3.5, 13.5, 4.5], "to": [12.5, 14.3, 11.5], "rotation": {"origin": [8, 12.5, 8], "axis": "x", "angle": 22.5},
             "faces": {f: {"texture": "#paper"} for f in ("north","south","east","west","up","down")}},
        ],
    })
    save_json(BS / "owl_lectern.json", {
        "variants": {
            f"facing={f},half={h}": {"model": "hogwarts_core:block/owl_lectern", "y": rot}
            for f, rot in (("north", 180), ("east", 270), ("south", 0), ("west", 90))
            for h in ("lower", "upper")
        }
    })
    save_json(MI / "owl_lectern.json", {"parent": "hogwarts_core:block/owl_lectern"})


def build_sorting_hat() -> None:
    # 3D Carved Wooden Stool + Weathered Pointed Sorting Hat perched on top!
    save_json(MB / "sorting_hat.json", {
        "textures": {
            "wood": "hogwarts_core:block/hogwarts_wainscot",
            "hat": "hogwarts_core:block/sorting_hat_leather",
            "particle": "hogwarts_core:block/sorting_hat_leather",
        },
        "elements": [
            # 4 wooden stool legs
            {"from": [4, 0, 4], "to": [5.5, 7, 5.5], "faces": {f: {"texture": "#wood"} for f in ("north","south","east","west","up","down")}},
            {"from": [10.5, 0, 4], "to": [12, 7, 5.5], "faces": {f: {"texture": "#wood"} for f in ("north","south","east","west","up","down")}},
            {"from": [4, 0, 10.5], "to": [5.5, 7, 12], "faces": {f: {"texture": "#wood"} for f in ("north","south","east","west","up","down")}},
            {"from": [10.5, 0, 10.5], "to": [12, 7, 12], "faces": {f: {"texture": "#wood"} for f in ("north","south","east","west","up","down")}},
            # Roundish stool seat
            {"from": [3, 7, 3], "to": [13, 8.5, 13], "faces": {f: {"texture": "#wood"} for f in ("north","south","east","west","up","down")}},
            # Wide crooked Sorting Hat brim
            {"from": [2, 8.5, 2], "to": [14, 9.6, 14], "faces": {f: {"texture": "#hat"} for f in ("north","south","east","west","up","down")}},
            # Lower creased hat crown
            {"from": [4.2, 9.6, 4.2], "to": [11.8, 12.6, 11.8], "faces": {f: {"texture": "#hat"} for f in ("north","south","east","west","up","down")}},
            # Mid crooked tilted hat cone (valid Minecraft angle: 22.5!)
            {"from": [5.4, 12.2, 5.2], "to": [10.6, 15.0, 10.4], "rotation": {"origin": [8, 12.5, 8], "axis": "z", "angle": 22.5},
             "faces": {f: {"texture": "#hat"} for f in ("north","south","east","west","up","down")}},
            # Drooping wizard hat tip!
            {"from": [6.5, 14.2, 6.2], "to": [9.6, 17.2, 9.2], "rotation": {"origin": [8, 14.8, 8], "axis": "x", "angle": -22.5},
             "faces": {f: {"texture": "#hat"} for f in ("north","south","east","west","up","down")}},
        ],
    })
    _horizontal_bs("sorting_hat")


def build_feast_platter() -> None:
    # 3D Golden Banquet Feast Platter heaped with roast turkey, golden potatoes, pie & ruby berries!
    save_json(MB / "feast_platter.json", {
        "textures": {
            "gold": "hogwarts_core:block/hogwarts_gold",
            "roast": "hogwarts_core:block/feast_roast",
            "rim": "minecraft:block/gold_block",
            "herb": "minecraft:block/moss_block",
            "wine": "minecraft:block/crimson_nylium",
            "particle": "hogwarts_core:block/hogwarts_gold",
        },
        "elements": [
            # Burnished golden oval platter base + raised scalloped rim
            {"from": [1.5, 0, 2.5], "to": [14.5, 1.0, 13.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [1.0, 0.8, 2.0], "to": [15.0, 1.6, 3.0], "faces": {f: {"texture": "#rim"} for f in ("north","south","east","west","up","down")}},
            {"from": [1.0, 0.8, 13.0], "to": [15.0, 1.6, 14.0], "faces": {f: {"texture": "#rim"} for f in ("north","south","east","west","up","down")}},
            # Fresh herb garnish bed
            {"from": [2.5, 1.0, 3.5], "to": [13.5, 1.4, 12.5], "faces": {f: {"texture": "#herb"} for f in ("north","south","east","west","up","down")}},
            # Glazed golden-brown roast turkey/chicken centerpiece
            {"from": [4.5, 1.4, 4.8], "to": [11.5, 5.2, 10.6], "faces": {f: {"texture": "#roast"} for f in ("north","south","east","west","up","down")}},
            {"from": [5.5, 5.0, 5.6], "to": [10.5, 6.0, 9.8], "faces": {f: {"texture": "#roast"} for f in ("north","south","east","west","up","down")}},
            # Roasted drumsticks on sides
            {"from": [3.2, 1.5, 5.5], "to": [4.8, 3.3, 9.5], "faces": {f: {"texture": "#roast"} for f in ("north","south","east","west","up","down")}},
            {"from": [11.2, 1.5, 5.5], "to": [12.8, 3.3, 9.5], "faces": {f: {"texture": "#roast"} for f in ("north","south","east","west","up","down")}},
            # Golden baked potatoes & ruby grapes beside the roast
            {"from": [3.0, 1.4, 10.5], "to": [6.5, 2.8, 12.3], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [9.5, 1.4, 10.5], "to": [13.0, 3.0, 12.3], "faces": {f: {"texture": "#wine"} for f in ("north","south","east","west","up","down")}},
        ],
    })
    _horizontal_bs("feast_platter")


# ============================================================================
# 4. FOUR 3-BLOCK-TALL HERALDIC VELVET HOUSE BANNERS (32x96 HIGH-CRAFT CRESTS!)
# ============================================================================

def _draw_house_crest(draw: ImageDraw.ImageDraw, house: str, accent: tuple[int, int, int], trim: tuple[int, int, int]) -> None:
    """Draw a bold, unmistakable medieval Hogwarts House silhouette emblem centered in (0..31, 32..63)."""
    cx, cy = 16, 48
    # Shield escutcheon behind crest
    shield = [(6, 36), (26, 36), (26, 51), (16, 61), (6, 51)]
    draw.polygon(shield, fill=trim, outline=accent)
    inner = [(8, 38), (24, 38), (24, 50), (16, 58), (8, 50)]
    draw.polygon(inner, fill=accent)

    if house == "gryffindor":
        # Golden Rampant Lion silhouette on crimson shield
        draw.polygon(inner, fill=(138, 18, 22, 255))
        g = (242, 198, 64, 255)
        # Crowned lion mane + head + rampant torso + raised paws + curved tail
        draw.ellipse([12, 39, 20, 46], fill=g)
        draw.rectangle([13, 45, 19, 53], fill=g)
        draw.line([(13, 46), (9, 43)], fill=g, width=2)
        draw.line([(19, 46), (23, 43)], fill=g, width=2)
        draw.line([(14, 52), (11, 56)], fill=g, width=2)
        draw.line([(18, 52), (21, 56)], fill=g, width=2)
        draw.line([(19, 51), (22, 48), (21, 45)], fill=g, width=1)
    elif house == "slytherin":
        # Silver Coiled Serpent silhouette on emerald shield
        draw.polygon(inner, fill=(18, 86, 46, 255))
        s = (224, 232, 238, 255)
        pts = [(12, 41), (18, 40), (21, 43), (18, 46), (11, 48), (11, 51), (19, 53), (17, 56), (13, 56)]
        draw.line(pts, fill=s, width=3)
        draw.ellipse([10, 39, 15, 43], fill=s)
        draw.point((11, 40), fill=(30, 180, 60, 255))
    elif house == "ravenclaw":
        # Bronze-Gold Spread-Winged Eagle on sapphire shield
        draw.polygon(inner, fill=(22, 44, 114, 255))
        b = (214, 158, 78, 255)
        # Spread wings + torso + head + tail feathers
        draw.polygon([(16, 44), (9, 41), (10, 47), (15, 48)], fill=b)
        draw.polygon([(16, 44), (23, 41), (22, 47), (17, 48)], fill=b)
        draw.ellipse([14, 40, 18, 44], fill=b)
        draw.rectangle([14, 44, 18, 52], fill=b)
        draw.polygon([(13, 52), (19, 52), (16, 57)], fill=b)
    elif house == "hufflepuff":
        # Charcoal-Black Badger silhouette on warm canary-gold shield
        draw.polygon(inner, fill=(226, 178, 36, 255))
        dk = (32, 30, 28, 255)
        wh = (242, 238, 226, 255)
        draw.ellipse([10, 44, 22, 53], fill=dk)
        draw.ellipse([12, 40, 20, 47], fill=dk)
        # Iconic badger white facial stripes
        draw.line([(14, 41), (14, 46)], fill=wh, width=1)
        draw.line([(18, 41), (18, 46)], fill=wh, width=1)
        draw.rectangle([11, 51, 14, 55], fill=dk)
        draw.rectangle([18, 51, 21, 55], fill=dk)


def build_house_banners() -> None:
    specs = {
        "gryffindor": ((142, 20, 24), (228, 178, 46), (92, 12, 16)),
        "hufflepuff": ((214, 166, 28), (36, 34, 32), (146, 108, 16)),
        "ravenclaw":  ((22, 46, 118), (198, 142, 68), (14, 28, 76)),
        "slytherin":  ((20, 92, 48),  (208, 216, 224), (12, 56, 30)),
    }

    for house, (primary, accent, shadow) in specs.items():
        # Full 32x96 seamless vertical velvet tapestry sliced into top / middle / bottom (32x32 each!)
        full = Image.new("RGBA", (32, 96), (0, 0, 0, 0))
        px = full.load()
        rng = random.Random(hash(house) & 0xFFFF)

        for y in range(96):
            # Swallowtail V-cut at bottom (y=76..95)
            for x in range(2, 30):
                if y >= 78:
                    notch = (y - 78) * 0.68
                    if abs(x - 15.5) < notch:
                        continue
                # Vertical velvet drape folds + woven grain
                fold = math.sin(x * 0.58) * 14 + rng.randint(-5, 5)
                # Diagonal house accent bands in top & bottom thirds
                is_border = (x in (2, 3, 28, 29)) or (y in (3, 4))
                is_band = (14 <= y <= 17) or (20 <= y <= 21) or (68 <= y <= 71)
                if y <= 2:
                    # Gold horizontal hanging dowel bar at very top
                    col = (218, 174, 56)
                elif is_border or is_band:
                    col = accent
                elif y >= 76 and abs(abs(x - 15.5) - max(0, (y - 78) * 0.68)) < 2.1:
                    # Gold braided hem along swallowtail
                    col = accent
                else:
                    col = primary
                r = max(0, min(255, int(col[0] + fold)))
                g = max(0, min(255, int(col[1] + fold)))
                b = max(0, min(255, int(col[2] + fold)))
                px[x, y] = (r, g, b, 255)

        draw = ImageDraw.Draw(full)
        # Gold rod finials on top corners
        draw.rectangle([0, 0, 31, 2], fill=(228, 184, 62, 255))
        _draw_house_crest(draw, house, accent + (255,), shadow + (255,))

        parts = [("top", 0), ("middle", 32), ("bottom", 64)]
        bname = f"house_banner_{house}"
        variants = {}
        for pname, y0 in parts:
            tile = full.crop((0, y0, 32, y0 + 32))
            tname = f"{bname}_{pname}"
            tile.save(TEX / f"{tname}.png")

            # Double-sided thin hanging tapestry mesh (with top gold rod on 'top' part!)
            elems = [
                {
                    "from": [1, 0, 7.5], "to": [15, 16, 8.5],
                    "faces": {
                        "north": {"uv": [0, 0, 16, 16], "texture": "#banner"},
                        "south": {"uv": [0, 0, 16, 16], "texture": "#banner"},
                        "east":  {"uv": [14, 0, 15, 16], "texture": "#banner"},
                        "west":  {"uv": [1, 0, 2, 16], "texture": "#banner"},
                        "up":    {"uv": [0, 0, 16, 1], "texture": "#banner"},
                        "down":  {"uv": [0, 15, 16, 16], "texture": "#banner"},
                    },
                }
            ]
            if pname == "top":
                elems.append({
                    "from": [0, 14.5, 7], "to": [16, 16, 9],
                    "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")},
                })

            save_json(MB / f"{tname}.json", {
                "render_type": "minecraft:cutout",
                "textures": {
                    "banner": f"hogwarts_core:block/{tname}",
                    "gold": "hogwarts_core:block/hogwarts_gold",
                    "particle": f"hogwarts_core:block/{tname}",
                },
                "elements": elems,
            })
            for facing, yrot in (("south", 0), ("west", 90), ("north", 180), ("east", 270)):
                variants[f"facing={facing},part={pname}"] = {
                    "model": f"hogwarts_core:block/{tname}",
                    "y": yrot,
                }

        save_json(BS / f"{bname}.json", {"variants": variants})
        save_json(MI / f"{bname}.json", {"parent": f"hogwarts_core:block/{bname}_middle"})


def update_lang_files() -> None:
    ru_path = LANG / "ru_ru.json"
    en_path = LANG / "en_us.json"
    ru = json.loads(ru_path.read_text(encoding="utf-8")) if ru_path.exists() else {}
    en = json.loads(en_path.read_text(encoding="utf-8")) if en_path.exists() else {}

    ru.update({
        "block.hogwarts_core.enchanted_ceiling": "Зачарованный звёздный потолок Большого зала",
        "block.hogwarts_core.owl_lectern": "Золотая трибуна-орёл профессора Дамблдора",
        "block.hogwarts_core.sorting_hat": "Распределяющая шляпа",
        "block.hogwarts_core.feast_platter": "Золотое пиршественное блюдо Хогвартса",
        "block.hogwarts_core.house_banner_gryffindor": "Знамя факультета Гриффиндор",
        "block.hogwarts_core.house_banner_hufflepuff": "Знамя факультета Пуффендуй",
        "block.hogwarts_core.house_banner_ravenclaw": "Знамя факультета Когтевран",
        "block.hogwarts_core.house_banner_slytherin": "Знамя факультета Слизерин",
        "block.hogwarts_core.stair_safety_gate": "Магический барьер площадки лестницы",
        "block.hogwarts_core.hagrid_lantern": "Фонарь Хагрида у причала",
    })
    en.update({
        "block.hogwarts_core.enchanted_ceiling": "Enchanted Starry Great Hall Ceiling",
        "block.hogwarts_core.owl_lectern": "Dumbledore's Golden Owl Lectern",
        "block.hogwarts_core.sorting_hat": "The Sorting Hat",
        "block.hogwarts_core.feast_platter": "Golden Hogwarts Feast Platter",
        "block.hogwarts_core.house_banner_gryffindor": "Gryffindor House Banner",
        "block.hogwarts_core.house_banner_hufflepuff": "Hufflepuff House Banner",
        "block.hogwarts_core.house_banner_ravenclaw": "Ravenclaw House Banner",
        "block.hogwarts_core.house_banner_slytherin": "Slytherin House Banner",
        "block.hogwarts_core.stair_safety_gate": "Magical Staircase Safety Barrier",
        "block.hogwarts_core.hagrid_lantern": "Hagrid's Boathouse Beacon Lantern",
    })
    save_json(ru_path, ru)
    save_json(en_path, en)


def build_stair_safety_gate_and_tags() -> None:
    """Build ornate wrought-iron + gold Hogwarts safety barrier models (closed/open)
    and fix minecraft:stairs data tag root path (data/minecraft/tags/blocks/stairs.json)!
    """
    save_json(MB / "stair_safety_gate_closed.json", {
        "textures": {
            "iron": "minecraft:block/deepslate_tiles",
            "gold": "hogwarts_core:block/hogwarts_gold",
            "particle": "minecraft:block/deepslate_tiles",
        },
        "elements": [
            # Heavy horizontal wrought-iron & gold rails
            {"from": [0, 0, 7], "to": [16, 2, 9], "faces": {f: {"texture": "#iron"} for f in ("north","south","east","west","up","down")}},
            {"from": [0, 13.5, 6.5], "to": [16, 15.5, 9.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [0, 7.2, 7.2], "to": [16, 8.6, 8.8], "faces": {f: {"texture": "#iron"} for f in ("north","south","east","west","up","down")}},
            # Vertical Gothic iron bars with golden center diamond finial
            {"from": [2, 2, 7.3], "to": [3.5, 13.5, 8.7], "faces": {f: {"texture": "#iron"} for f in ("north","south","east","west","up","down")}},
            {"from": [7.2, 2, 7.2], "to": [8.8, 14.0, 8.8], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [12.5, 2, 7.3], "to": [14, 13.5, 8.7], "faces": {f: {"texture": "#iron"} for f in ("north","south","east","west","up","down")}},
        ],
    })
    # Open state: flush low golden brass threshold strip (walk right over seamlessly!)
    save_json(MB / "stair_safety_gate_open.json", {
        "textures": {
            "gold": "hogwarts_core:block/hogwarts_gold",
            "particle": "hogwarts_core:block/hogwarts_gold",
        },
        "elements": [
            {"from": [0, 0, 6.5], "to": [16, 0.8, 9.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
        ],
    })
    variants = {}
    for facing, rot in (("south", 0), ("west", 90), ("north", 180), ("east", 270)):
        variants[f"facing={facing},open=false"] = {"model": "hogwarts_core:block/stair_safety_gate_closed", "y": rot}
        variants[f"facing={facing},open=true"] = {"model": "hogwarts_core:block/stair_safety_gate_open", "y": rot}
    save_json(BS / "stair_safety_gate.json", {"variants": variants})
    save_json(MI / "stair_safety_gate.json", {"parent": "hogwarts_core:block/stair_safety_gate_closed"})

    # Hagrid's Boathouse Brass Beacon Lantern (3D sculpted brass & glowing amber glass!)
    save_json(MB / "hagrid_lantern.json", {
        "textures": {
            "iron": "minecraft:block/deepslate_tiles",
            "gold": "hogwarts_core:block/hogwarts_gold",
            "glow": "hogwarts_core:block/candle_flame",
            "particle": "hogwarts_core:block/hogwarts_gold",
        },
        "elements": [
            {"from": [4, 0, 4], "to": [12, 2, 12], "faces": {f: {"texture": "#iron"} for f in ("north","south","east","west","up","down")}},
            {"from": [5, 2, 5], "to": [11, 10, 11], "faces": {f: {"texture": "#glow"} for f in ("north","south","east","west","up","down")}},
            # Corner brass cage mullions
            {"from": [4.5, 2, 4.5], "to": [5.5, 10.5, 5.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [10.5, 2, 4.5], "to": [11.5, 10.5, 5.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [4.5, 2, 10.5], "to": [5.5, 10.5, 11.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [10.5, 2, 10.5], "to": [11.5, 10.5, 11.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            # Tapered brass lantern hood & handle ring
            {"from": [3.5, 10, 3.5], "to": [12.5, 11.6, 12.5], "faces": {f: {"texture": "#iron"} for f in ("north","south","east","west","up","down")}},
            {"from": [5.5, 11.6, 5.5], "to": [10.5, 13.0, 10.5], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
            {"from": [7.0, 13.0, 7.0], "to": [9.0, 14.8, 9.0], "faces": {f: {"texture": "#gold"} for f in ("north","south","east","west","up","down")}},
        ],
    })
    save_json(BS / "hagrid_lantern.json", {"variants": {"": {"model": "hogwarts_core:block/hagrid_lantern"}}})
    save_json(MI / "hagrid_lantern.json", {"parent": "hogwarts_core:block/hagrid_lantern"})

    # Fix minecraft:stairs tag path: data/minecraft/tags/blocks/stairs.json (and remove old wrong path!)
    data_root = ROOT / "mod_src" / "hogwarts_core" / "src" / "main" / "resources" / "data"
    save_json(data_root / "minecraft" / "tags" / "blocks" / "stairs.json", {
        "replace": False,
        "values": [
            "hogwarts_core:carpeted_limestone_stair",
            "hogwarts_core:trick_step",
        ],
    })
    bad_tag = data_root / "hogwarts_core" / "minecraft" / "tags" / "blocks" / "stairs.json"
    if bad_tag.exists():
        bad_tag.unlink()


def main() -> None:
    print("Generating Great Hall custom assets (textures, 3D JSON models, blockstates, lang)...")
    build_enchanted_ceiling()
    build_craft_textures()
    build_owl_lectern()
    build_sorting_hat()
    build_feast_platter()
    build_house_banners()
    build_stair_safety_gate_and_tags()
    update_lang_files()
    print("OK! All Great Hall assets generated cleanly.")


if __name__ == "__main__":
    main()
