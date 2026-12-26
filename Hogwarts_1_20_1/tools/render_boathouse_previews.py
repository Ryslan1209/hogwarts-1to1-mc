"""Independent NumPy-accelerated Anvil 1.20.1 readback validator & 4-panel preview renderer
for Object #3: Colossal Organic Scottish Black Lake (1024x896, depth Y=6..36), 5 Wild Islands,
2 Heightmap-Integrated Highland Waterfalls, Sunken Merpeople Ruins, Slytherin Underwater Vista &
420+ Persistent Aquatic Mobs.
"""
from __future__ import annotations

import io
import json
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

import nbtlib
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import render_tower_previews as rtp
import render_great_hall_previews as rgh  # registers Great Hall slate roof & stained glass colors

WORLD = ROOT / "game_instance" / "saves" / "Hogwarts_1to1"
PREV = ROOT / "previews" / "03_boathouse_and_black_lake"
ART = ROOT / "artifacts" / "03_boathouse_and_black_lake"
PREV.mkdir(parents=True, exist_ok=True)
ART.mkdir(parents=True, exist_ok=True)

rtp.COLOR_MAP.update({
    "hogwarts_core:hagrid_lantern": (255, 212, 84),
    "hogwarts_core:stair_safety_gate": (218, 174, 62),
    "minecraft:barrel": (124, 88, 52),
    "minecraft:dark_oak_fence": (72, 46, 26),
    "minecraft:orange_stained_glass": (238, 158, 66),
    "minecraft:sugar_cane": (118, 174, 82),
    "minecraft:fern": (68, 114, 52),
    "minecraft:large_fern": (58, 108, 46),
    "minecraft:grass": (78, 126, 56),
    "minecraft:podzol": (106, 78, 48),
    "minecraft:calcite": (222, 224, 218),
    "minecraft:prismarine": (96, 158, 152),
    "minecraft:sand": (214, 200, 152),
    "minecraft:clay": (158, 166, 178),
    "minecraft:kelp_plant": (42, 138, 72),
    "minecraft:kelp": (54, 162, 84),
    "minecraft:seagrass": (64, 152, 86),
    "minecraft:tall_seagrass": (56, 144, 78),
    "minecraft:sea_pickle": (146, 242, 198),
    "minecraft:sea_lantern": (196, 248, 236),
    "minecraft:magma_block": (236, 112, 34),
    "minecraft:lily_pad": (46, 124, 52),
    "minecraft:mossy_stone_bricks": (98, 122, 92),
    "minecraft:cracked_deepslate_bricks": (68, 70, 76),
    "minecraft:deepslate_bricks": (74, 76, 82),
    "minecraft:cracked_stone_bricks": (122, 122, 120),
    "minecraft:mossy_stone_brick_slab": (98, 122, 92),
    "minecraft:spruce_fence": (106, 78, 46),
})

X0, X1 = -512, 512
Z0, Z1 = -832, 64
NX = X1 - X0 + 1  # 1025
NZ = Z1 - Z0 + 1  # 897


def color_of(name: str) -> tuple[int, int, int]:
    return rtp.COLOR_MAP.get(name, (142, 136, 126))


def _unpack_section_np(longs_arr: np.ndarray, bits: int) -> np.ndarray:
    """Fast vectorized Minecraft 1.16+ padded SimpleBitStorage unpacker -> (4096,) uint16."""
    per_long = 64 // bits
    mask = np.uint64((1 << bits) - 1)
    u64 = np.asarray(longs_arr, dtype=np.int64).view(np.uint64)
    shifts = (np.arange(per_long, dtype=np.uint64) * np.uint64(bits))[None, :]
    unpacked = ((u64[:, None] >> shifts) & mask).reshape(-1)
    return unpacked[:4096].astype(np.uint16)


def fast_readback_anvil(world_dir: Path) -> dict:
    """Independently decode EVERY Anvil .mca chunk & entity region file from disk using NumPy!"""
    name_to_id: dict[str, int] = {"minecraft:air": 0}
    id_to_name: list[str] = ["minecraft:air"]
    id_to_rgb: list[tuple[int, int, int]] = [(0, 0, 0)]

    def get_id(bname: str) -> int:
        idx = name_to_id.get(bname)
        if idx is None:
            idx = len(id_to_name)
            name_to_id[bname] = idx
            id_to_name.append(bname)
            id_to_rgb.append(color_of(bname))
        return idx

    surf_y = np.full((NX, NZ), -999, dtype=np.int16)
    surf_id = np.zeros((NX, NZ), dtype=np.uint16)

    # Underwater bathymetry & ecosystem tracking (ignoring water/kelp/seagrass/pickles/lily_pad)
    bed_y = np.full((NX, NZ), -999, dtype=np.int16)
    bed_id = np.zeros((NX, NZ), dtype=np.uint16)
    uw_kelp_h = np.zeros((NX, NZ), dtype=np.uint8)
    uw_sg = np.zeros((NX, NZ), dtype=np.bool_)
    uw_pickle = np.zeros((NX, NZ), dtype=np.bool_)
    uw_magma = np.zeros((NX, NZ), dtype=np.bool_)
    uw_ruin = np.zeros((NX, NZ), dtype=np.bool_)
    has_water = np.zeros((NX, NZ), dtype=np.bool_)

    # Targeted 3D slices for cutaways & close-up iso renders
    wf1_slice: dict[tuple[int, int], str] = {}   # Z=-270, X=182..246
    wf2_slice: dict[tuple[int, int], str] = {}   # Z=-595, X=-384..-318
    slyth_slice: dict[tuple[int, int], str] = {} # Z=-94,  X=-82..-18
    mer_slice: dict[tuple[int, int], str] = {}   # Z=-346, X=-58..-6
    wf1_iso_blocks: dict[tuple[int, int, int], str] = {}  # X=180..252, Z=-296..-244, Y=33..102
    castle_iso_blocks: dict[tuple[int, int, int], str] = {}  # X=-48..48, Z=-172..40, Y=35..190

    be_counts: Counter[str] = Counter()
    ent_counts: Counter[str] = Counter()
    unique_blocks: set[str] = set()
    chunks_read = 0
    non_air_blocks = 0

    water_like = {"minecraft:air", "minecraft:water", "minecraft:kelp_plant", "minecraft:kelp",
                  "minecraft:seagrass", "minecraft:tall_seagrass", "minecraft:sea_pickle", "minecraft:lily_pad"}
    ruin_like = {"minecraft:mossy_stone_bricks", "minecraft:cracked_deepslate_bricks", "minecraft:deepslate_bricks",
                 "minecraft:cracked_stone_bricks", "minecraft:sea_lantern", "minecraft:dark_oak_planks",
                 "minecraft:spruce_planks", "minecraft:barrel", "minecraft:spruce_fence"}

    region_dir = world_dir / "region"
    for mca_path in sorted(region_dir.glob("r.*.*.mca")):
        raw = mca_path.read_bytes()
        if len(raw) < 8192:
            continue
        for i in range(1024):
            loc = struct.unpack_from(">I", raw, i * 4)[0]
            if loc == 0:
                continue
            sector = loc >> 8
            count = loc & 0xFF
            if sector < 2 or count == 0:
                continue
            off = sector * 4096
            length = struct.unpack_from(">I", raw, off)[0]
            comp = raw[off + 4]
            payload = raw[off + 5 : off + 4 + length]
            if comp == 2:
                nbt_bytes = zlib.decompress(payload)
            elif comp == 1:
                import gzip
                nbt_bytes = gzip.decompress(payload)
            else:
                continue
            chunk = nbtlib.File.parse(io.BytesIO(nbt_bytes))
            chunks_read += 1
            cx = int(chunk["xPos"])
            cz = int(chunk["zPos"])
            wx0, wz0 = cx << 4, cz << 4
            wx1, wz1 = wx0 + 15, wz0 + 15

            for be in chunk.get("block_entities", []):
                be_counts[str(be.get("id", "unknown"))] += 1

            in_map = not (wx1 < X0 or wx0 > X1 or wz1 < Z0 or wz0 > Z1)
            in_wf1_iso = (wx1 >= 180 and wx0 <= 252 and wz1 >= -296 and wz0 <= -244)
            in_castle_iso = (wx1 >= -48 and wx0 <= 48 and wz1 >= -172 and wz0 <= 40)
            has_wf1_sl = (wz0 <= -270 <= wz1 and wx1 >= 182 and wx0 <= 246)
            has_wf2_sl = (wz0 <= -595 <= wz1 and wx1 >= -384 and wx0 <= -318)
            has_slyth_sl = (wz0 <= -94 <= wz1 and wx1 >= -82 and wx0 <= -18)
            has_mer_sl = (wz0 <= -346 <= wz1 and wx1 >= -58 and wx0 <= -6)

            if in_map:
                ox0, ox1 = max(wx0, X0), min(wx1, X1)
                oz0, oz1 = max(wz0, Z0), min(wz1, Z1)
                lx0, lx1 = ox0 - wx0, ox1 - wx0 + 1
                lz0, lz1 = oz0 - wz0, oz1 - wz0 + 1
                mx0, mx1 = ox0 - X0, ox1 - X0 + 1
                mz0, mz1 = oz0 - Z0, oz1 - Z0 + 1

            for sec in chunk.get("sections", []):
                sy = int(sec["Y"])
                y0 = sy << 4
                bs = sec.get("block_states")
                if bs is None:
                    continue
                pal = bs.get("palette", [])
                if not pal:
                    continue
                pal_names = [str(p["Name"]) for p in pal]
                if len(pal_names) == 1 and pal_names[0] == "minecraft:air":
                    continue
                for pn in pal_names:
                    if pn != "minecraft:air":
                        unique_blocks.add(pn)

                if len(pal_names) == 1:
                    grid = np.zeros((16, 16, 16), dtype=np.uint16)
                    if pal_names[0] != "minecraft:air":
                        non_air_blocks += 4096
                else:
                    bits = max(4, (len(pal_names) - 1).bit_length())
                    data = bs.get("data")
                    if data is None:
                        continue
                    flat = _unpack_section_np(data, bits)
                    grid = flat.reshape(16, 16, 16)  # [ly, lz, lx]
                    air_idx = pal_names.index("minecraft:air") if "minecraft:air" in pal_names else -1
                    if air_idx >= 0:
                        non_air_blocks += int(np.count_nonzero(flat != air_idx))
                    else:
                        non_air_blocks += 4096

                # Fast NumPy map accumulation
                if in_map:
                    gids = np.array([get_id(pn) for pn in pal_names], dtype=np.uint16)
                    is_air = np.array([pn == "minecraft:air" for pn in pal_names], dtype=np.bool_)
                    is_water = np.array([pn == "minecraft:water" for pn in pal_names], dtype=np.bool_)
                    is_solid_bed = np.array([pn not in water_like for pn in pal_names], dtype=np.bool_)
                    is_kelp = np.array([pn in ("minecraft:kelp_plant", "minecraft:kelp") for pn in pal_names], dtype=np.bool_)
                    is_sg = np.array([pn in ("minecraft:seagrass", "minecraft:tall_seagrass") for pn in pal_names], dtype=np.bool_)
                    is_pk = np.array([pn == "minecraft:sea_pickle" for pn in pal_names], dtype=np.bool_)
                    is_mg = np.array([pn == "minecraft:magma_block" for pn in pal_names], dtype=np.bool_)
                    is_rn = np.array([pn in ruin_like for pn in pal_names], dtype=np.bool_)

                    sub = grid[:, lz0:lz1, lx0:lx1]  # [ly, dz, dx]
                    non_air_m = ~is_air[sub]
                    if np.any(non_air_m):
                        # Highest non-air Y per column in this section!
                        rev = non_air_m[::-1, :, :]
                        has_any = np.any(rev, axis=0)
                        top_ly = 15 - np.argmax(rev, axis=0)
                        cand_y = (y0 + top_ly).astype(np.int16)
                        dz_n, dx_n = has_any.shape
                        zi_g, xi_g = np.indices((dz_n, dx_n))
                        cand_gid = gids[sub[top_ly, zi_g, xi_g]]

                        # Transpose to [dx, dz] to match surf_y[mx0:mx1, mz0:mz1]
                        cand_y_t = cand_y.T
                        cand_gid_t = cand_gid.T
                        upd = has_any.T & (cand_y_t > surf_y[mx0:mx1, mz0:mz1])
                        surf_y[mx0:mx1, mz0:mz1] = np.where(upd, cand_y_t, surf_y[mx0:mx1, mz0:mz1])
                        surf_id[mx0:mx1, mz0:mz1] = np.where(upd, cand_gid_t, surf_id[mx0:mx1, mz0:mz1])

                    # Underwater layers (Y <= 36)
                    if y0 <= 36:
                        if np.any(is_water):
                            has_water[mx0:mx1, mz0:mz1] |= np.any(is_water[sub], axis=0).T
                        if np.any(is_solid_bed):
                            bed_m = is_solid_bed[sub]
                            if np.any(bed_m):
                                # Only count bed below Y=36 (ignore tall castle walls above Y=36!)
                                max_ly = min(15, 35 - y0)
                                if max_ly >= 0:
                                    bm_cl = bed_m[: max_ly + 1, :, :]
                                    has_b = np.any(bm_cl, axis=0)
                                    if np.any(has_b):
                                        bly = max_ly - np.argmax(bm_cl[::-1, :, :], axis=0)
                                        by_c = (y0 + bly).astype(np.int16).T
                                        dz_n, dx_n = has_b.shape
                                        zi_g, xi_g = np.indices((dz_n, dx_n))
                                        bgid = gids[sub[bly, zi_g, xi_g]].T
                                        upd_b = has_b.T & (by_c > bed_y[mx0:mx1, mz0:mz1])
                                        bed_y[mx0:mx1, mz0:mz1] = np.where(upd_b, by_c, bed_y[mx0:mx1, mz0:mz1])
                                        bed_id[mx0:mx1, mz0:mz1] = np.where(upd_b, bgid, bed_id[mx0:mx1, mz0:mz1])
                        if np.any(is_kelp):
                            uw_kelp_h[mx0:mx1, mz0:mz1] += np.sum(is_kelp[sub], axis=0).T.astype(np.uint8)
                        if np.any(is_sg):
                            uw_sg[mx0:mx1, mz0:mz1] |= np.any(is_sg[sub], axis=0).T
                        if np.any(is_pk):
                            uw_pickle[mx0:mx1, mz0:mz1] |= np.any(is_pk[sub], axis=0).T
                        if np.any(is_mg):
                            uw_magma[mx0:mx1, mz0:mz1] |= np.any(is_mg[sub], axis=0).T
                        if np.any(is_rn) and y0 <= 32:
                            uw_ruin[mx0:mx1, mz0:mz1] |= np.any(is_rn[sub], axis=0).T

                # Collect targeted 2D slices & small 3D close-up boxes (super fast!)
                if has_wf1_sl and 16 <= y0 + 15 and y0 <= 94:
                    lz = -270 - wz0
                    for lx in range(16):
                        wx = wx0 + lx
                        if 182 <= wx <= 246:
                            for ly in range(16):
                                pn = pal_names[int(grid[ly, lz, lx])]
                                if pn != "minecraft:air":
                                    wf1_slice[(wx, y0 + ly)] = pn
                if has_wf2_sl and 16 <= y0 + 15 and y0 <= 102:
                    lz = -595 - wz0
                    for lx in range(16):
                        wx = wx0 + lx
                        if -384 <= wx <= -318:
                            for ly in range(16):
                                pn = pal_names[int(grid[ly, lz, lx])]
                                if pn != "minecraft:air":
                                    wf2_slice[(wx, y0 + ly)] = pn
                if has_slyth_sl and 4 <= y0 + 15 and y0 <= 46:
                    lz = -94 - wz0
                    for lx in range(16):
                        wx = wx0 + lx
                        if -82 <= wx <= -18:
                            for ly in range(16):
                                pn = pal_names[int(grid[ly, lz, lx])]
                                if pn != "minecraft:air":
                                    slyth_slice[(wx, y0 + ly)] = pn
                if has_mer_sl and 4 <= y0 + 15 and y0 <= 42:
                    lz = -346 - wz0
                    for lx in range(16):
                        wx = wx0 + lx
                        if -58 <= wx <= -6:
                            for ly in range(16):
                                pn = pal_names[int(grid[ly, lz, lx])]
                                if pn != "minecraft:air":
                                    mer_slice[(wx, y0 + ly)] = pn
                if in_wf1_iso and 32 <= y0 + 15 and y0 <= 104:
                    nz_pts = np.argwhere(grid != (pal_names.index("minecraft:air") if "minecraft:air" in pal_names else 65535))
                    for ly, lz, lx in nz_pts:
                        wx, wy, wz = wx0 + int(lx), y0 + int(ly), wz0 + int(lz)
                        if 180 <= wx <= 252 and -296 <= wz <= -244 and 33 <= wy <= 102:
                            wf1_iso_blocks[(wx, wy, wz)] = pal_names[int(grid[ly, lz, lx])]
                if in_castle_iso and 35 <= y0 + 15 and y0 <= 190:
                    nz_pts = np.argwhere(grid != (pal_names.index("minecraft:air") if "minecraft:air" in pal_names else 65535))
                    for ly, lz, lx in nz_pts:
                        wx, wy, wz = wx0 + int(lx), y0 + int(ly), wz0 + int(lz)
                        if -48 <= wx <= 48 and -172 <= wz <= 40 and 35 <= wy <= 190:
                            castle_iso_blocks[(wx, wy, wz)] = pal_names[int(grid[ly, lz, lx])]

    # Independently decode ALL entity region files!
    ent_dir = world_dir / "entities"
    if ent_dir.exists():
        for emca in sorted(ent_dir.glob("r.*.*.mca")):
            raw = emca.read_bytes()
            if len(raw) < 8192:
                continue
            for i in range(1024):
                loc = struct.unpack_from(">I", raw, i * 4)[0]
                if loc == 0:
                    continue
                sector = loc >> 8
                if sector < 2:
                    continue
                off = sector * 4096
                length = struct.unpack_from(">I", raw, off)[0]
                comp = raw[off + 4]
                payload = raw[off + 5 : off + 4 + length]
                if comp != 2:
                    continue
                enbt = nbtlib.File.parse(io.BytesIO(zlib.decompress(payload)))
                for ent in enbt.get("Entities", []):
                    ent_counts[str(ent.get("id", "unknown"))] += 1

    return {
        "chunks_read": chunks_read,
        "non_air_blocks": non_air_blocks,
        "unique_block_types": len(unique_blocks),
        "block_entities": dict(be_counts),
        "entities": dict(ent_counts),
        "id_to_name": id_to_name,
        "id_to_rgb": np.array(id_to_rgb, dtype=np.float32),
        "surf_y": surf_y,
        "surf_id": surf_id,
        "bed_y": bed_y,
        "bed_id": bed_id,
        "uw_kelp_h": uw_kelp_h,
        "uw_sg": uw_sg,
        "uw_pickle": uw_pickle,
        "uw_magma": uw_magma,
        "uw_ruin": uw_ruin,
        "has_water": has_water,
        "wf1_slice": wf1_slice,
        "wf2_slice": wf2_slice,
        "slyth_slice": slyth_slice,
        "mer_slice": mer_slice,
        "wf1_iso_blocks": wf1_iso_blocks,
        "castle_iso_blocks": castle_iso_blocks,
    }


def render_colossal_map_and_waterfalls(data: dict) -> None:
    """1) Full 1024x896 Colossal Scottish Black Lake & Highlands Map + Dual Waterfall Cutaways!"""
    W, H = 1660, 960
    img = Image.new("RGB", (W, H), (14, 18, 30))
    draw = ImageDraw.Draw(img)

    rgb_lut = data["id_to_rgb"]
    surf_y = data["surf_y"]
    surf_id = data["surf_id"]
    water_id = data["id_to_name"].index("minecraft:water") if "minecraft:water" in data["id_to_name"] else -1

    # Vectorized RGB image [NZ, NX, 3] (1px per block -> 1025 x 897!)
    cols = rgb_lut[surf_id]  # [NX, NZ, 3]
    shade = np.clip(0.76 + (surf_y.astype(np.float32) - 42.0) / 128.0, 0.58, 1.24)
    if water_id >= 0:
        shade = np.where(surf_id == water_id, 1.0, shade)
    rgb = np.clip(cols * shade[:, :, None], 0, 255).astype(np.uint8)
    rgb = np.where((surf_y > -500)[:, :, None], rgb, np.array([14, 18, 30], dtype=np.uint8))
    map_img = Image.fromarray(np.transpose(rgb, (1, 0, 2)), mode="RGB")
    img.paste(map_img, (18, 48))

    # Right-Top: East Gorge 3-Tier Waterfall Cutaway (Z=-270, X=182..246, Y=20..92)
    ox2, oy2, c2 = 1068, 78, 8
    for (x, y), b in data["wf1_slice"].items():
        if 20 <= y <= 92:
            px0 = ox2 + (x - 182) * c2
            py0 = oy2 + (92 - y) * c2
            draw.rectangle([px0, py0, px0 + c2 - 1, py0 + c2 - 1], fill=color_of(b))

    # Right-Bottom: Far NW High-Mountain 48-Block Cascade Cutaway (Z=-595, X=-384..-318, Y=20..100)
    ox3, oy3, c3 = 1068, 520, 6
    for (x, y), b in data["wf2_slice"].items():
        if 20 <= y <= 100:
            px0 = ox3 + (x - (-384)) * c3
            py0 = oy3 + (100 - y) * c3
            draw.rectangle([px0, py0, px0 + c3 - 1, py0 + c3 - 1], fill=color_of(b))

    draw.text((18, 16), "COLOSSAL SCOTTISH BLACK LAKE & HIGHLANDS (1024 x 896): 7 Organic Fjords, 5 Wild Islands, 2 Waterfalls, Boathouse & Hogwarts", fill=(246, 218, 128))
    draw.text((1068, 46), "EAST GORGE 3-TIER WATERFALL (Z=-270, X=182..246, Y=74->36)", fill=(246, 218, 128))
    draw.text((1068, 488), "FAR NW HIGH-MOUNTAIN 48-BLOCK CASCADE (Z=-595, X=-384..-318, Y=84->36)", fill=(246, 218, 128))
    img.save(PREV / "01_vast_black_lake_and_waterfall.png")


def render_panorama_iso(data: dict) -> None:
    """2) Wide Epic Dusk Isometric Vista across the Colossal 1024x896 Black Lake & Highlands!"""
    W, H = 1620, 1040
    img = Image.new("RGB", (W, H), (16, 20, 40))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        draw.line([(0, y), (W, y)], fill=(int(16 + 64 * (t ** 1.45)), int(20 + 44 * (t ** 1.35)), int(46 + 50 * (1.0 - abs(t - 0.45)))))

    scale_x = 0.78
    scale_y = 0.39
    scale_z = 2.05
    ox_c, oy_c = W * 0.52, H * 0.58

    surf_y = data["surf_y"]
    surf_id = data["surf_id"]
    rgb_lut = data["id_to_rgb"]

    # Draw terrain surface columns at stride 2 (back-to-front by x - z) + full 3D Castle blocks!
    px = img.load()
    pts = []
    for ix in range(0, NX, 2):
        wx = X0 + ix
        for iz in range(0, NZ, 2):
            wz = Z0 + iz
            sy = int(surf_y[ix, iz])
            if sy < 35:
                continue
            if -48 <= wx <= 48 and -172 <= wz <= 40:
                continue  # Rendered in full 3D below!
            col = rgb_lut[int(surf_id[ix, iz])]
            # Simple slope shading
            sy_e = int(surf_y[min(NX - 1, ix + 2), iz])
            f = 1.08 if sy >= sy_e else 0.84
            c_rgb = (min(255, int(col[0] * f)), min(255, int(col[1] * f)), min(255, int(col[2] * f)))
            pts.append(((wx - wz) * 1000 + sy, wx, sy, wz, c_rgb, 3))

    cblocks = data["castle_iso_blocks"]
    for (wx, wy, wz), name in cblocks.items():
        if (wx + 1, wy, wz) in cblocks and (wx, wy, wz - 1) in cblocks and (wx, wy + 1, wz) in cblocks:
            continue
        r, g, b = color_of(name)
        f = 1.08 if (wx, wy + 1, wz) not in cblocks else (0.96 if (wx + 1, wy, wz) not in cblocks else 0.78)
        c_rgb = (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f)))
        pts.append(((wx - wz) * 1000 + wy, wx, wy, wz, c_rgb, 2))

    pts.sort(key=lambda item: item[0])
    for _, wx, wy, wz, c_rgb, sz in pts:
        dx = wx
        dz = wz + 390
        sx = int(ox_c + (-dx + dz) * scale_x)
        sy_p = int(oy_c + (dx + dz) * scale_y - (wy - 56) * scale_z)
        if sx < 2 or sx >= W - 4 or sy_p < 2 or sy_p >= H - 4:
            continue
        for ox in range(sz):
            for oy in range(sz):
                px[sx + ox, sy_p + oy] = c_rgb

    draw.rectangle([16, 16, 1020, 56], fill=(14, 16, 28))
    draw.text((28, 28), "HOGWARTS 1:1 — COLOSSAL BLACK LAKE (1024x896, DEPTH 30 BLK), 5 WILD ISLANDS, 2 HIGHLAND WATERFALLS & CASTLE", fill=(246, 218, 128))
    img.save(PREV / "02_black_lake_panorama_iso.png")


def render_waterfall_cove_closeup(data: dict) -> None:
    """3) Close-up Three-Quarter Isometric View of the East Gorge 3-Tier Waterfall & Open Plunge Lagoon!"""
    W, H = 1280, 900
    img = Image.new("RGB", (W, H), (20, 28, 46))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        draw.line([(0, y), (W, y)], fill=(int(24 + 42 * t), int(34 + 42 * t), int(62 + 34 * (1 - abs(t - 0.5)))))

    blocks = data["wf1_iso_blocks"]
    scale_x, scale_y, scale_z = 5.8, 2.9, 7.0
    ox_c, oy_c = W * 0.48, H * 0.62

    surf = []
    for (x, y, z), name in blocks.items():
        if (x - 1, y, z) in blocks and (x, y, z + 1) in blocks and (x, y + 1, z) in blocks:
            continue
        surf.append(((-x + z) * 1000 + y, x, y, z, name))
    surf.sort(key=lambda item: item[0])

    px = img.load()
    for _, x, y, z, name in surf:
        dx = x - 214
        dz = z + 270
        sx = int(ox_c + (dx + dz) * scale_x)
        sy = int(oy_c + (-dx + dz) * scale_y - (y - 54) * scale_z)
        if sx < 4 or sx >= W - 8 or sy < 4 or sy >= H - 8:
            continue
        r, g, b = color_of(name)
        f = 1.08 if (x, y + 1, z) not in blocks else (0.96 if (x - 1, y, z) not in blocks else 0.78)
        col = (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f)))
        for ox in range(7):
            for oy in range(7):
                px[sx + ox, sy + oy] = col

    draw.rectangle([16, 16, 860, 56], fill=(14, 18, 30))
    draw.text((28, 28), "CLOSE-UP: EAST GORGE 3-TIER HIGHLAND WATERFALL (Y=74->36) & OPEN PLUNGE LAGOON", fill=(246, 218, 128))
    img.save(PREV / "03_waterfall_cove_iso.png")


def render_underwater_ecosystem(data: dict) -> None:
    """4) Bathymetric Underwater Ecosystem Map + Slytherin Underwater Vista & Merpeople Ruins Cutaways!"""
    W, H = 1660, 960
    img = Image.new("RGB", (W, H), (10, 16, 26))
    draw = ImageDraw.Draw(img)

    has_w = data["has_water"]
    by = data["bed_y"]
    kelp = data["uw_kelp_h"]
    sg = data["uw_sg"]
    pk = data["uw_pickle"]
    mg = data["uw_magma"]
    rn = data["uw_ruin"]

    # Build rich bathymetric color visualization [NX, NZ, 3]
    # Dry land = muted dark charcoal-olive; Underwater = depth gradient (deep indigo Y=6 -> turquoise shallows Y=35)
    # overlaid with bright green Kelp Forests, Seagrass Meadows, Glowing Cyan Sea Pickles, Orange Bubble Vents & Gold Ruins!
    out = np.zeros((NX, NZ, 3), dtype=np.uint8)
    # Land backdrop
    sy = data["surf_y"]
    land_sh = np.clip(28 + (sy - 36) * 0.65, 22, 92).astype(np.uint8)
    out[:, :, 0] = (land_sh * 0.75).astype(np.uint8)
    out[:, :, 1] = (land_sh * 0.85).astype(np.uint8)
    out[:, :, 2] = (land_sh * 0.72).astype(np.uint8)

    # Underwater bathymetry gradient (Y=6 deep navy-indigo -> Y=35 bright teal)
    dt = np.clip((by.astype(np.float32) - 6.0) / 30.0, 0.0, 1.0)
    uw_r = (14.0 + dt * 36.0).astype(np.uint8)
    uw_g = (28.0 + dt * 94.0).astype(np.uint8)
    uw_b = (68.0 + dt * 96.0).astype(np.uint8)
    out[:, :, 0] = np.where(has_w, uw_r, out[:, :, 0])
    out[:, :, 1] = np.where(has_w, uw_g, out[:, :, 1])
    out[:, :, 2] = np.where(has_w, uw_b, out[:, :, 2])

    # Seagrass meadows (soft emerald tint)
    m_sg = has_w & sg
    out[:, :, 0] = np.where(m_sg, 42, out[:, :, 0])
    out[:, :, 1] = np.where(m_sg, 138, out[:, :, 1])
    out[:, :, 2] = np.where(m_sg, 96, out[:, :, 2])

    # Towering Kelp Forests (vibrant lush kelp green, brighter with height!)
    m_kp = has_w & (kelp > 0)
    out[:, :, 0] = np.where(m_kp, 38, out[:, :, 0])
    out[:, :, 1] = np.where(m_kp, np.clip(145 + kelp.astype(np.int32) * 5, 145, 230).astype(np.uint8), out[:, :, 1])
    out[:, :, 2] = np.where(m_kp, 68, out[:, :, 2])

    # Bioluminescent Sea Pickles (glowing mint-cyan dots!)
    m_pk = has_w & pk
    out[:, :, 0] = np.where(m_pk, 150, out[:, :, 0])
    out[:, :, 1] = np.where(m_pk, 255, out[:, :, 1])
    out[:, :, 2] = np.where(m_pk, 220, out[:, :, 2])

    # Sunken Ruins / Arch / Wreck (warm antique gold!)
    m_rn = has_w & rn
    out[:, :, 0] = np.where(m_rn, 232, out[:, :, 0])
    out[:, :, 1] = np.where(m_rn, 196, out[:, :, 1])
    out[:, :, 2] = np.where(m_rn, 96, out[:, :, 2])

    # Hydrothermal Magma Bubble Vents (bright lava orange!)
    m_mg = has_w & mg
    out[:, :, 0] = np.where(m_mg, 255, out[:, :, 0])
    out[:, :, 1] = np.where(m_mg, 118, out[:, :, 1])
    out[:, :, 2] = np.where(m_mg, 32, out[:, :, 2])

    uw_img = Image.fromarray(np.transpose(out, (1, 0, 2)), mode="RGB")
    img.paste(uw_img, (18, 48))

    # Right-Top: Slytherin Dungeon Underwater Vista Cutaway (Z=-94, X=-82..-18, Y=4..46)
    ox2, oy2, c2 = 1068, 92, 9
    for (x, y), b in data["slyth_slice"].items():
        if 4 <= y <= 46:
            px0 = ox2 + (x - (-82)) * c2
            py0 = oy2 + (46 - y) * c2
            draw.rectangle([px0, py0, px0 + c2 - 1, py0 + c2 - 1], fill=color_of(b))

    # Right-Bottom: Sunken Merpeople Village Standing Stone Circle Cutaway (Z=-346, X=-58..-6, Y=4..40)
    ox3, oy3, c3 = 1068, 540, 10
    for (x, y), b in data["mer_slice"].items():
        if 4 <= y <= 40:
            px0 = ox3 + (x - (-58)) * c3
            py0 = oy3 + (40 - y) * c3
            draw.rectangle([px0, py0, px0 + c3 - 1, py0 + c3 - 1], fill=color_of(b))

    draw.text((18, 16), "UNDERWATER BLACK LAKE BATHYMETRY (Y=6..36, 30 BLK DEEP): Green=Kelp/Seagrass | Cyan=Glowing Sea Pickles | Gold=Merpeople Ruins/Wreck | Orange=Bubble Vents", fill=(168, 244, 214))
    draw.text((1068, 56), "SLYTHERIN UNDERWATER VISTA CUTAWAY (Z=-94, X=-82..-18, Y=4..46)", fill=(168, 244, 214))
    draw.text((1068, 72), "Deep Cliff Drop-Off -> Basalt Reef Arch, Swaying Kelp, Glowing Pickles & Bubble Vents!", fill=(180, 210, 230))
    draw.text((1068, 504), "SUNKEN MERPEOPLE VILLAGE & STANDING STONES (Z=-346, X=-58..-6, Y=4..40)", fill=(246, 218, 128))
    draw.text((1068, 520), "30-Block Abyssal Trench -> Mossy Monoliths, Sea Lantern Runes & Giant Kelp Curtains!", fill=(180, 210, 230))
    img.save(PREV / "04_underwater_ecosystem_and_slytherin_view.png")


def main() -> None:
    print("Independently decoding ALL Anvil .mca files from Hogwarts_1to1 (Colossal 1024x896 Black Lake v5)...")
    data = fast_readback_anvil(WORLD)
    val = {
        "chunks_read": data["chunks_read"],
        "non_air_blocks": data["non_air_blocks"],
        "unique_block_types": data["unique_block_types"],
        "block_entities": data["block_entities"],
        "entities": data["entities"],
    }
    (ART / "readback_validation.json").write_text(json.dumps(val, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("READBACK:", json.dumps(val, ensure_ascii=False))
    render_colossal_map_and_waterfalls(data)
    render_panorama_iso(data)
    render_waterfall_cove_closeup(data)
    render_underwater_ecosystem(data)
    print("OK! All 4 Colossal Black Lake & Underwater previews saved to", PREV)


if __name__ == "__main__":
    main()
