"""Independent Anvil 1.20.1 readback validator & architectural preview renderer
for Object #2: Entrance Hall & Great Hall (connected to Object #1 Grand Staircase Tower).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import render_tower_previews as rtp

WORLD = ROOT / "game_instance" / "saves" / "Hogwarts_1to1"
PREV = ROOT / "previews" / "02_entrance_and_great_hall"
ART = ROOT / "artifacts" / "02_entrance_and_great_hall"
PREV.mkdir(parents=True, exist_ok=True)
ART.mkdir(parents=True, exist_ok=True)

# Extend color map with Object #2 Great Hall custom & furniture blocks
rtp.COLOR_MAP.update({
    "hogwarts_core:enchanted_ceiling": (26, 36, 92),
    "hogwarts_core:owl_lectern": (236, 192, 62),
    "hogwarts_core:sorting_hat": (106, 72, 46),
    "hogwarts_core:feast_platter": (232, 168, 64),
    "hogwarts_core:house_banner_gryffindor": (176, 28, 34),
    "hogwarts_core:house_banner_hufflepuff": (228, 182, 38),
    "hogwarts_core:house_banner_ravenclaw": (34, 68, 158),
    "hogwarts_core:house_banner_slytherin": (28, 128, 66),
    "decorative_blocks:dark_oak_beam": (64, 42, 22),
    "decorative_blocks:dark_oak_support": (74, 48, 26),
    "supplementaries:sconce_wall_nether_brass": (250, 200, 82),
    "supplementaries:candle_holder_red": (232, 82, 72),
    "supplementaries:candle_holder_yellow": (252, 224, 96),
    "supplementaries:candle_holder_blue": (92, 146, 238),
    "supplementaries:candle_holder_green": (82, 206, 114),
    "supplementaries:goblet": (238, 198, 72),
    "supplementaries:pancake": (224, 174, 92),
    "amendments:double_cake": (244, 234, 218),
    "minecraft:red_stained_glass_pane": (196, 48, 52),
    "minecraft:deepslate_tile_slab": (52, 54, 62),
    "minecraft:deepslate_tile_wall": (60, 62, 70),
    "minecraft:iron_block": (192, 196, 204),
    "minecraft:iron_bars": (82, 86, 94),
})


def color_of(name: str) -> tuple[int, int, int]:
    return rtp.COLOR_MAP.get(name, (148, 140, 130))


def render_iso_silhouette(blocks: dict) -> None:
    """Isometric dusk render of Tower + Entrance Hall + Great Hall + Black Lake Cliff."""
    W, H = 1400, 1000
    img = Image.new("RGB", (W, H), (22, 26, 48))
    draw = ImageDraw.Draw(img)
    # Warm golden-indigo Hogwarts twilight sky gradient
    for y in range(H):
        t = y / H
        r = int(20 + 62 * (t ** 1.4))
        g = int(24 + 44 * (t ** 1.3))
        b = int(52 + 48 * (1.0 - abs(t - 0.45)))
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # Painter's algorithm from NW->SE, bottom->top (view from NE looking SW so Great Hall & Tower & Lake shine!)
    # Screen mapping: sx = W/2 + (z + x) * s_x, sy = H*0.72 + (x - z) * s_y - (y - 64) * s_z
    # Wait: let's view from North-East looking South-West!
    # Moving +x (East) goes LEFT-DOWN, moving +z (South) goes RIGHT-DOWN!
    scale_x = 4.2
    scale_y = 2.1
    scale_z = 4.4
    ox_c, oy_c = W * 0.56, H * 0.68

    # Sample surface blocks only (huge speedup, crisp silhouette!)
    surf = []
    for (x, y, z), name in blocks.items():
        if x < -52 or x > 52 or z < -145 or z > 42 or y < 34:
            continue
        # Only draw exposed blocks (neighbor toward NE-up is empty)
        if (x + 1, y, z) in blocks and (x, y, z - 1) in blocks and (x, y + 1, z) in blocks:
            continue
        # Depth key from back (SW: -x, +z) to front (NE: +x, -z)
        depth = (x - z) * 1000 + y
        surf.append((depth, x, y, z, name))
    surf.sort(key=lambda item: item[0])

    px = img.load()
    for _, x, y, z, name in surf:
        # Center around (0, 64, -55)
        dx = x
        dz = z + 55
        sx = int(ox_c + (-dx + dz) * scale_x)
        sy = int(oy_c + (dx + dz) * scale_y - (y - 64) * scale_z)
        if sx < 2 or sx >= W - 4 or sy < 2 or sy >= H - 4:
            continue
        r, g, b = color_of(name)
        # Subtle directional lighting (top bright, east warm, north cool)
        if (x, y + 1, z) not in blocks:
            f = 1.08
        elif (x + 1, y, z) not in blocks:
            f = 0.96
        else:
            f = 0.80
        col = (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f)))
        for ox in range(4):
            for oy in range(4):
                px[sx + ox, sy + oy] = col

    draw.rectangle([16, 16, 650, 62], fill=(14, 16, 28))
    draw.text((28, 28), "HOGWARTS 1:1 — Object #1 Tower + Object #2 Entrance Hall & Great Hall over Black Lake", fill=(246, 218, 128))
    img.save(PREV / "01_castle_silhouette_iso.png")


def render_longitudinal_section(blocks: dict) -> None:
    """Cutaway along X=-2..+2 (Z=-135..-14, Y=30..130) showing Entrance Hall, Great Hall, Trusses, Sky, High Table."""
    z0, z1 = -135, -14
    y0, y1 = 30, 130
    cell = 9
    W = (z1 - z0 + 1) * cell
    H = (y1 - y0 + 1) * cell
    img = Image.new("RGB", (W, H), (16, 20, 40))
    draw = ImageDraw.Draw(img)

    for z in range(z0, z1 + 1):
        for y in range(y0, y1 + 1):
            # Look from East into X=0..−15 (pick nearest non-air block from X=0 to X=-14)
            chosen = None
            depth_fade = 1.0
            for d, x in enumerate((0, -1, -2, -5, -6, -11, -12, -15, -16)):
                b = blocks.get((x, y, z))
                if b:
                    chosen = b
                    depth_fade = max(0.55, 1.0 - d * 0.055)
                    break
            if not chosen:
                continue
            r, g, b_c = color_of(chosen)
            col = (int(r * depth_fade), int(g * depth_fade), int(b_c * depth_fade))
            px0 = (z - z0) * cell
            py0 = (y1 - y) * cell
            draw.rectangle([px0, py0, px0 + cell - 1, py0 + cell - 1], fill=col)

    draw.rectangle([12, 12, 760, 44], fill=(14, 16, 28))
    draw.text((22, 20), "LONGITUDINAL CUTAWAY (X=0..-16): Black Lake -> High Table & Owl Lectern -> 4 Tables -> Floating Candles -> Enchanted Sky -> Entrance Hall -> Tower Portal", fill=(246, 218, 128))
    img.save(PREV / "02_great_hall_longitudinal_section.png")


def render_floorplan_and_cross_section(blocks: dict) -> None:
    """Combined Top-Down Floorplan (Y=64..68) & Transverse Cross-Section (Z=-71..-74, showing Fireplace, 4 Tables, Banners, Trusses & Sky)."""
    # Left panel: Floorplan X=-22..+36 (59), Z=-118..-18 (101), cell=8 -> 472 x 808
    # Right panel: Cross-Section X=-22..+22 (45), Y=58..106 (49), cell=12 -> 540 x 588
    W, H = 1120, 860
    img = Image.new("RGB", (W, H), (18, 22, 34))
    draw = ImageDraw.Draw(img)

    # 1) Floorplan (X -22..+36, Z -118..-18)
    c1 = 8
    ox1, oy1 = 20, 46
    for x in range(-22, 37):
        for z in range(-118, -17):
            chosen = None
            for y in (68, 67, 66, 65, 64):
                b = blocks.get((x, y, z))
                if b:
                    chosen = (b, y)
                    break
            if not chosen:
                continue
            bname, by = chosen
            r, g, b_c = color_of(bname)
            boost = 1.0 + (by - 64) * 0.05
            col = (min(255, int(r * boost)), min(255, int(g * boost)), min(255, int(b_c * boost)))
            px0 = ox1 + (x + 22) * c1
            py0 = oy1 + (z + 118) * c1
            draw.rectangle([px0, py0, px0 + c1 - 1, py0 + c1 - 1], fill=col)

    # 2) Transverse Cross-Section looking North at Z=-68..-74 (Fireplace + 4 Tables + Banners + Hammerbeam Trusses + Enchanted Sky!)
    c2 = 12
    ox2, oy2 = 530, 120
    for x in range(-22, 23):
        for y in range(58, 107):
            chosen = None
            fade = 1.0
            for d, z in enumerate((-68, -69, -70, -71, -72, -74, -80)):
                b = blocks.get((x, y, z))
                if b:
                    chosen = b
                    fade = max(0.62, 1.0 - d * 0.06)
                    break
            if not chosen:
                continue
            r, g, b_c = color_of(chosen)
            col = (int(r * fade), int(g * fade), int(b_c * fade))
            px0 = ox2 + (x + 22) * c2
            py0 = oy2 + (106 - y) * c2
            draw.rectangle([px0, py0, px0 + c2 - 1, py0 + c2 - 1], fill=col)

    draw.text((20, 16), "FLOORPLAN (Y=64..68): East Arrival Courtyard -> Entrance Hall -> 4 House Tables -> High Table Dais", fill=(246, 218, 128))
    draw.text((530, 92), "CROSS-SECTION (Z=-68..-80): West Fireplace, 4 House Tables, Banners, Trusses & Enchanted Ceiling", fill=(246, 218, 128))
    img.save(PREV / "03_great_hall_floorplan_and_cross_section.png")


def main() -> None:
    print("Independently decoding Anvil .mca files from Hogwarts_1to1...")
    blocks, chunks_read, be_counts, ent_counts = rtp.read_world_from_mca(WORLD)
    val = {
        "chunks_read": chunks_read,
        "non_air_blocks": len(blocks),
        "unique_block_types": len(set(blocks.values())),
        "block_entities": dict(be_counts),
        "entities": dict(ent_counts),
    }
    (ART / "readback_validation.json").write_text(json.dumps(val, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("READBACK:", json.dumps(val, ensure_ascii=False))
    render_iso_silhouette(blocks)
    render_longitudinal_section(blocks)
    render_floorplan_and_cross_section(blocks)
    print("OK! Previews saved to", PREV)


if __name__ == "__main__":
    main()
