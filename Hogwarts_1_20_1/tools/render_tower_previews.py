"""Independent Anvil 1.20.1 world readback validator & architectural preview renderer
for Object #1: Canonical 1:1 Hogwarts Grand Staircase Tower.
"""
from __future__ import annotations

import io
import json
import math
import struct
import zlib
from collections import Counter
from pathlib import Path

import nbtlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1")
WORLD = ROOT / "game_instance" / "saves" / "Hogwarts_1to1"
PREV = ROOT / "previews" / "01_grand_staircase_tower"
PAINT_DIR = ROOT / "mod_src" / "hogwarts_core" / "src" / "main" / "resources" / "assets" / "hogwarts_core" / "textures" / "painting"
PREV.mkdir(parents=True, exist_ok=True)


# Visual palette for independent Anvil readback renders
COLOR_MAP = {
    "hogwarts_core:hogwarts_limestone": (172, 158, 136),
    "hogwarts_core:hogwarts_limestone_carved": (190, 176, 150),
    "hogwarts_core:hogwarts_wainscot": (72, 48, 30),
    "hogwarts_core:carpeted_limestone_stair": (162, 34, 40),
    "hogwarts_core:trick_step": (196, 46, 50),
    "hogwarts_core:floating_candle": (255, 232, 138),
    "hogwarts_core:fat_lady_frame": (212, 128, 146),
    "hogwarts_core:gryffindor_hourglass": (218, 44, 52),
    "hogwarts_core:slytherin_hourglass": (36, 176, 86),
    "hogwarts_core:ravenclaw_hourglass": (48, 108, 218),
    "hogwarts_core:hufflepuff_hourglass": (232, 190, 48),
    "hogwarts_core:stair_controller": (188, 154, 62),
    "hogwarts_core:brass_stair_switch": (222, 184, 78),
    "create:cut_limestone_bricks": (180, 168, 145),
    "create:cut_limestone": (186, 174, 150),
    "create:cut_limestone_brick_stairs": (176, 164, 142),
    "create:cut_limestone_brick_slab": (176, 164, 142),
    "create:ornate_iron_window": (74, 86, 102),
    "create:mechanical_bearing": (196, 148, 66),
    "create:sequenced_gearshift": (164, 118, 52),
    "create:creative_motor": (146, 98, 188),
    "minecraft:stone_bricks": (132, 132, 134),
    "minecraft:mossy_stone_bricks": (116, 132, 106),
    "minecraft:stone_brick_wall": (144, 140, 134),
    "minecraft:deepslate_tiles": (56, 58, 66),
    "minecraft:deepslate_bricks": (68, 70, 78),
    "minecraft:polished_deepslate": (64, 68, 76),
    "minecraft:polished_andesite": (148, 150, 152),
    "minecraft:andesite": (134, 136, 138),
    "minecraft:deepslate": (76, 78, 86),
    "minecraft:tuff": (106, 108, 102),
    "minecraft:stone": (124, 126, 128),
    "minecraft:cobblestone": (118, 118, 118),
    "minecraft:mossy_cobblestone": (102, 122, 92),
    "minecraft:dirt": (118, 88, 62),
    "minecraft:grass_block": (88, 124, 64),
    "minecraft:moss_block": (82, 118, 56),
    "minecraft:gravel": (114, 112, 110),
    "minecraft:water": (38, 66, 108),
    "minecraft:spruce_log": (62, 42, 26),
    "minecraft:spruce_leaves": (48, 78, 52),
    "minecraft:dark_oak_planks": (68, 44, 24),
    "minecraft:dark_oak_log": (56, 36, 20),
    "minecraft:dark_oak_slab": (68, 44, 24),
    "minecraft:spruce_planks": (116, 84, 52),
    "minecraft:red_wool": (158, 34, 38),
    "minecraft:red_carpet": (166, 36, 40),
    "minecraft:yellow_terracotta": (202, 158, 64),
    "minecraft:gold_block": (236, 198, 74),
    "minecraft:oxidized_copper": (86, 168, 142),
    "minecraft:lightning_rod": (182, 122, 86),
    "minecraft:yellow_stained_glass": (244, 212, 104),
    "minecraft:yellow_stained_glass_pane": (244, 212, 104),
    "minecraft:orange_stained_glass_pane": (236, 162, 72),
    "minecraft:light_blue_stained_glass_pane": (122, 182, 232),
    "minecraft:lantern": (252, 208, 92),
    "minecraft:glowstone": (255, 224, 124),
    "minecraft:campfire": (246, 148, 48),
    "minecraft:bookshelf": (118, 86, 52),
    "decorative_blocks:stone_pillar": (162, 152, 134),
    "decorative_blocks:brazier": (248, 156, 52),
    "decorative_blocks:chandelier": (246, 204, 88),
    "decorative_blocks:chain": (78, 82, 92),
    "decorative_blocks:bar_panel": (68, 72, 80),
    "supplementaries:candle_holder": (252, 218, 110),
    "supplementaries:sconce_wall": (248, 194, 84),
    "supplementaries:flag_red": (168, 32, 36),
    "supplementaries:flag_green": (34, 126, 62),
    "supplementaries:flag_blue": (42, 78, 164),
    "supplementaries:flag_yellow": (214, 174, 48),
    "supplementaries:flag_purple": (126, 56, 162),
    "amendments:wall_lantern": (252, 214, 98),
    "another_furniture:red_sofa": (152, 34, 42),
    "another_furniture:dark_oak_table": (74, 48, 28),
    "another_furniture:dark_oak_chair": (78, 52, 30),
    "another_furniture:dark_oak_bench": (76, 50, 28),
    "beautify:lamp_candelabra": (252, 218, 108),
}


def read_world_from_mca(world_dir: Path):
    """Independently decode all region/*.mca & entities/*.mca chunks."""
    blocks = {}
    be_counts = Counter()
    ent_counts = Counter()
    chunks_read = 0

    for mca in sorted((world_dir / "region").glob("r.*.*.mca")):
        raw = mca.read_bytes()
        for idx in range(1024):
            loc = struct.unpack_from(">I", raw, idx * 4)[0]
            if loc == 0:
                continue
            off = (loc >> 8) * 4096
            length, comp = struct.unpack_from(">IB", raw, off)
            payload = raw[off + 5: off + 4 + length]
            data = zlib.decompress(payload) if comp == 2 else payload
            chunk = nbtlib.File.parse(io.BytesIO(data))
            cx, cz = int(chunk["xPos"]), int(chunk["zPos"])
            chunks_read += 1
            for be in chunk.get("block_entities", []):
                be_counts[str(be["id"])] += 1
            for sec in chunk.get("sections", []):
                sy = int(sec["Y"])
                bs = sec["block_states"]
                pal = [str(p["Name"]) for p in bs["palette"]]
                if len(pal) == 1:
                    if pal[0] != "minecraft:air":
                        for ly in range(16):
                            for lz in range(16):
                                for lx in range(16):
                                    blocks[(cx * 16 + lx, sy * 16 + ly, cz * 16 + lz)] = pal[0]
                    continue
                longs = bs["data"]
                bits = max(4, (len(pal) - 1).bit_length())
                per_long = 64 // bits
                mask = (1 << bits) - 1
                for i in range(4096):
                    li = i // per_long
                    bi = (i % per_long) * bits
                    val = (int(longs[li]) & 0xFFFFFFFFFFFFFFFF) >> bi
                    pidx = val & mask
                    name = pal[pidx]
                    if name != "minecraft:air":
                        ly = i >> 8
                        lz = (i >> 4) & 15
                        lx = i & 15
                        blocks[(cx * 16 + lx, sy * 16 + ly, cz * 16 + lz)] = name

    for mca in sorted((world_dir / "entities").glob("r.*.*.mca")):
        raw = mca.read_bytes()
        for idx in range(1024):
            loc = struct.unpack_from(">I", raw, idx * 4)[0]
            if loc == 0:
                continue
            off = (loc >> 8) * 4096
            length, comp = struct.unpack_from(">IB", raw, off)
            payload = raw[off + 5: off + 4 + length]
            data = zlib.decompress(payload) if comp == 2 else payload
            ec = nbtlib.File.parse(io.BytesIO(data))
            for e in ec.get("Entities", []):
                ent_counts[str(e["id"])] += 1

    return blocks, chunks_read, be_counts, ent_counts


def render_isometric(blocks: dict, x_range, y_range, z_range, out_path: Path, title: str, scale: int = 3):
    """Fast crisp Painter's-algorithm isometric voxel render."""
    x0, x1 = x_range
    y0, y1 = y_range
    z0, z1 = z_range
    dx = x1 - x0 + 1
    dy = y1 - y0 + 1
    dz = z1 - z0 + 1

    W = int((dx + dz) * scale + 120)
    H = int(((dx + dz) * 0.5 + dy) * scale + 140)
    img = np.zeros((H, W, 3), dtype=np.uint8)
    # Warm Scottish twilight gradient sky
    for row in range(H):
        t = row / max(1, H - 1)
        img[row, :, 0] = int(30 + 48 * t)
        img[row, :, 1] = int(34 + 38 * t)
        img[row, :, 2] = int(56 + 28 * (1 - t))

    ox = int(dz * scale + 60)
    oy = int(dy * scale + 60)

    # Filter & sort back-to-front by (x + z, y)
    pts = []
    for (x, y, z), name in blocks.items():
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
            # Cull fully interior hidden blocks for speed
            if (
                (x + 1, y, z) in blocks and (x - 1, y, z) in blocks
                and (x, y + 1, z) in blocks and (x, y - 1, z) in blocks
                and (x, y, z + 1) in blocks and (x, y, z - 1) in blocks
            ):
                continue
            pts.append((x + z, y, x, z, name))
    pts.sort(key=lambda t: (t[0], t[1]))

    for _, y, x, z, name in pts:
        col = COLOR_MAP.get(name, (148, 144, 138))
        rx, ry, rz = x - x0, y - y0, z - z0
        sx = ox + int((rx - rz) * scale)
        sy = oy + int(((rx + rz) * 0.5 - ry) * scale)
        # Shade by height + warm light
        shade = 0.78 + 0.28 * (ry / max(1, dy))
        c_top = tuple(min(255, int(c * shade * 1.08)) for c in col)
        c_side = tuple(min(255, int(c * shade * 0.84)) for c in col)
        y_a, y_b = max(0, sy), min(H, sy + scale)
        x_a, x_b = max(0, sx - scale), min(W, sx + scale)
        if y_a < y_b and x_a < x_b:
            img[y_a:y_b, x_a:x_b] = c_top
            y_c = min(H, sy + int(scale * 1.6))
            if y_b < y_c:
                img[y_b:y_c, x_a:x_b] = c_side

    pil = Image.fromarray(img)
    dr = ImageDraw.Draw(pil)
    dr.rectangle([0, 0, W, 38], fill=(18, 22, 32))
    dr.text((16, 12), title, fill=(242, 214, 132))
    pil.save(out_path)


def render_cross_section(blocks: dict, slice_x: int, y_range, z_range, out_path: Path, title: str, scale: int = 5):
    """Architectural N-S vertical cross-section at X=slice_x."""
    y0, y1 = y_range
    z0, z1 = z_range
    W = (z1 - z0 + 1) * scale + 80
    H = (y1 - y0 + 1) * scale + 90
    img = Image.new("RGB", (W, H), (22, 26, 38))
    dr = ImageDraw.Draw(img)

    for z in range(z0, z1 + 1):
        for y in range(y0, y1 + 1):
            # Look slightly behind slice_x so background gallery details show with depth!
            found = None
            depth_dim = 1.0
            for dx in range(0, 12):
                b = blocks.get((slice_x + dx, y, z))
                if b:
                    found = b
                    depth_dim = 1.0 if dx == 0 else max(0.45, 0.88 - dx * 0.045)
                    break
            if found:
                col = COLOR_MAP.get(found, (148, 144, 138))
                col = tuple(min(255, int(c * depth_dim)) for c in col)
                px = 40 + (z - z0) * scale
                py = 50 + (y1 - y) * scale
                dr.rectangle([px, py, px + scale - 1, py + scale - 1], fill=col)

    dr.rectangle([0, 0, W, 38], fill=(16, 20, 30))
    dr.text((16, 12), title, fill=(242, 214, 132))
    img.save(out_path)


def render_portrait_contact_sheet(out_path: Path):
    """Showcase frame 0 of our key gilded museum Hogwarts oil portraits."""
    featured = [
        ("fat_lady", "Fat Lady (3x4)"),
        ("founder_gryffindor", "Gryffindor"),
        ("founder_slytherin", "Slytherin"),
        ("founder_ravenclaw", "Ravenclaw"),
        ("founder_hufflepuff", "Hufflepuff"),
        ("headmaster_albus", "Headmaster"),
        ("sir_cadogan", "Sir Cadogan"),
        ("hogwarts_castle_dusk", "Hogwarts Dusk"),
        ("forbidden_forest_moon", "Stag Patronus"),
    ]
    cell = 200
    cols, rows = 3, 3
    W, H = cols * cell + 40, rows * (cell + 26) + 60
    sheet = Image.new("RGB", (W, H), (24, 18, 14))
    dr = ImageDraw.Draw(sheet)
    dr.text((20, 14), "Hogwarts 1:1 Animated Oil Portraits (hogwarts_core PaintingVariants — Frame 0)", fill=(238, 204, 114))
    for i, (name, label) in enumerate(featured):
        p = PAINT_DIR / f"{name}.png"
        if not p.exists():
            continue
        strip = Image.open(p).convert("RGB")
        # Extract frame 0 (top 1/8 of 8-frame strip)
        fr0 = strip.crop((0, 0, strip.width, strip.height // 8))
        fr0.thumbnail((cell - 16, cell - 16), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        x = 20 + c * cell + (cell - fr0.width) // 2
        y = 50 + r * (cell + 26) + (cell - fr0.height) // 2
        sheet.paste(fr0, (x, y))
        dr.text((20 + c * cell + 16, 50 + r * (cell + 26) + cell - 2), label, fill=(224, 210, 182))
    sheet.save(out_path)


def main():
    print("Independently decoding Forge 1.20.1 Anvil world...")
    blocks, chunks, be_counts, ent_counts = read_world_from_mca(WORLD)
    report = {
        "chunks_decoded": chunks,
        "nonair_blocks_decoded": len(blocks),
        "block_entities": dict(be_counts),
        "entities": dict(ent_counts),
        "distinct_block_ids": len(set(blocks.values())),
    }
    print("READBACK REPORT:", json.dumps(report, ensure_ascii=False))
    art = ROOT / "artifacts" / "01_grand_staircase_tower"
    art.mkdir(parents=True, exist_ok=True)
    (art / "readback_validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("Rendering 01_tower_exterior_cliff.png...")
    render_isometric(blocks, (-56, 56), (24, 188), (-56, 56),
                     PREV / "01_tower_exterior_cliff.png",
                     "Hogwarts 1:1 — Grand Staircase Tower on Scottish Cliff & Black Lake (Voxel Readback)", scale=3)

    print("Rendering 02_atrium_cutaway_stairs.png...")
    # Cutaway removing South & East outer walls (X <= 17, Z <= 17, plus open front slice X >= -18, Z >= -18, Y 64..136)
    cut_blocks = {
        k: v for k, v in blocks.items()
        if -18 <= k[0] <= 14 and -18 <= k[2] <= 14 and 64 <= k[1] <= 132
    }
    render_isometric(cut_blocks, (-18, 14), (64, 132), (-18, 14),
                     PREV / "02_atrium_cutaway_stairs.png",
                     "Grand Staircase Interior Cutaway — 7 Floors, 6 Create Moving Staircases & Floating Candles", scale=7)

    print("Rendering 03_cross_section_ns.png...")
    render_cross_section(blocks, 0, (24, 188), (-42, 34),
                         PREV / "03_cross_section_ns.png",
                         "Grand Staircase Tower — N-S Architectural Cross-Section (Y 24..188, Black Lake -> Spire)", scale=4)

    print("Rendering 04_portraits_gallery_sheet.png...")
    render_portrait_contact_sheet(PREV / "04_portraits_gallery_sheet.png")
    print("All previews rendered to", PREV)


if __name__ == "__main__":
    main()
