"""Object #3: Canonical 1:1 Hogwarts Boathouse, Colossal Black Lake & Cliffside Staircase Ascent.

Seamlessly connects to approved Object #1 (Grand Staircase Tower) & Object #2 (Entrance Hall
and Great Hall) while strictly preserving 100% of their geometry:

1. Colossal Organic Scottish Black Lake (2560x2048, X -1280..+1280, Z -2048..+64 pre-mirror,
   mirrored to Z -64..+2048 in canonical Variant A):
   - Water mirror Y=36, abyssal depth 60-80 blocks (lakebed down to Y=-44, bedrock Y=-58)
   - 7 wild asymmetric pine islands with smooth underwater slopes & gentle pebble/sand beaches:
     Pine Crag Isle, Misty Skerry, Black Loch Grand Isle, North Fjord Spire Isle,
     West Glen Islet, Lighthouse Isle, South Spire Isle
   - 2 heightmap-integrated 3-tier solid-backed Highland waterfalls:
     East Gorge Cascade (Z=-1120) & SW High-Mountain Cascade (Z=-1520)
   - Deep abyssal underwater ecosystem: kelp forests, seagrass meadows, glowing sea-pickle reefs,
     hydrothermal magma bubble fissures, Sunken Merpeople Village & Standing Stone Circle on the
     abyssal floor (Y~-28..-12), Slytherin Underwater Basalt Arch, Sunken Hogwarts Rowboat Wreck
     at (58, -202) pre-mirror / (58, +202) canonical, and ~420+ persistent aquatic mobs!
2. The Hogwarts Boathouse (X -14..+14, Z -152..-126 pre-mirror, Y=36 water mirror):
   - Perched directly at the foot of the Great Hall cliff with battered masonry piers rooted
     all the way down to the true lakebed (zero floating piers!)
   - Twin breakwater beacon piers, steep pitched slate roof, 5 oak trusses, 3 chandeliers,
     8 stained-glass lancets, 8 drivable wooden boats & Hagrid's Beacon Lantern BE
3. Iconic Cliffside Stone Staircase Ascent (X +14..+31, Z -134..-41 pre-mirror, Y 37..64):
   - Stone arched cove bridge (piers down to lakebed) + 3 rhythmic 8-step flights ascending
     to Object #2's East Arrival Courtyard archway (146 steps walkable on foot to Spawn!)
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from anvil_writer import TerrainVolume, WorldBuilder
from nbtlib import Int as NbtInt
from grand_staircase_tower import (
    CUT_LIME,
    CUT_LIME_SLAB,
    CUT_LIME_STAIR,
    LIME,
    LIME_CARVED,
    WAINSCOT,
    masonry,
)

LAKE_Y = 36
HAGRID_LANTERN = "hogwarts_core:hagrid_lantern"


def _hash2(ix: int, iz: int, seed: int = 1991) -> float:
    """Fast deterministic 2D grid hash in [0.0, 1.0]."""
    n = (ix * 374761393 + iz * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777215.0


def _vnoise(x: float, z: float, scale: float, seed: int = 1991) -> float:
    """Smooth bicubic-Hermite 2D value noise in [-1.0, +1.0] (zero grid stripes!)."""
    fx = x / scale
    fz = z / scale
    ix = math.floor(fx)
    iz = math.floor(fz)
    tx = fx - ix
    tz = fz - iz
    # Smoothstep C2 quintic interpolation
    ux = tx * tx * tx * (tx * (tx * 6.0 - 15.0) + 10.0)
    uz = tz * tz * tz * (tz * (tz * 6.0 - 15.0) + 10.0)
    v00 = _hash2(ix, iz, seed)
    v10 = _hash2(ix + 1, iz, seed)
    v01 = _hash2(ix, iz + 1, seed)
    v11 = _hash2(ix + 1, iz + 1, seed)
    nx0 = v00 + (v10 - v00) * ux
    nx1 = v01 + (v11 - v01) * ux
    return (nx0 + (nx1 - nx0) * uz) * 2.0 - 1.0


def _place_highland_pine(w: WorldBuilder, tx: int, gy: int, tz: int, h: int, style: int = 0) -> None:
    """Place a natural varied Scottish Highland spruce pine (including tall 2x2 mega-pines!)."""
    if style == 3:
        # Majestic tall 2x2 Scottish Mega-Spruce!
        for dy in range(1, h + 1):
            for ox in (0, 1):
                for oz in (0, 1):
                    w.put(tx + ox, gy + dy, tz + oz, "minecraft:spruce_log[axis=y]")
        start_dy = max(4, h // 3)
        for dy in range(start_dy, h + 4):
            frac = (h + 3 - dy) / max(1.0, float(h + 3 - start_dy))
            rad = max(1, int(round(frac * 4.2))) if dy < h + 2 else (1 if dy == h + 2 else 0)
            for ox in range(-rad, rad + 2):
                for oz in range(-rad, rad + 2):
                    d = math.hypot(ox - 0.5, oz - 0.5)
                    if d <= rad + (0.6 if dy % 2 == 0 else 0.1):
                        if w.get(tx + ox, gy + dy, tz + oz) == "minecraft:air":
                            w.put(tx + ox, gy + dy, tz + oz, "minecraft:spruce_leaves[persistent=true]")
        return

    for dy in range(1, h + 1):
        w.put(tx, gy + dy, tz, "minecraft:spruce_log[axis=y]")
    start_dy = 2 if style == 0 else 3
    for dy in range(start_dy, h + 3):
        frac = (h + 2 - dy) / max(1.0, float(h + 2 - start_dy))
        rad = max(0, int(round(frac * (2.9 if style != 2 else 3.5))))
        if dy == h + 2:
            w.put(tx, gy + dy, tz, "minecraft:spruce_leaves[persistent=true]")
        else:
            for ox in range(-rad, rad + 1):
                for oz in range(-rad, rad + 1):
                    if ox == 0 and oz == 0 and dy <= h:
                        continue
                    dist = abs(ox) + abs(oz)
                    if dist <= rad + (1 if dy % 2 == 0 else 0) and math.hypot(ox, oz) <= rad + 0.45:
                        if w.get(tx + ox, gy + dy, tz + oz) == "minecraft:air":
                            w.put(tx + ox, gy + dy, tz + oz, "minecraft:spruce_leaves[persistent=true]")


def _smoothstep_np(val: np.ndarray, edge0: float, edge1: float) -> np.ndarray:
    t = np.clip((val - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _smin_np(a: np.ndarray, b: np.ndarray, k: float = 0.22) -> np.ndarray:
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def _ell_np(x: np.ndarray, z: np.ndarray, cx: float, cz: float, rx: float, rz: float, ang_deg: float = 0.0) -> np.ndarray:
    dx = x - cx
    dz = z - cz
    if ang_deg:
        rad = math.radians(ang_deg)
        c = math.cos(rad)
        s = math.sin(rad)
        dx, dz = dx * c - dz * s, dx * s + dz * c
    return np.hypot(dx / rx, dz / rz)


def _vnoise_np(x: np.ndarray, z: np.ndarray, scale: float, seed: int) -> np.ndarray:
    """Vectorized smooth C2 quintic 2D value noise in [-1.0, +1.0] (900k cells in ~35ms!)."""
    fx = x * (1.0 / scale)
    fz = z * (1.0 / scale)
    ix = np.floor(fx).astype(np.int64)
    iz = np.floor(fz).astype(np.int64)
    tx = (fx - ix).astype(np.float32)
    tz = (fz - iz).astype(np.float32)
    ux = tx * tx * tx * (tx * (tx * 6.0 - 15.0) + 10.0)
    uz = tz * tz * tz * (tz * (tz * 6.0 - 15.0) + 10.0)

    s_term = np.int64(seed * 1442695041)

    def _h(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        n = (a * np.int64(374761393) + b * np.int64(668265263) + s_term) & np.int64(0xFFFFFFFF)
        n = ((n ^ (n >> 13)) * np.int64(1274126177)) & np.int64(0xFFFFFFFF)
        return ((n ^ (n >> 16)) & np.int64(0xFFFFFF)).astype(np.float32) * (1.0 / 16777215.0)

    v00 = _h(ix, iz)
    v10 = _h(ix + 1, iz)
    v01 = _h(ix, iz + 1)
    v11 = _h(ix + 1, iz + 1)
    nx0 = v00 + (v10 - v00) * ux
    nx1 = v01 + (v11 - v01) * ux
    return (nx0 + (nx1 - nx0) * uz) * 2.0 - 1.0


def _fbm_np(x: np.ndarray, z: np.ndarray, base_scale: float = 110.0, seed: int = 1991) -> np.ndarray:
    val = np.zeros_like(x, dtype=np.float32)
    amp = 0.55
    sc = base_scale
    for oct_i in range(4):
        val += _vnoise_np(x, z, sc, seed + oct_i * 97) * amp
        sc *= 0.48
        amp *= 0.48
    return val


def _hash2_np(ix: np.ndarray, iz: np.ndarray, seed: int = 313) -> np.ndarray:
    n = (ix.astype(np.int64) * np.int64(374761393) + iz.astype(np.int64) * np.int64(668265263) + np.int64(seed * 1442695041)) & np.int64(0xFFFFFFFF)
    n = ((n ^ (n >> 13)) * np.int64(1274126177)) & np.int64(0xFFFFFFFF)
    return ((n ^ (n >> 16)) & np.int64(0xFFFFFF)).astype(np.float32) * (1.0 / 16777215.0)


def _rect_dist_np(x: np.ndarray, z: np.ndarray, x0: float, x1: float, z0: float, z1: float) -> np.ndarray:
    dx = np.maximum(np.maximum(x0 - x, 0.0), x - x1)
    dz = np.maximum(np.maximum(z0 - z, 0.0), z - z1)
    return np.hypot(dx, dz)


# ============================================================================
# 1. COLOSSAL ORGANIC SCOTTISH BLACK LAKE (1024x896), 30-BLOCK ABYSSAL DEPTH,
#    5 WILD PINE ISLANDS, 2 HIGHLAND WATERFALLS & FULL LIVING UNDERWATER WORLD!
# ============================================================================

def build_vast_black_lake_and_highlands(w: WorldBuilder) -> tuple[list[tuple[int, int, int, int]], dict]:
    """Build a truly COLOSSAL, 100% organic Scottish Black Lake (2560x2048, X -1280..+1280,
    Z -2048..+64 pre-mirror, water mirror Y=36, 60-80 block abyssal depth Y=-44..36,
    bedrock Y=-58, Highland peaks up to Y=134):
      - 8 smoothly fused Scottish Loch lobes (~2140x1860 open water!)
      - 7 pure wild asymmetric pine islands with gentle beaches & smooth underwater slopes
      - 2 heightmap-integrated 3-tier solid-backed Highland waterfalls (East Gorge + SW Cascade)
      - Full abyssal underwater ecosystem including Merpeople Village on the true lakebed (Y~-28..-12)
    Strictly preserves 100% of approved Objects #1 & #2 core!
    """
    rng = random.Random(3091995)
    x_min, x_max = -1280, 1280
    z_min, z_max = -2048, 64
    nx = x_max - x_min + 1  # 2561
    nz = z_max - z_min + 1  # 2113

    xs_1d = np.arange(x_min, x_max + 1, dtype=np.float32)
    zs_1d = np.arange(z_min, z_max + 1, dtype=np.float32)
    X, Z = np.meshgrid(xs_1d, zs_1d, indexing="ij")
    Xi = np.arange(x_min, x_max + 1, dtype=np.int32)[:, None]
    Zi = np.arange(z_min, z_max + 1, dtype=np.int32)[None, :]

    # Distance to protected castle core (Objects #1 + #2 + Cliffside Stairs corridor)
    d_tower = _rect_dist_np(X, Z, -24.0, 24.0, -24.0, 24.0)
    d_hall = _rect_dist_np(X, Z, -22.0, 22.0, -118.0, -20.0)
    d_yard = _rect_dist_np(X, Z, 16.0, 37.0, -135.0, -20.0)
    c_dist = np.minimum(np.minimum(d_tower, d_hall), d_yard)
    del d_tower, d_hall, d_yard
    valid = c_dist > 13.0

    # Snapshot old ground heights inside Object #1/#2 overlap (-65..65, -158..65) for seamless C1 blending
    old_ground = np.full((nx, nz), -999, dtype=np.int16)
    keys_to_pop: list[tuple[int, int, int]] = []
    for (bx, by, bz), spec in w.blocks.items():
        if -65 <= bx <= 65 and -158 <= bz <= 65:
            ix = bx - x_min
            iz = bz - z_min
            if valid[ix, iz]:
                keys_to_pop.append((bx, by, bz))
                if not spec.startswith("minecraft:water") and "leaves" not in spec and "log" not in spec:
                    if by > old_ground[ix, iz] and by <= 66:
                        old_ground[ix, iz] = by
    for k in keys_to_pop:
        w.blocks.pop(k, None)
        w.block_entities.pop(k, None)

    # ---- PASS 1: Vectorized Organic 2560x2048 Scottish Loch, Abyssal Bathymetry (Y=-44..36) & Mountains ----
    wx = X + _vnoise_np(X, Z, 380.0, 501) * 110.0 + _vnoise_np(X, Z, 145.0, 701) * 36.0
    wz = Z + _vnoise_np(X, Z, 380.0, 809) * 110.0 + _vnoise_np(X, Z, 145.0, 911) * 36.0

    macro = _fbm_np(wx, wz, base_scale=210.0, seed=1991)
    detail = _vnoise_np(X, Z, 26.0, 4123) * 1.9
    reef_noise = _vnoise_np(X, Z, 42.0, 6217)

    # 8 smoothly fused organic Scottish Loch lobes -> ~2140 x 1860 colossal lake!
    b1 = _ell_np(wx, wz,    0.0, -1100.0, 660.0, 540.0, -5.0)
    b2 = _ell_np(wx, wz, -560.0, -1420.0, 460.0, 350.0, 18.0)
    b3 = _ell_np(wx, wz,  540.0, -1120.0, 460.0, 360.0, -14.0)
    b4 = _ell_np(wx, wz,  -20.0, -1580.0, 500.0, 310.0, 6.0)
    b5 = _ell_np(wx, wz, -580.0,  -840.0, 400.0, 310.0, 12.0)
    b6 = _ell_np(wx, wz,  -95.0,  -220.0, 150.0, 130.0, 10.0)
    b7 = _ell_np(wx, wz,  110.0,  -250.0, 175.0, 140.0, -12.0)
    b8 = _ell_np(wx, wz,    0.0,  -560.0, 470.0, 320.0, 0.0)
    d_lake = _smin_np(_smin_np(_smin_np(_smin_np(_smin_np(_smin_np(_smin_np(b1, b2, 0.22), b3, 0.22), b4, 0.22), b5, 0.22), b6, 0.22), b7, 0.22), b8, 0.24)
    del b1, b2, b3, b4, b5, b6, b7, b8

    # A) Abyssal Bathymetry inside the lake (60-80 blocks deep: Y=-44..-24 in central basin!)
    shore_drop = np.clip((1.0 - d_lake) / 0.16, 0.0, 1.0)
    abyss_drop = np.clip((0.84 - d_lake) / 0.48, 0.0, 1.0)
    lakebed_h = 35.4 - (shore_drop ** 0.85) * 18.0 - (abyss_drop ** 1.15) * 56.0 + macro * 5.0 + reef_noise * 2.8
    del shore_drop, abyss_drop

    # Sculpt dramatic underwater cliff shelf outside West Hogwarts Castle cliff for Slytherin Dungeon windows (Y=14..18)!
    slyth_env = _smoothstep_np(1.0 - _ell_np(X, Z, -56.0, -96.0, 38.0, 48.0, 0.0), 0.0, 0.55)
    lakebed_h = np.where((d_lake < 1.05) & (slyth_env > 0.01), lakebed_h * (1.0 - slyth_env) + np.minimum(lakebed_h, 14.5 + reef_noise * 2.5) * slyth_env, lakebed_h)
    del slyth_env

    # B) Land outside lake: rolling green foothills + soaring multi-peak Scottish Highland ring!
    s = np.maximum(0.0, d_lake - 1.0)
    hill_t = 1.0 - np.exp(-s * 1.95)
    base_h = 36.2 + hill_t * 22.0 + macro * (4.5 + 6.5 * hill_t) + detail

    r1 = np.maximum(0.0, 1.0 - np.abs(_vnoise_np(wx, wz, 220.0, 2345)) * 1.28)
    r2 = np.maximum(0.0, 1.0 - np.abs(_vnoise_np(X, Z, 90.0, 6789)) * 1.16)
    peak_shape = (r1 ** 1.35) * 0.72 + (r2 ** 1.45) * 0.28
    del r1, r2

    far_mask = _smoothstep_np(-Z, 900.0, 1720.0)
    west_mask = _smoothstep_np(-X, 780.0, 1180.0) * _smoothstep_np(-Z, 260.0, 720.0) * 0.92
    east_mask = _smoothstep_np(X, 760.0, 1160.0) * _smoothstep_np(-Z, 280.0, 760.0) * 0.94
    mtn_dir = np.maximum(np.maximum(far_mask, west_mask), east_mask)
    mtn_inland = _smoothstep_np(s, 0.12, 0.70)
    edge_m = np.minimum(np.minimum(X - x_min, x_max - X), np.minimum(Z - z_min, z_max - Z))
    edge_env = _smoothstep_np(edge_m, 10.0, 96.0)
    del far_mask, west_mask, east_mask, edge_m

    land_h = base_h + mtn_dir * mtn_inland * edge_env * (18.0 + 62.0 * peak_shape)
    del mtn_dir, mtn_inland, edge_env, peak_shape, base_h, hill_t, s
    h_f = np.where(d_lake < 1.0, lakebed_h, land_h)
    del lakebed_h, land_h

    # Rolling emerald Scottish meadows on the castle side (Z > -108, keeping shore clear of Tower!)
    z_south_w = Z + _vnoise_np(X, Z, 96.0, 333) * 34.0 + _vnoise_np(X, Z, 42.0, 449) * 12.0
    st_s = _smoothstep_np(z_south_w, -108.0, -24.0)
    south_min = 24.0 + st_s * (28.5 + macro * 6.5) + detail * 0.6
    h_f = np.where(z_south_w > -108.0, np.maximum(h_f, south_min), h_f)
    del z_south_w, st_s, south_min, macro

    # ---- 7 PURE, WILD, ASYMMETRIC SCOTTISH PINE ISLANDS WITH SMOOTH BEACHES & UNDERWATER SLOPES ----
    islands_spec = [
        (-360.0,  -840.0, 62.0, 44.0,  22.0, 24.0),  # 1. Pine Crag Isle
        ( 240.0, -1020.0, 50.0, 36.0, -28.0, 19.0),  # 2. Misty Skerry
        (-620.0, -1380.0, 96.0, 64.0,  16.0, 34.0),  # 3. Black Loch Grand Isle
        ( 410.0, -1420.0, 68.0, 46.0, -20.0, 26.0),  # 4. North Fjord Spire Isle
        (-620.0,  -900.0, 54.0, 38.0,  34.0, 21.0),  # 5. West Glen Islet
        ( 700.0, -1060.0, 52.0, 36.0, -14.0, 22.0),  # 6. Lighthouse Isle
        (-140.0, -1620.0, 74.0, 48.0,  10.0, 25.0),  # 7. South Spire Isle
    ]
    for icx, icz, irx, irz, iang, ipeak in islands_spec:
        di = _ell_np(wx, wz, icx, icz, irx, irz, iang)
        # Smooth C1 underwater slope from abyss (di=1.65) -> gentle sandy/pebble beach (Y=35..37) -> pine peak!
        ti = np.clip((1.65 - di) / 1.45, 0.0, 1.0)
        ti_s = ti * ti * (3.0 - 2.0 * ti)
        ih = -42.0 + (ti_s ** 0.78) * (79.0 + ipeak) + detail
        h_f = np.where(di < 1.65, np.maximum(h_f, ih), h_f)
    del wx, wz

    # ---- TWO HEIGHTMAP-INTEGRATED SOLID-BACKED 3-TIER HIGHLAND WATERFALLS! ----
    wf_rock_mask = np.zeros((nx, nz), dtype=np.bool_)
    wf_water_bed = np.zeros((nx, nz), dtype=np.bool_)

    # --- WATERFALL #1: East Gorge 3-Tier Waterfall (Z=-1120, facing West at X=1019..1068, Y=74 -> 36) ---
    DX1, DZ1 = 820.0, -850.0  # offsets from proven waterfall geometry (orig X=199, Z=-270)
    dz1 = Z + 1120.0
    ad1 = np.abs(dz1)
    lag1_d = np.hypot((X - (182.0 + DX1)) / 26.0, dz1 / 18.0)
    m_lag1 = (X <= 199.0 + DX1) & (lag1_d < 1.2)
    lt1 = _smoothstep_np(1.2 - lag1_d, 0.0, 0.40)
    h_f = np.where(m_lag1, h_f * (1.0 - lt1) + np.minimum(h_f, 22.0 + detail * 0.4) * lt1, h_f)
    h_f = np.where((X >= 164.0 + DX1) & (X <= 199.0 + DX1) & (ad1 <= 9.0), np.minimum(h_f, 24.0 + ad1 * 0.5), h_f)

    crag1 = _vnoise_np(X, Z, 22.0, 777) * 6.5 + _vnoise_np(X, Z, 10.0, 991) * 2.8
    spur1_d = _ell_np(X + crag1 * 2.2, Z + crag1 * 1.8, 286.0 + DX1, -280.0 + DZ1, 102.0, 56.0, -14.0)
    m_head1 = (spur1_d < 1.0) & (X >= 199.0 + DX1)
    he1 = _smoothstep_np(1.0 - spur1_d, 0.0, 0.78)
    fr1 = _smoothstep_np(X, 198.5 + DX1, 226.0 + DX1)
    h_f = np.where(m_head1, np.maximum(h_f, 38.0 + he1 * (18.0 + 48.0 * fr1) + crag1 * he1), h_f)
    del dz1, ad1, lag1_d, m_lag1, lt1, crag1, spur1_d, m_head1, he1, fr1

    def _wf1_t1x(z: int) -> int:
        return 1019 + (1 if abs(z + 1120) >= 3 else 0)

    def _wf1_t2x(z: int) -> int:
        return 1024 + (1 if abs(z + 1120) >= 2 else 0)

    def _wf1_t3x(z: int) -> int:
        return 1030 + (1 if abs(z + 1120) >= 2 else 0)

    for x in range(1019, 1075):
        ix = x - x_min
        for z in range(-1144, -1095):
            iz = z - z_min
            ad = abs(z + 1120)
            stream_y: float | None = None
            chan_hw = 4.0
            if x < 1025:
                chan_hw = 4.0
                if x >= _wf1_t1x(z) + 1 and ad <= 4:
                    stream_y = 46.0
            elif x < 1031:
                chan_hw = 3.0
                if x >= _wf1_t2x(z) + 1 and ad <= 3:
                    stream_y = 59.0
            elif x < 1037:
                chan_hw = 2.0
                if x >= _wf1_t3x(z) + 1 and ad <= 2:
                    stream_y = 73.0
            else:
                tarn_d = math.hypot((x - 1051.0) / 12.0, (z + 1120.0) / 6.5)
                chan_hw = 6.2 if 1042 <= x <= 1061 else 2.2
                if (1037 <= x <= 1043 and ad <= 2) or tarn_d <= 1.0:
                    stream_y = 70.0 if tarn_d <= 0.80 else 72.0
                elif tarn_d <= 1.95:
                    bt = max(0.0, min(1.0, (tarn_d - 1.0) / 0.95))
                    bt_s = bt * bt * (3.0 - 2.0 * bt)
                    cur_h = float(h_f[ix, iz])
                    h_f[ix, iz] = min(cur_h, 74.5 + (bt_s ** 1.25) * max(4.0, cur_h - 74.5) + _vnoise(x, z, 10.0, 811) * 1.8)
                    if tarn_d <= 1.35:
                        wf_rock_mask[ix, iz] = True
            if stream_y is not None:
                h_f[ix, iz] = stream_y
                wf_water_bed[ix, iz] = True
                wf_rock_mask[ix, iz] = True
            elif chan_hw < ad <= chan_hw + 15.0 and 1020 <= x <= 1062:
                bank_base = 48.0 if x < 1025 else (61.0 if x < 1031 else 74.5)
                bt = max(0.0, min(1.0, (ad - chan_hw) / 14.0))
                bt_s = bt * bt * (3.0 - 2.0 * bt)
                cur_h = float(h_f[ix, iz])
                h_f[ix, iz] = min(cur_h, bank_base + (bt_s ** 1.15) * max(6.0, cur_h - bank_base) + _vnoise(x, z, 11.0, 613) * 2.4)
                if ad <= chan_hw + 4.5:
                    wf_rock_mask[ix, iz] = True

    # --- WATERFALL #2: SW High-Mountain 3-Tier Cascade (Z=-1520, facing East at X=-914..-852, Y=84 -> 36) ---
    DX2, DZ2 = -520.0, -925.0  # offsets from proven waterfall #2 geometry (orig X=-333, Z=-595)
    dz2 = Z + 1520.0
    ad2 = np.abs(dz2)
    lag2_d = np.hypot((X - (-314.0 + DX2)) / 28.0, dz2 / 19.0)
    m_lag2 = (X >= -333.0 + DX2) & (lag2_d < 1.2)
    lt2 = _smoothstep_np(1.2 - lag2_d, 0.0, 0.40)
    h_f = np.where(m_lag2, h_f * (1.0 - lt2) + np.minimum(h_f, 20.0 + detail * 0.4) * lt2, h_f)
    h_f = np.where((X >= -333.0 + DX2) & (X <= -296.0 + DX2) & (ad2 <= 9.0), np.minimum(h_f, 23.0 + ad2 * 0.5), h_f)

    crag2 = _vnoise_np(X, Z, 24.0, 1777) * 7.0 + _vnoise_np(X, Z, 10.0, 1991) * 2.8
    spur2_d = _ell_np(X + crag2 * 2.4, Z + crag2 * 2.0, -408.0 + DX2, -618.0 + DZ2, 96.0, 72.0, 22.0)
    m_head2 = (spur2_d < 1.0) & (X <= -333.0 + DX2)
    he2 = _smoothstep_np(1.0 - spur2_d, 0.0, 0.78)
    fr2 = _smoothstep_np(-X, 332.5 - DX2, 362.0 - DX2)
    h_f = np.where(m_head2, np.maximum(h_f, 40.0 + he2 * (20.0 + 58.0 * fr2) + crag2 * he2), h_f)
    del dz2, ad2, lag2_d, m_lag2, lt2, crag2, spur2_d, m_head2, he2, fr2, detail

    def _wf2_t1x(z: int) -> int:
        return -853 - (1 if abs(z + 1520) >= 3 else 0)

    def _wf2_t2x(z: int) -> int:
        return -858 - (1 if abs(z + 1520) >= 2 else 0)

    def _wf2_t3x(z: int) -> int:
        return -864 - (1 if abs(z + 1520) >= 2 else 0)

    for x in range(-914, -852):
        ix = x - x_min
        for z in range(-1544, -1495):
            iz = z - z_min
            ad = abs(z + 1520)
            stream_y = None
            chan_hw = 4.0
            if x > -859:
                chan_hw = 4.0
                if x <= _wf2_t1x(z) - 1 and ad <= 4:
                    stream_y = 51.0
            elif x > -865:
                chan_hw = 3.0
                if x <= _wf2_t2x(z) - 1 and ad <= 3:
                    stream_y = 67.0
            elif x > -871:
                chan_hw = 2.0
                if x <= _wf2_t3x(z) - 1 and ad <= 2:
                    stream_y = 83.0
            else:
                tarn_d = math.hypot((x + 886.0) / 13.0, (z + 1520.0) / 7.0)
                chan_hw = 6.5 if -896 <= x <= -877 else 2.2
                if (-878 <= x <= -871 and ad <= 2) or tarn_d <= 1.0:
                    stream_y = 80.0 if tarn_d <= 0.80 else 82.0
                elif tarn_d <= 1.95:
                    bt = max(0.0, min(1.0, (tarn_d - 1.0) / 0.95))
                    bt_s = bt * bt * (3.0 - 2.0 * bt)
                    cur_h = float(h_f[ix, iz])
                    h_f[ix, iz] = min(cur_h, 84.5 + (bt_s ** 1.25) * max(5.0, cur_h - 84.5) + _vnoise(x, z, 10.0, 1811) * 1.8)
                    if tarn_d <= 1.35:
                        wf_rock_mask[ix, iz] = True
            if stream_y is not None:
                h_f[ix, iz] = stream_y
                wf_water_bed[ix, iz] = True
                wf_rock_mask[ix, iz] = True
            elif chan_hw < ad <= chan_hw + 16.0 and -898 <= x <= -854:
                bank_base = 53.0 if x > -859 else (69.0 if x > -865 else 84.5)
                bt = max(0.0, min(1.0, (ad - chan_hw) / 15.0))
                bt_s = bt * bt * (3.0 - 2.0 * bt)
                cur_h = float(h_f[ix, iz])
                h_f[ix, iz] = min(cur_h, bank_base + (bt_s ** 1.15) * max(6.0, cur_h - bank_base) + _vnoise(x, z, 11.0, 1613) * 2.4)
                if ad <= chan_hw + 4.5:
                    wf_rock_mask[ix, iz] = True

    # ---- Seamless C1 Blend with Object #1/#2 Castle Promontory (c_dist in 13..31) ----
    m_blend = valid & (c_dist < 31.0) & (old_ground > -900)
    bt_castle = _smoothstep_np(c_dist, 13.0, 31.0)
    blended = old_ground.astype(np.float32) * (1.0 - bt_castle) + h_f * bt_castle
    south_floor = 41.5 * bt_castle + old_ground.astype(np.float32) * (1.0 - bt_castle)
    h_f = np.where(m_blend & (Z > -48.0), np.maximum(blended, south_floor), np.where(m_blend, blended, h_f))
    del old_ground, m_blend, bt_castle, blended, south_floor

    # Open navigable harbor water channel directly in front of the Boathouse entrance!
    m_harbor = valid & (X >= -24.0) & (X <= 24.0) & (Z >= -184.0) & (Z <= -132.0)
    h_f = np.where(m_harbor, np.minimum(h_f, 24.0), h_f)
    del m_harbor

    top_y = np.clip(np.rint(h_f), -44, 134).astype(np.int16)
    del h_f

    # ---- PASS 2: Watertight Crust, Material Palette & Rich Underwater Ecosystem in Vectorized NumPy! ----
    # Compute minimum 4-neighbor height in 4ms so even sheer alpine cliffs have ZERO cracks!
    min_nb = top_y.copy()
    min_nb[1:, :] = np.minimum(min_nb[1:, :], top_y[:-1, :])
    min_nb[:-1, :] = np.minimum(min_nb[:-1, :], top_y[1:, :])
    min_nb[:, 1:] = np.minimum(min_nb[:, 1:], top_y[:, :-1])
    min_nb[:, :-1] = np.minimum(min_nb[:, :-1], top_y[:, 1:])
    slope = (top_y - min_nb).astype(np.int16)

    crust_lo = np.maximum(np.int16(-57), np.minimum(top_y - np.int16(2), min_nb - np.int16(1)))
    # In Object #1/#2 overlap, fill solidly down to Y=19 under raised land so zero buried old water ever leaks!
    m_ov_land = (X >= -65.0) & (X <= 65.0) & (Z >= -158.0) & (Z <= 65.0) & (top_y >= LAKE_Y)
    crust_lo = np.where(m_ov_land, np.minimum(crust_lo, np.int16(19)), crust_lo).astype(np.int16)
    del min_nb, m_ov_land

    # Water surface array: LAKE_Y (36) wherever top_y < LAKE_Y, else -999
    water_top = np.where(top_y < LAKE_Y, np.int16(LAKE_Y), np.int16(-999))

    # Compact TerrainVolume material palette (index 0 = minecraft:air)
    palette = [
        "minecraft:air",              # 0
        "minecraft:grass_block",      # 1
        "minecraft:moss_block",       # 2
        "minecraft:podzol",           # 3
        "minecraft:gravel",           # 4
        "minecraft:sand",             # 5
        "minecraft:clay",             # 6
        "minecraft:mossy_cobblestone",# 7
        "minecraft:andesite",         # 8
        "minecraft:stone",            # 9
        "minecraft:cobblestone",      # 10
        "minecraft:deepslate",        # 11
        "minecraft:tuff",             # 12
        "minecraft:dirt",             # 13
        "minecraft:magma_block",      # 14
    ]

    hv_r = _hash2_np(Xi, Zi, 313)
    hv_r2 = _hash2_np(Xi, Zi, 977)
    patch_n = _vnoise_np(X, Z, 18.0, 444)
    bed_n = _vnoise_np(X, Z, 22.0, 8181)

    # Subsurface material
    sub_mat = np.full((nx, nz), 9, dtype=np.uint8)  # stone
    sub_mat = np.where(top_y < 32, np.where(hv_r < 0.72, 11, 12), sub_mat)  # deepslate / tuff underwater
    sub_mat = np.where((top_y >= LAKE_Y + 3) & (slope <= 2) & (top_y < 82), 13, sub_mat)  # dirt under gentle grass
    sub_mat = np.where((slope >= 3) | (top_y >= 82), np.where(hv_r < 0.65, 9, 8), sub_mat)  # stone / andesite crags
    sub_mat = np.where(wf_rock_mask, np.where(hv_r < 0.45, 7, 11), sub_mat)  # wet mossy granite in waterfall ravines

    # Top surface material (organic natural patches, ZERO diagonal stripes!)
    top_mat = np.full((nx, nz), 1, dtype=np.uint8)  # grass_block default
    # Lush Highland meadows & heather patches
    top_mat = np.where((patch_n > 0.34) | ((patch_n > 0.10) & (hv_r < 0.34)), 2, top_mat)  # moss_block
    top_mat = np.where((patch_n < -0.50) & (top_y >= 52) & (hv_r < 0.45), 3, top_mat)     # podzol heather
    # Dramatic grey granite Highland crags & snowy alpine rock peaks
    m_crag = (slope >= 3) | (top_y >= 88)
    top_mat = np.where(m_crag, np.where(hv_r < 0.28, 10, np.where(hv_r < 0.60, 8, 9)), top_mat)
    # Natural Scottish pebble, wet cobble & sandy shorelines (Y=35..37)
    m_shore = (top_y >= LAKE_Y - 1) & (top_y <= LAKE_Y + 1)
    top_mat = np.where(
        m_shore,
        np.where(hv_r < 0.36, 4, np.where(hv_r < 0.68, 7, np.where(hv_r < 0.86, 8, np.where(top_y >= LAKE_Y, 1, 5)))),
        top_mat,
    )
    # Rich Varied Abyssal Underwater Lakebed (Y=-44..34): gravel, sand, clay patches, mossy reefs & dark deepslate abyss!
    m_deep = top_y <= LAKE_Y - 2
    bed_mat = np.where(
        top_y < -8,
        np.where(bed_n > 0.25, 12, np.where(hv_r < 0.65, 11, 7)),          # abyssal deepslate / tuff / mossy rock
        np.where(
            top_y < 18,
            np.where(bed_n > 0.35, 7, np.where(bed_n < -0.30, 4, np.where(hv_r < 0.50, 11, 8))),  # mid-depth mossy reefs & gravel
            np.where(bed_n > 0.30, 5, np.where(bed_n < -0.35, 6, np.where(hv_r < 0.55, 4, 7))),   # sunlit sand/clay/gravel shoals
        ),
    )
    top_mat = np.where(m_deep, bed_mat, top_mat)
    # Wet dark granite & moss inside both waterfall ravines
    top_mat = np.where(wf_water_bed | (wf_rock_mask & (slope >= 2)), np.where(hv_r < 0.38, 7, np.where(hv_r < 0.72, 11, 8)), top_mat)

    # ---- PASS 2B: RICH LIVING UNDERWATER ECOSYSTEM & SURFACE VEGETATION (Vectorized!) ----
    kelp_top = np.zeros((nx, nz), dtype=np.int16)
    flora_id = np.zeros((nx, nz), dtype=np.uint8)

    # Keep underwater kelp/lily pads out of the Boathouse indoor dock & immediate breakwater approach
    in_boathouse_lane = (X >= -22.0) & (X <= 22.0) & (Z >= -176.0) & (Z <= -124.0)
    in_wf_plunge = ((X >= 995.0) & (X <= 1024.0) & (Z >= -1135.0) & (Z <= -1105.0)) | ((X >= -860.0) & (X <= -830.0) & (Z >= -1535.0) & (Z <= -1505.0))

    # 1) Towering Swaying Kelp Forests (organic clusters + lush curved grove outside Slytherin Windows & Abyssal Merpeople Ruins!)
    kelp_n = _vnoise_np(X, Z, 54.0, 5151)
    in_slyth_vista = (_ell_np(X, Z, -58.0, -100.0, 44.0, 54.0, 12.0) + kelp_n * 0.28) < 1.0
    in_mer_zone = (np.hypot(X + 40.0, Z + 1150.0) + kelp_n * 14.0) <= 44.0
    kelp_eligible = valid & (top_y <= 30) & (top_y >= -44) & (~in_boathouse_lane) & (~in_wf_plunge) & (slope <= 3)
    kelp_dense = kelp_eligible & (
        ((kelp_n > 0.16) & (hv_r < 0.16))
        | (in_slyth_vista & (hv_r < 0.30))
        | (in_mer_zone & (hv_r < 0.26))
    )
    kelp_h = (8 + (hv_r2 * 26.0).astype(np.int16))
    kelp_top = np.where(kelp_dense, np.minimum(np.int16(LAKE_Y - 2), top_y + kelp_h), np.int16(0)).astype(np.int16)

    # 2) Lush Waving Seagrass & Tall Seagrass Meadows carpeting sunlit & mid-depth lakebeds!
    sg_n = _vnoise_np(X, Z, 42.0, 6262)
    sg_eligible = valid & (top_y <= 34) & (top_y >= -42) & (kelp_top == 0) & (~in_boathouse_lane) & (~in_wf_plunge) & (slope <= 2)
    m_tall_sg = sg_eligible & (top_y <= 33) & (((sg_n > -0.10) & (hv_r < 0.10)) | (in_slyth_vista & (hv_r < 0.20)))
    m_short_sg = sg_eligible & (~m_tall_sg) & (((sg_n > -0.25) & (hv_r2 < 0.12)) | (in_slyth_vista & (hv_r2 < 0.24)))
    flora_id = np.where(m_short_sg, np.uint8(1), flora_id)
    flora_id = np.where(m_tall_sg, np.uint8(2), flora_id)

    # 3) Bioluminescent Emerald-Teal Sea Pickle Clusters (glowing naturally on deep mossy reefs, Slytherin & Merpeople!)
    pk_eligible = valid & (top_y <= 28) & (top_y >= -44) & (kelp_top == 0) & (flora_id == 0) & (~in_boathouse_lane) & (slope <= 2)
    m_pickle = pk_eligible & (
        ((bed_n > 0.30) & (hv_r < 0.008))
        | (in_slyth_vista & (hv_r < 0.036))
        | (in_mer_zone & (hv_r < 0.045))
    )
    pickle_cnt = np.where(hv_r2 < 0.38, np.uint8(3), np.where(hv_r2 < 0.78, np.uint8(4), np.uint8(5)))
    flora_id = np.where(m_pickle, pickle_cnt, flora_id)

    # 4) Hydrothermal Rising Bubble Fissures (magma_block vents in deep basalt abyss + Slytherin vista!)
    m_magma = valid & (top_y <= 14) & (top_y >= -44) & (kelp_top == 0) & (flora_id == 0) & (
        ((bed_n < -0.35) & (hv_r < 0.0005))
        | (in_slyth_vista & (top_y <= 22) & (hv_r < 0.0028))
    )
    top_mat = np.where(m_magma, np.uint8(14), top_mat)  # minecraft:magma_block -> live rising bubble columns!

    # 5) Quiet Cove Lily Pads on calm shallow shoreline waters (far from Boathouse lane!)
    m_lily = valid & (top_y >= 32) & (top_y <= 35) & (kelp_top == 0) & (~in_boathouse_lane) & (~in_wf_plunge) & (d_lake > 0.90) & (hv_r < 0.015)
    flora_id = np.where(m_lily, np.uint8(11), flora_id)

    # 6) Shoreline Scottish Reeds (sugar cane) on Y==36 banks adjacent to open water!
    water_adj = np.zeros((nx, nz), dtype=np.bool_)
    water_adj[1:, :] |= (top_y[:-1, :] < LAKE_Y)
    water_adj[:-1, :] |= (top_y[1:, :] < LAKE_Y)
    water_adj[:, 1:] |= (top_y[:, :-1] < LAKE_Y)
    water_adj[:, :-1] |= (top_y[:, 1:] < LAKE_Y)
    m_reed = valid & (top_y == LAKE_Y) & water_adj & (c_dist > 22.0) & (~wf_rock_mask) & (hv_r < 0.075)
    top_mat = np.where(m_reed, np.uint8(1), top_mat)
    flora_id = np.where(m_reed, np.where(hv_r2 < 0.55, np.uint8(9), np.uint8(10)), flora_id)

    # 7) Lush Highland Ferns, Large Ferns & Wild Grass across meadows & the 7 islands!
    m_meadow = valid & (top_y >= LAKE_Y + 2) & (top_y <= 82) & (slope <= 2) & ((top_mat == 1) | (top_mat == 2)) & (c_dist > 17.0) & (~wf_water_bed)
    m_veg = m_meadow & (hv_r < 0.048)
    flora_id = np.where(m_veg, np.where(hv_r2 < 0.48, np.uint8(6), np.where(hv_r2 < 0.86, np.uint8(7), np.uint8(8))), flora_id)

    # Attach ultra-fast NumPy TerrainVolume directly to WorldBuilder (bedrock_y=-58 for 60-80 block depth!)
    tv = TerrainVolume(
        x0=x_min, z0=z_min,
        top_y=top_y, crust_lo=crust_lo,
        top_mat=top_mat, sub_mat=sub_mat,
        water_top=water_top, kelp_top=kelp_top,
        flora_id=flora_id, valid=valid,
        palette=palette, bedrock_y=-58,
    )
    w.set_terrain_volume(tv)

    kelp_count = int(np.count_nonzero(kelp_top > 0))
    sg_count = int(np.count_nonzero((flora_id == 1) | (flora_id == 2)))
    pk_count = int(np.count_nonzero((flora_id >= 3) & (flora_id <= 5)))
    magma_count = int(np.count_nonzero(top_mat == 14))
    reed_count = int(np.count_nonzero((flora_id == 9) | (flora_id == 10)))

    # ---- PASS 3: POUR BOTH 3-TIER SOLID-BACKED HIGHLAND WATERFALLS! ----
    waterfall_cells: list[tuple[int, int, int, int]] = []  # (x, y, z, back_dx)

    # --- WATERFALL #1: East Gorge 3-Tier Cascade (Z=-1120, X=1019..1062, Y=74 -> 36, facing West -> back_dx=+1) ---
    for z in range(-1124, -1115):
        fx_end = _wf1_t1x(z)
        for x in range(1004, fx_end):
            w.clear(x, LAKE_Y + 1, z, x, 86, z)
            w.put(x, LAKE_Y, z, "minecraft:water[level=0]")
        for x in range(fx_end - 3, fx_end + 1):
            w.put(x, 33, z, "minecraft:stone")
            w.put(x, 34, z, "minecraft:calcite" if (x + z) % 2 == 0 else "minecraft:prismarine")
            w.put(x, 35, z, "minecraft:water[level=0]")
            w.put(x, 36, z, "minecraft:water[level=0]")

    for x in range(1037, 1064):
        ix = x - x_min
        for z in range(-1128, -1111):
            iz = z - z_min
            if wf_water_bed[ix, iz]:
                bed_y = int(top_y[ix, iz])
                w.clear(x, bed_y + 1, z, x, 88, z)
                for wy in range(bed_y + 1, 75):
                    w.put(x, wy, z, "minecraft:water[level=0]")
                    if wy == 74:
                        waterfall_cells.append((x, wy, z, +1))

    # Tier 3 (Y=74 -> 60)
    for z in range(-1122, -1117):
        tx = _wf1_t3x(z)
        for x in range(tx + 1, 1037):
            w.clear(x, 74, z, x, 88, z)
            w.put(x, 73, z, "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:deepslate")
            w.put(x, 74, z, "minecraft:water[level=0]")
            waterfall_cells.append((x, 74, z, +1))
        w.clear(tx - 1, 61, z, tx, 88, z)
        for y in range(60, 75):
            if y <= 73:
                w.put(tx + 1, y, z, "minecraft:mossy_cobblestone" if (y + z) % 2 == 0 else "minecraft:deepslate")
            w.put(tx, y, z, "minecraft:water[level=0]")
            waterfall_cells.append((tx, y, z, +1))

    # Tier 2 (Y=60 -> 47)
    for z in range(-1123, -1116):
        tx = _wf1_t2x(z)
        shelf_end = _wf1_t3x(z) if abs(z + 1120) <= 2 else 1031
        for x in range(tx + 1, shelf_end):
            w.clear(x, 60, z, x, 84, z)
            w.put(x, 59, z, "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:tuff")
            w.put(x, 60, z, "minecraft:water[level=0]")
            waterfall_cells.append((x, 60, z, +1))
        w.clear(tx - 1, 48, z, tx, 84, z)
        for y in range(47, 61):
            if y <= 59:
                w.put(tx + 1, y, z, "minecraft:mossy_cobblestone" if (y + z) % 2 == 0 else "minecraft:andesite")
            w.put(tx, y, z, "minecraft:water[level=0]")
            waterfall_cells.append((tx, y, z, +1))

    # Tier 1 (Y=47 -> 36)
    for z in range(-1124, -1115):
        tx = _wf1_t1x(z)
        shelf_end = _wf1_t2x(z) if abs(z + 1120) <= 3 else 1025
        for x in range(tx + 1, shelf_end):
            w.clear(x, 47, z, x, 80, z)
            w.put(x, 46, z, "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:deepslate")
            w.put(x, 47, z, "minecraft:water[level=0]")
            waterfall_cells.append((x, 47, z, +1))
        w.clear(tx - 2, 37, z, tx, 80, z)
        for y in range(37, 48):
            if y <= 46:
                w.put(tx + 1, y, z, "minecraft:mossy_cobblestone" if (y + z) % 2 == 0 else "minecraft:deepslate")
            w.put(tx, y, z, "minecraft:water[level=0]")
            waterfall_cells.append((tx, y, z, +1))

    for bx, by, bz in [(1022, 47, -1120), (1027, 60, -1119)]:
        w.put(bx, by, bz, "minecraft:mossy_cobblestone")
        waterfall_cells = [c for c in waterfall_cells if c[:3] != (bx, by, bz)]
    for bx, by, bz in [(1019, 36, -1126), (1019, 37, -1126), (1019, 36, -1114), (1019, 37, -1114), (1016, 36, -1128), (1016, 36, -1112)]:
        w.put(bx, by - 1, bz, "minecraft:deepslate")
        w.put(bx, by, bz, "minecraft:mossy_cobblestone")

    # --- WATERFALL #2: SW High-Mountain 3-Tier Cascade (Z=-1520, X=-900..-853, Y=84 -> 36, facing East -> back_dx=-1) ---
    for z in range(-1524, -1515):
        fx_start = _wf2_t1x(z) + 1
        for x in range(fx_start, -837):
            w.clear(x, LAKE_Y + 1, z, x, 98, z)
            w.put(x, LAKE_Y, z, "minecraft:water[level=0]")
        for x in range(fx_start - 1, fx_start + 3):
            w.put(x, 33, z, "minecraft:stone")
            w.put(x, 34, z, "minecraft:calcite" if (x + z) % 2 == 0 else "minecraft:prismarine")
            w.put(x, 35, z, "minecraft:water[level=0]")
            w.put(x, 36, z, "minecraft:water[level=0]")

    for x in range(-900, -870):
        ix = x - x_min
        for z in range(-1529, -1510):
            iz = z - z_min
            if wf_water_bed[ix, iz]:
                bed_y = int(top_y[ix, iz])
                w.clear(x, bed_y + 1, z, x, 98, z)
                for wy in range(bed_y + 1, 85):
                    w.put(x, wy, z, "minecraft:water[level=0]")
                    if wy == 84:
                        waterfall_cells.append((x, wy, z, -1))

    # Tier 3 (Y=84 -> 68)
    for z in range(-1522, -1517):
        tx = _wf2_t3x(z)
        for x in range(-870, tx):
            w.clear(x, 84, z, x, 98, z)
            w.put(x, 83, z, "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:deepslate")
            w.put(x, 84, z, "minecraft:water[level=0]")
            waterfall_cells.append((x, 84, z, -1))
        w.clear(tx, 69, z, tx + 1, 98, z)
        for y in range(68, 85):
            if y <= 83:
                w.put(tx - 1, y, z, "minecraft:mossy_cobblestone" if (y + z) % 2 == 0 else "minecraft:deepslate")
            w.put(tx, y, z, "minecraft:water[level=0]")
            waterfall_cells.append((tx, y, z, -1))

    # Tier 2 (Y=68 -> 52)
    for z in range(-1523, -1516):
        tx = _wf2_t2x(z)
        shelf_start = (_wf2_t3x(z) + 1) if abs(z + 1520) <= 2 else -864
        for x in range(shelf_start, tx):
            w.clear(x, 68, z, x, 96, z)
            w.put(x, 67, z, "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:tuff")
            w.put(x, 68, z, "minecraft:water[level=0]")
            waterfall_cells.append((x, 68, z, -1))
        w.clear(tx, 53, z, tx + 1, 96, z)
        for y in range(52, 69):
            if y <= 67:
                w.put(tx - 1, y, z, "minecraft:mossy_cobblestone" if (y + z) % 2 == 0 else "minecraft:andesite")
            w.put(tx, y, z, "minecraft:water[level=0]")
            waterfall_cells.append((tx, y, z, -1))

    # Tier 1 (Y=52 -> 36)
    for z in range(-1524, -1515):
        tx = _wf2_t1x(z)
        shelf_start = (_wf2_t2x(z) + 1) if abs(z + 1520) <= 3 else -858
        for x in range(shelf_start, tx):
            w.clear(x, 52, z, x, 92, z)
            w.put(x, 51, z, "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:deepslate")
            w.put(x, 52, z, "minecraft:water[level=0]")
            waterfall_cells.append((x, 52, z, -1))
        w.clear(tx, 37, z, tx + 2, 92, z)
        for y in range(37, 53):
            if y <= 51:
                w.put(tx - 1, y, z, "minecraft:mossy_cobblestone" if (y + z) % 2 == 0 else "minecraft:deepslate")
            w.put(tx, y, z, "minecraft:water[level=0]")
            waterfall_cells.append((tx, y, z, -1))

    for bx, by, bz in [(-856, 52, -1520), (-861, 68, -1519)]:
        w.put(bx, by, bz, "minecraft:mossy_cobblestone")
        waterfall_cells = [c for c in waterfall_cells if c[:3] != (bx, by, bz)]

    # ---- PASS 4: Shoreline Boulders, 1,150+ Highland Pines & Living Underwater Landmarks + 420 Aquatic Mobs! ----
    # A) Mossy shoreline boulders sampled directly from true shoreline mask
    shore_idx = np.argwhere(valid & (top_y >= LAKE_Y - 1) & (top_y <= LAKE_Y + 2) & (c_dist > 22.0) & (~wf_rock_mask))
    rng.shuffle(shore_idx)
    boulders = 0
    boulder_grid: set[tuple[int, int]] = set()
    for ix, iz in shore_idx:
        if boulders >= 220:
            break
        bx, bz = int(ix) + x_min, int(iz) + z_min
        cell = (bx >> 4, bz >> 4)
        if cell in boulder_grid:
            continue
        boulder_grid.add(cell)
        bh = int(top_y[ix, iz])
        for ox in range(-1, 2):
            for oz in range(-1, 2):
                if abs(ox) + abs(oz) <= 1:
                    w.put(bx + ox, bh, bz + oz, "minecraft:mossy_cobblestone" if (ox + oz) % 2 == 0 else "minecraft:andesite")
                    if ox == 0 and oz == 0:
                        w.put(bx, bh + 1, bz, "minecraft:mossy_cobblestone")
        boulders += 1

    # B) 1,150+ Varied Scottish Highland Spruce Pines & 2x2 Mega-Spruces across valleys, mountains & all 5 islands!
    tree_idx = np.argwhere(
        valid & (top_y >= LAKE_Y + 2) & (top_y <= 84) & (slope <= 2)
        & ((top_mat == 1) | (top_mat == 2)) & (c_dist > 17.0) & (~wf_water_bed)
    )
    # Sample uniformly via fast NumPy permutation
    np_rng = np.random.default_rng(19950901)
    perm = np_rng.permutation(len(tree_idx))
    pines_placed = 0
    tree_buckets: set[tuple[int, int]] = set()
    for pi in perm:
        if pines_placed >= 1150:
            break
        ix, iz = int(tree_idx[pi, 0]), int(tree_idx[pi, 1])
        px, pz = ix + x_min, iz + z_min
        # Keep waterfall drop channels clear while letting pines frame canyon cliffs
        if (1002 <= px <= 1065 and -1129 <= pz <= -1111) or (-902 <= px <= -835 and -1529 <= pz <= -1511):
            continue
        # Spatial grid hash (9-block cell -> O(1) spacing check!)
        cell = (px // 9, pz // 9)
        if cell in tree_buckets:
            continue
        tree_buckets.add(cell)
        gy = int(top_y[ix, iz])
        is_mega = (rng.random() < 0.24) and (gy >= LAKE_Y + 4)
        if is_mega:
            _place_highland_pine(w, px, gy, pz, h=rng.randint(15, 23), style=3)
        else:
            _place_highland_pine(w, px, gy, pz, h=rng.randint(8, 15), style=rng.randint(0, 2))
        pines_placed += 1

    # C) Build Canonical Submerged Underwater Landmarks (aquatic wildlife spawns AFTER Boathouse & piers!)
    _build_underwater_landmarks(w, tv, rng)

    print(
        f"  [3.1] Built COLOSSAL Scottish Black Lake (2560x2048, depth 60-80, Y=-44..36), 7 wild islands with beaches, 2 Highland waterfalls, "
        f"{pines_placed} pines, {boulders} boulders, {reed_count} reeds | "
        f"UNDERWATER: {kelp_count} kelp stalks, {sg_count} seagrass, {pk_count} glowing sea-pickle reefs, "
        f"{magma_count} bubble vents!"
    )
    meta = {
        "lake_span": "2560x2048",
        "max_lake_depth": 80,
        "lake_islands": 7,
        "kelp_stalks": kelp_count,
        "seagrass_plants": sg_count,
        "sea_pickle_clusters": pk_count,
        "bubble_vents": magma_count,
        "highland_pines": pines_placed,
        "underwater_landmarks": 3,
    }
    return waterfall_cells, meta


def _build_underwater_landmarks(w: WorldBuilder, tv: TerrainVolume, rng: random.Random) -> None:
    """Sculpt rich submerged Hogwarts Black Lake sights (100% underwater — pure wild Scotland above!)."""
    def bed_y(x: int, z: int) -> int:
        return int(tv.top_y[x - tv.x0, z - tv.z0])

    # ---- LANDMARK 1: Sunken Merpeople Village & Ancient Standing Stone Circle (Goblet of Fire Second Task!) ----
    # Abyssal central Black Lake floor around (-40, -1150) pre-mirror / (-40, +1150) canonical, depth 60-80!
    mcx, mcz = -40, -1150
    aby = bed_y(mcx, mcz)
    for ox in range(-3, 4):
        for oz in range(-3, 4):
            d = math.hypot(ox, oz)
            if d <= 3.3:
                by = bed_y(mcx + ox, mcz + oz)
                for y in range(by, aby + 2):
                    w.put(mcx + ox, y, mcz + oz, "minecraft:mossy_stone_bricks" if (ox + oz + y) % 2 == 0 else "minecraft:cracked_deepslate_bricks")
    w.put(mcx, aby + 2, mcz, "minecraft:sea_lantern")
    w.put(mcx, aby + 3, mcz, "minecraft:mossy_stone_brick_slab[type=bottom,waterlogged=true]")
    for ox, oz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        w.put(mcx + ox, aby + 2, mcz + oz, "minecraft:sea_pickle[pickles=4,waterlogged=true]")

    for i in range(8):
        ang = i * (math.pi / 4.0) + 0.18
        px = int(round(mcx + math.cos(ang) * 14.0))
        pz = int(round(mcz + math.sin(ang) * 14.0))
        py0 = bed_y(px, pz)
        ph = 9 + (i % 3) * 2
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                if abs(dx) + abs(dz) <= 1:
                    col_h = ph if (dx == 0 and dz == 0) else ph - 2 - ((dx + dz + i) & 1)
                    for y in range(py0 - 1, min(20, py0 + col_h)):
                        mat = "minecraft:mossy_stone_bricks" if (y + dx + dz) % 3 == 0 else ("minecraft:deepslate_bricks" if (y + i) % 2 == 0 else "minecraft:cracked_stone_bricks")
                        w.put(px + dx, y, pz + dz, mat)
        top_p = min(20, py0 + ph)
        w.put(px, min(18, py0 + ph // 2), pz, "minecraft:sea_lantern")
        w.put(px, top_p, pz, "minecraft:sea_pickle[pickles=4,waterlogged=true]")
        for kx, kz in ((px + 2, pz), (px - 2, pz), (px, pz + 2), (px, pz - 2)):
            kby = bed_y(kx, kz)
            if kby < 16:
                ktip = min(30, kby + rng.randint(14, 24))
                for ky in range(kby + 1, ktip):
                    w.put(kx, ky, kz, "minecraft:kelp_plant")
                w.put(kx, ktip, kz, "minecraft:kelp[age=25]")

    # ---- LANDMARK 2: Slytherin Underwater Basalt Reef Arch (X=-56..-38, Z=-104..-84, Y=14..27) ----
    # Positioned directly outside future Slytherin Dungeon Common Room panoramic underwater windows!
    acx, acz = -47, -94
    for t_step in range(-10, 11):
        # Diagonal basalt/mossy arch spanning South-West -> North-East facing the Castle cliff!
        ax = acx + int(round(t_step * 0.45))
        az = acz + int(round(t_step * 0.85))
        frac = abs(t_step) / 10.0
        arch_bot = int(round(25.0 - (frac * frac) * 11.0))
        arch_top = arch_bot + 3
        by = bed_y(ax, az)
        for ox in range(-1, 2):
            for oz in range(-1, 2):
                if abs(ox) + abs(oz) > 1:
                    continue
                if abs(t_step) >= 7:
                    # Solid arch piers rooted deep into lakebed
                    for y in range(by - 1, arch_top + 1):
                        w.put(ax + ox, y, az + oz, "minecraft:mossy_cobblestone" if (y + ox) % 3 == 0 else "minecraft:deepslate")
                else:
                    # Spanning underwater arch bridge with clear swim-through gap beneath!
                    for y in range(arch_bot, arch_top + 1):
                        w.put(ax + ox, y, az + oz, "minecraft:mossy_cobblestone" if (y + oz) % 2 == 0 else "minecraft:tuff")
        if abs(t_step) in (0, 4, 8):
            w.put(ax, arch_top + 1, az, "minecraft:sea_pickle[pickles=4,waterlogged=true]")
    # 3 dramatic rising bubble vents right beneath the Slytherin Underwater Arch!
    for mx, mz in ((acx, acz), (acx - 2, acz + 3), (acx + 2, acz - 3)):
        mby = bed_y(mx, mz)
        w.put(mx, mby, mz, "minecraft:magma_block")
        w.put(mx, mby + 1, mz, "minecraft:water[level=0]")

    # ---- LANDMARK 3: Sunken Ancient Hogwarts Rowboat Wreck (+58, -202, Y=17..23) ----
    wcx, wcz = 58, -202
    wby = bed_y(wcx, wcz)
    if wby <= 25:
        for lx in range(-5, 6):
            hw = 2 if abs(lx) <= 3 else (1 if abs(lx) == 4 else 0)
            tilt = 1 if lx > 2 else 0
            for lz in range(-hw, hw + 1):
                # Hull keel & weathered dark oak ribs
                w.put(wcx + lx, wby + tilt, wcz + lz, "minecraft:dark_oak_planks" if (lx + lz) % 2 == 0 else "minecraft:spruce_planks")
                if abs(lz) == hw and abs(lx) <= 4:
                    w.put(wcx + lx, wby + 1 + tilt, wcz + lz, "minecraft:dark_oak_planks")
                    if lx % 2 == 0:
                        w.put(wcx + lx, wby + 2 + tilt, wcz + lz, "minecraft:spruce_fence[waterlogged=true]")
        # Broken mast & sunken supply barrels + glowing sea pickles
        for dy in range(1, 6):
            w.put(wcx - 1, wby + dy, wcz, "minecraft:spruce_log[axis=y]")
        w.put(wcx + 1, wby + 1, wcz, "minecraft:barrel[facing=up,open=false]")
        w.put(wcx + 2, wby + 1, wcz + 1, "minecraft:sea_pickle[pickles=3,waterlogged=true]")
        w.put(wcx - 3, wby + 2, wcz - 1, "minecraft:sea_pickle[pickles=3,waterlogged=true]")

    # ---- NATURAL UNDERWATER BOULDER REEF SPIRES & SUBMERGED FALLEN PINES (65 formations) ----
    reef_spots = np.argwhere(tv.valid & (tv.top_y >= 10) & (tv.top_y <= 26))
    np_rng = np.random.default_rng(771995)
    if len(reef_spots) > 0:
        picks = np_rng.choice(len(reef_spots), size=min(65, len(reef_spots)), replace=False)
        for idx in picks:
            ix, iz = int(reef_spots[idx, 0]), int(reef_spots[idx, 1])
            rx, rz = ix + tv.x0, iz + tv.z0
            if -24 <= rx <= 24 and -178 <= rz <= -124:
                continue
            rby = int(tv.top_y[ix, iz])
            if rng.random() < 0.65:
                # Mossy underwater basalt/deepslate reef spire
                sh = rng.randint(3, 7)
                for y in range(rby, min(31, rby + sh)):
                    w.put(rx, y, rz, "minecraft:mossy_cobblestone" if y % 2 == 0 else "minecraft:deepslate")
                w.put(rx, min(31, rby + sh), rz, "minecraft:sea_pickle[pickles=2,waterlogged=true]")
            else:
                # Submerged fallen mossy spruce log on the lakebed
                ln = rng.randint(4, 7)
                axis = "x" if rng.random() < 0.5 else "z"
                for k in range(ln):
                    lx = rx + (k if axis == "x" else 0)
                    lz = rz + (k if axis == "z" else 0)
                    if tv.in_bounds(lx, lz) and bed_y(lx, lz) < 31:
                        w.put(lx, bed_y(lx, lz) + 1, lz, f"minecraft:spruce_log[axis={axis}]")

def _populate_lake_wildlife(w: WorldBuilder, rng: random.Random) -> dict:
    """Spawn persistent swimming fish, squids, glow squids, axolotls & turtles strictly AFTER
    all Boathouse piers, harbor towers, and cliffs are built, requiring a 3x3x3 pure water envelope!
    """
    tv = w.terrain_volume
    assert tv is not None
    mobs_placed = 0

    def _spawn_water_mob(mob_id: str, x: float, y: float, z: float, extra: dict | None = None) -> bool:
        nonlocal mobs_placed
        ix, iy, iz = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
        if not tv.in_bounds(ix, iz):
            return False
        if not tv.valid[ix - tv.x0, iz - tv.z0]:
            return False
        by = int(tv.top_y[ix - tv.x0, iz - tv.z0])
        if by > LAKE_Y - 5 or iy < by + 2 or iy > LAKE_Y - 2:
            return False
        # Strict 3x3x3 pure minecraft:water[level=0] envelope (zero piers, stone, kelp, or air!)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if w.get(ix + dx, iy + dy, iz + dz) != "minecraft:water[level=0]":
                        return False
        w.add_aquatic_mob(mob_id, x, y, z, yaw=rng.uniform(0.0, 360.0), extra=extra)
        mobs_placed += 1
        return True

    # 1) Dense Showcase Schools right in the Slytherin Underwater Vista, open Harbor Basin, Abyss & 7 Islands!
    hotspots = [
        (-48, -94, 24, 24, 14, 6, 12),      # Slytherin Underwater Arch & Dungeon Windows Vista!
        (-56, -138, 22, 16, 10, 4, 8),      # West Castle Cliff Drop-Off
        (0, -200, 22, 22, 12, 5, 6),        # Open Black Lake strictly outside Boathouse breakwater piers!
        (58, -202, 22, 14, 12, 4, 5),       # Sunken Rowboat Wreck
        (-40, -1150, 34, 22, 14, 10, 16),   # Abyssal Sunken Merpeople Village & Standing Stones!
        (1002, -1120, 18, 12, 8, 2, 5),     # East Waterfall Plunge Lagoon!
        (-834, -1520, 18, 12, 8, 3, 5),     # SW Alpine Cascade Plunge Lagoon!
        (-360, -840, 48, 14, 8, 4, 2),      # Pine Crag Isle Cove
        (240, -1020, 42, 12, 8, 4, 0),      # Misty Skerry Reefs
        (-620, -1380, 60, 16, 10, 8, 2),    # Black Loch Grand Isle Shores
        (410, -1420, 46, 14, 8, 7, 0),      # North Fjord Spire Isle
        (700, -1060, 42, 12, 8, 4, 2),      # Lighthouse Isle
        (-140, -1620, 48, 14, 8, 6, 2),     # South Spire Isle
    ]
    for hx, hz, hrad, n_sal, n_cod, n_sq, n_gsq in hotspots:
        for mob_id, cnt in (
            ("minecraft:salmon", n_sal),
            ("minecraft:cod", n_cod),
            ("minecraft:squid", n_sq),
            ("minecraft:glow_squid", n_gsq),
        ):
            placed = 0
            for _ in range(cnt * 8):
                if placed >= cnt:
                    break
                sx = hx + rng.uniform(-hrad, hrad)
                sz = hz + rng.uniform(-hrad, hrad)
                ix, iz = int(math.floor(sx)), int(math.floor(sz))
                if not tv.in_bounds(ix, iz) or not tv.valid[ix - tv.x0, iz - tv.z0]:
                    continue
                by = int(tv.top_y[ix - tv.x0, iz - tv.z0])
                if by > LAKE_Y - 5:
                    continue
                if mob_id == "minecraft:glow_squid":
                    sy = rng.uniform(by + 2.2, min(LAKE_Y - 4.0, max(by + 12.0, 26.0)))
                else:
                    sy = rng.uniform(by + 2.2, LAKE_Y - 2.0)
                if _spawn_water_mob(mob_id, sx, sy, sz):
                    placed += 1

    # 2) Playful Axolotls in the crystal mossy Waterfall Plunge Lagoons!
    for lx, lz, n_ax in ((1004, -1120, 7), (-836, -1520, 5)):
        for i in range(n_ax):
            for _ in range(12):
                if _spawn_water_mob(
                    "minecraft:axolotl",
                    lx + rng.uniform(-9.0, 9.0),
                    rng.uniform(28.0, 33.8),
                    lz + rng.uniform(-9.0, 9.0),
                    extra={"Variant": NbtInt(i % 4)},
                ):
                    break

    # 3) Wild Scottish Turtles gliding near sunlit island coves!
    for tx, tz in ((-300, -820), (-308, -812), (188, -1005), (195, -998), (-520, -1340), (-530, -1332), (-560, -880), (340, -1400), (-72, -165), (72, -180)):
        _spawn_water_mob("minecraft:turtle", tx + 0.5, 33.5, tz + 0.5)

    print(f"  [3.4] Spawned {mobs_placed} persistent aquatic mobs strictly inside 3x3x3 pure water!")
    return {"aquatic_mobs": mobs_placed}


# ============================================================================
# 2. THE HOGWARTS BOATHOUSE (X -14..+14, Z -152..-126, Y 24..60)
# ============================================================================

def build_hogwarts_boathouse(w: WorldBuilder) -> None:
    """Build the iconic stone & timber Hogwarts Boathouse nestled at the base of the
    Great Hall cliff (Y=36 water mirror) with sheltered indoor boat basin, 8 drivable boats,
    Hagrid's Beacon Lantern, cozy boat-keeper's hearth, and twin harbor lantern breakwater piers!
    """
    def _pier_bot(px: int, pz: int, fallback: int = 24) -> int:
        tv_ = w.terrain_volume
        if tv_ is not None and tv_.in_bounds(px, pz) and bool(tv_.valid[px - tv_.x0, pz - tv_.z0]):
            return max(-44, min(fallback, int(tv_.top_y[px - tv_.x0, pz - tv_.z0])))
        return fallback

    # ---- A. Clear Harbor Basin & Boat Channel (X -16..+16, Z -170..-126, water Y=30..36, solid foundation below!) ----
    for x in range(-18, 19):
        for z in range(-170, -125):
            # Keep cliff solid behind South Boathouse wall (Z >= -126)
            w.clear(x, 31, z, x, 62, z)
            for y in range(30, LAKE_Y + 1):
                w.put(x, y, z, "minecraft:water[level=0]")
            pb = _pier_bot(x, z, 28)
            for y in range(pb, 29):
                w.put(x, y, z, "minecraft:stone" if (x + y + z) % 3 != 0 else "minecraft:deepslate")
            w.put(x, 29, z, "minecraft:gravel" if (x + z) % 3 == 0 else "minecraft:stone")

    # Sculpt rocky cliff buttress seamlessly connecting South Boathouse back wall (Z=-126..-117) to Great Hall cliff!
    for x in range(-19, 20):
        for z in range(-126, -116):
            frac = (z + 126) / 10.0  # 0 at Boathouse back wall, 1 at Great Hall cliff
            cliff_h = int(round(47 + frac * 16 + math.sin(x * 0.35) * 2.0))
            for y in range(29, min(63, cliff_h) + 1):
                if w.get(x, y, z) in ("minecraft:air", "minecraft:water[level=0]"):
                    w.put(x, y, z, "minecraft:mossy_cobblestone" if y <= 40 and (x + y) % 3 == 0 else ("minecraft:stone" if (x + y + z) % 4 != 0 else "minecraft:andesite"))

    # ---- B. Battered Stone Piers & Indoor Quays (Y 24..37, walkable quay surface = Y 37!) ----
    # West Quay (X -14..-6), East Quay (X +6..+14), South Connecting Quay (X -14..+14, Z -130..-126)
    for x in range(-14, 15):
        for z in range(-152, -125):
            in_basin = (-5 <= x <= 5 and -152 <= z <= -131)
            if in_basin:
                continue
            # Solid underwater pier masonry rooted all the way down to the true lakebed (zero floating!)
            pb = _pier_bot(x, z, 24)
            for y in range(pb, 37):
                w.put(x, y, z, "minecraft:mossy_stone_bricks" if y >= 34 and (x + z) % 2 == 0 else masonry(x, y, z))
            # Walkable Quay Deck at Y=37 (feet at Y=38!)
            on_edge = (abs(x) == 6 and z <= -130) or (z == -130 and abs(x) <= 6)
            if on_edge:
                w.put(x, 37, z, LIME_CARVED)
            else:
                w.put(x, 37, z, CUT_LIME if (x + z) % 2 == 0 else "minecraft:polished_andesite")

    # ---- C. Main 2-Block-Thick Boathouse Stone Walls (Y 37..47) + Gables (Y 48..56) ----
    for y in range(38, 48):
        is_band = y in (38, 42, 46, 47)
        for z in range(-152, -125):
            for side in (-1, 1):
                for d in (13, 14):
                    x = side * d
                    w.put(x, y, z, LIME_CARVED if (is_band and d == 14) else masonry(x, y, z))
        for x in range(-14, 15):
            for z in (-152, -151, -127, -126):
                is_ext = z in (-152, -126)
                w.put(x, y, z, LIME_CARVED if (is_band and is_ext) else masonry(x, y, z))

    # Gable triangles on North (Z=-152..-151) & South (Z=-127..-126) rising to Y=56
    for y in range(48, 57):
        hw = max(0, int(round(14.0 - (y - 47) * 1.55)))
        for x in range(-hw, hw + 1):
            for z in (-152, -151, -127, -126):
                w.put(x, y, z, LIME_CARVED if abs(x) >= hw - 1 else masonry(x, y, z))

    # Exterior stepped Gothic buttresses along East & West Boathouse facades + crenellated eaves!
    for bz in (-151, -145, -139, -133, -127):
        for side in (-1, 1):
            # Leave space on East wall for the East Cliffside Exit Archway at Z=-133!
            if side == 1 and bz == -133:
                continue
            for y in range(30, 48):
                w.put(side * 15, y, bz, LIME_CARVED if y in (37, 43, 47) else masonry(side * 15, y, bz))
            w.put(side * 15, 48, bz, f"{CUT_LIME_STAIR}[facing={'west' if side > 0 else 'east'},half=bottom]")

    # ---- D. Steep Pitched Slate Roof (Y 47..57) & 5 Exposed Dark-Oak Hammerbeam Trusses ----
    for z in range(-153, -125):
        for x in range(-15, 16):
            dist = abs(x)
            ry = int(round(57 - dist * 0.68))
            if dist <= 15:
                w.put(x, ry, z, "minecraft:deepslate_tiles" if (x + z) % 4 != 0 else "minecraft:deepslate_bricks")
                if -151 <= z <= -127 and dist <= 13:
                    w.put(x, ry - 1, z, "minecraft:dark_oak_planks")
                if x == 0:
                    w.put(0, ry + 1, z, "minecraft:oxidized_copper")

    # 5 Interior Dark-Oak Roof Trusses & 3 Custom 3D Hanging Gothic Chandeliers above the Boat Basin!
    for tz in (-148, -143, -138, -133, -129):
        for x in range(-12, 13):
            w.put(x, 47, tz, "decorative_blocks:dark_oak_beam[axis=x]")
        w.put(-12, 46, tz, "decorative_blocks:dark_oak_support[facing=east,horizontal=big,vertical=big,up=true]")
        w.put(12, 46, tz, "decorative_blocks:dark_oak_support[facing=west,horizontal=big,vertical=big,up=true]")
        for y in range(48, 55):
            w.put(0, y, tz, "decorative_blocks:dark_oak_beam[axis=y]")
        if tz in (-148, -138, -129):
            w.put(0, 43, tz, "hogwarts_core:hogwarts_chandelier[grand=false]")
            if w.get(0, 41, tz) == "minecraft:air":
                w.put(0, 41, tz, "minecraft:light[level=15]")
        # Warm Hogwarts Gothic wall sconces along both Boathouse interior stone walls
        w.put(-12, 41, tz, "hogwarts_core:hogwarts_wall_sconce[facing=east]")
        if tz != -133:
            w.put(12, 41, tz, "hogwarts_core:hogwarts_wall_sconce[facing=west]")
    # Extra overhead light pools above Boathouse quays & boat basin (Y=41)
    for lx, lz in ((-6, -130), (-4, -128), (0, -130), (4, -128), (6, -130), (-8, -143), (8, -143), (-8, -135), (8, -135)):
        if w.get(lx, 41, lz) == "minecraft:air":
            w.put(lx, 41, lz, "minecraft:light[level=14]")
    # Golden Gothic candelabras framing the Boathouse inner stone quay corners
    for cx, cz in ((-12, -149), (12, -149), (-12, -128), (12, -128)):
        if w.get(cx, 38, cz) == "minecraft:air" and w.get(cx, 37, cz) != "minecraft:air":
            w.put(cx, 38, cz, "hogwarts_core:gothic_candelabra")

    # ---- E. Soaring North Boat-Entry Water Archway (Z=-152..-151, X=-5..+5, Y=37..47) + Lifted Portcullis ----
    for y in range(37, 48):
        hw = 5 if y <= 43 else (4 if y == 44 else (3 if y == 45 else (2 if y == 46 else 1)))
        for x in range(-hw, hw + 1):
            w.clear(x, y, -153, x, y, -150)
            # Lifted wrought-iron portcullis teeth overhead (Y=45..46) — leaves 8 full open blocks above water!
            if y in (45, 46) and abs(x) <= hw - 1:
                w.put(x, y, -152, "minecraft:iron_bars")
    # Decorative rose/lancet window high in North Gable above the water arch (Y=50..54)
    for y in range(50, 54):
        hw = 1 if y <= 52 else 0
        for x in range(-hw, hw + 1):
            w.clear(x, y, -152, x, y, -151)
            w.put(x, y, -152, "minecraft:yellow_stained_glass_pane" if x == 0 else "create:ornate_iron_window")

    # ---- F. Twin Harbor Breakwater Piers & Beacon Lantern Towers (Z=-166..-153, X=±9..±12) ----
    for side in (-1, 1):
        for z in range(-166, -152):
            for d in (9, 10, 11):
                x = side * d
                pb = _pier_bot(x, z, 24)
                for y in range(pb, 38):
                    w.put(x, y, z, "minecraft:mossy_stone_bricks" if y in (35, 36) and (x + z) % 2 == 0 else masonry(x, y, z))
            # Outer stone parapet on pier edge
            w.put(side * 11, 38, z, "minecraft:stone_brick_wall")
            if z in (-158, -165):
                w.put(side * 11, 38, z, LIME_CARVED)
                w.put(side * 11, 39, z, "decorative_blocks:stone_pillar")
                w.put(side * 11, 40, z, "hogwarts_core:courtyard_brazier")
        # Tall Harbor Stone Beacon Tower at pier tips (Z=-166..-164, X=±10..±11, Y=38..49)!
        bx = side * 10
        bz = -165
        for y in range(38, 48):
            for ox in (-1, 0, 1):
                for oz in (-1, 0, 1):
                    if abs(ox) + abs(oz) <= 1 or y in (38, 44, 47):
                        if 44 <= y <= 46 and (ox == 0 or oz == 0) and not (ox == 0 and oz == 0):
                            w.put(bx + ox, y, bz + oz, "minecraft:yellow_stained_glass_pane")
                        elif 44 <= y <= 46 and ox == 0 and oz == 0:
                            w.put(bx, y, bz, "minecraft:glowstone")
                        else:
                            w.put(bx + ox, y, bz + oz, LIME_CARVED if y in (38, 43, 47) else masonry(bx + ox, y, bz + oz))
        for dy in range(0, 4):
            rad = max(0.3, 1.8 - dy * 0.5)
            for ox in range(-2, 3):
                for oz in range(-2, 3):
                    if math.hypot(ox, oz) <= rad:
                        w.put(bx + ox, 48 + dy, bz + oz, "minecraft:deepslate_tiles")
        w.put(bx, 52, bz, "minecraft:lightning_rod[facing=up]")

    # ---- G. 8 Gothic Stained-Glass Lancet Windows along East & West Boathouse Walls (Y=40..45) ----
    for wz in (-148, -142, -136, -130):
        for side in (-1, 1):
            # Skip West chimney bay (Z=-142) and East Exit Archway bay (Z=-136..-130)
            if side == -1 and wz == -142:
                continue
            if side == 1 and wz in (-136, -130):
                continue
            for y in range(40, 46):
                hw = 1 if y <= 44 else 0
                for dz in range(-hw, hw + 1):
                    w.clear(side * 13, y, wz + dz, side * 14, y, wz + dz)
                    w.put(side * 14, y, wz + dz, "minecraft:yellow_stained_glass_pane" if dz == 0 and y < 45 else "create:ornate_iron_window")
            for dz in (-1, 0, 1):
                w.put(side * 14, 39, wz + dz, LIME_CARVED)

    # ---- H. Boathouse Interior Furnishings: Cozy Hearth, Chimney, Barrels, Mooring Posts, Hagrid's Lantern & 8 Boats! ----
    # 1) West Quay Boat-Keeper's Roaring Stone Hearth & Exterior Smoking Chimney (X=-13..-14, Z=-142..-140)
    for y in range(38, 61):
        for z in (-142, -141, -140):
            if y <= 41 and z == -141:
                w.clear(-13, y, z, -12, y, z)
                w.put(-14, y, z, "minecraft:deepslate_bricks")
            elif y <= 48:
                w.put(-13, y, z, LIME_CARVED if y in (38, 42) else masonry(-13, y, z))
                w.put(-14, y, z, masonry(-14, y, z))
            else:
                if z == -141:
                    w.put(-14, y, z, LIME_CARVED if y == 60 else masonry(-14, y, z))
    w.put(-13, 38, -141, "minecraft:campfire[lit=true,facing=east]")
    w.put(-14, 61, -141, "minecraft:campfire[lit=true,facing=north]")  # Gentle chimney smoke!
    w.put(-12, 42, -141, CUT_LIME_SLAB + "[type=top]")
    w.put(-12, 43, -141, "supplementaries:candle_holder_yellow[lit=true,face=floor,candles=3,facing=east]")

    # 2) Stacked oak supply barrels, benches & warm lanterns on West Quay (keeping X=-10..-7 walkway open!)
    for bz in (-149, -148, -145, -135, -134):
        w.put(-12, 38, bz, "minecraft:barrel[facing=east,open=false]")
    w.put(-12, 39, -149, "minecraft:barrel[facing=up,open=false]")
    w.put(-12, 39, -134, "minecraft:lantern[hanging=false]")
    for bz in (-138, -137):
        w.put(-12, 38, bz, "another_furniture:dark_oak_bench[facing=east,horizontal_1=middle,horizontal_2=middle,back=false]")

    # 3) Wooden mooring bollards & hanging lanterns lining BOTH indoor stone quays (X=±6)
    for mz in (-149, -143, -137, -131):
        w.put(-6, 38, mz, "minecraft:dark_oak_fence")
        w.put(6, 38, mz, "minecraft:dark_oak_fence")
        if mz in (-149, -137):
            w.put(-6, 39, mz, "minecraft:lantern[hanging=false]")
            w.put(6, 39, mz, "minecraft:lantern[hanging=false]")

    # 4) Warm Amendments wall lanterns lining interior Boathouse stone walls
    for lz in (-149, -144, -139, -135, -129):
        w.put(-12, 42, lz, "amendments:wall_lantern[facing=east,attachment=block]")
        if lz not in (-135, -129):
            w.put(12, 42, lz, "amendments:wall_lantern[facing=west,attachment=block]")
    for lx in (-9, 0, 9):
        w.put(lx, 42, -128, "amendments:wall_lantern[facing=north,attachment=block]")

    # 5) INTERACTIVE HAGRID'S BEACON LANTERN on the East Arrival Quay (+8, 38..39, -136)!
    w.put(8, 38, -136, LIME_CARVED)
    w.put(8, 39, -136, HAGRID_LANTERN)
    # Cozy arrival crates & bench on far North-East corner of East Quay (out of the main path!)
    for bz in (-149, -148):
        w.put(12, 38, bz, "minecraft:barrel[facing=west,open=false]")
    w.put(12, 39, -149, "minecraft:lantern[hanging=false]")
    for bz in (-145, -144):
        w.put(12, 38, bz, "another_furniture:dark_oak_bench[facing=west,horizontal_1=middle,horizontal_2=middle,back=false]")

    # 6) 8 REAL DRIVABLE HOGWARTS FIRST-YEAR WOODEN BOATS moored inside harbor & outside breakwater!
    boats = [
        (-3.6, 36.6, -146.0, 180.0, "dark_oak"),
        (-3.6, 36.6, -140.5, 180.0, "spruce"),
        (-3.6, 36.6, -135.0, 180.0, "dark_oak"),
        (3.6,  36.6, -146.0, 180.0, "dark_oak"),
        (3.6,  36.6, -140.5, 180.0, "spruce"),
        (3.6,  36.6, -135.0, 180.0, "dark_oak"),
        # 2 ready to depart right between the harbor breakwater beacon towers!
        (-2.5, 36.6, -158.0, 180.0, "dark_oak"),
        (2.5,  36.6, -162.5, 180.0, "spruce"),
    ]
    for bx, by, bz, yaw, btype in boats:
        w.add_boat(bx, by, bz, yaw=yaw, boat_type=btype)

    # ---- I. Wide East Boathouse Exit Archway (X=+13..+14, Z=-133..-131, Y=38..43) -> Cliffside Stairs! ----
    for y in range(38, 44):
        hw = 1 if y <= 42 else 0
        for dz in range(-hw, hw + 1):
            w.clear(12, y, -132 + dz, 15, y, -132 + dz)
    for z in (-134, -130):
        for y in range(38, 44):
            w.put(15, y, z, LIME_CARVED if y in (38, 43) else "decorative_blocks:stone_pillar")
        w.put(15, 42, z + (1 if z == -134 else -1), "minecraft:air")
    for z in (-134, -130):
        w.put(16, 41, z, "amendments:wall_lantern[facing=east,attachment=block]")


# ============================================================================
# 3. ICONIC CLIFFSIDE STONE STAIRCASE ASCENT (Boathouse Y=37 -> East Courtyard Y=64)
# ============================================================================

def _place_gothic_stair_arch(w: WorldBuilder, cx: int, floor_y: int, cz: int, axis: str = "z") -> None:
    """Place a dramatic spanning medieval stone archway with glowing wall lanterns over a 3-wide walkway."""
    if axis == "z":
        # Spans X = cx-2..cx+2 at Z = cz (walkway X = cx-1..cx+1!)
        for y in range(floor_y + 1, floor_y + 6):
            w.put(cx - 2, y, cz, LIME_CARVED if y in (floor_y + 1, floor_y + 5) else "decorative_blocks:stone_pillar")
            w.put(cx + 2, y, cz, LIME_CARVED if y in (floor_y + 1, floor_y + 5) else "decorative_blocks:stone_pillar")
        for x in range(cx - 2, cx + 3):
            w.put(x, floor_y + 6, cz, LIME_CARVED)
        w.put(cx - 1, floor_y + 5, cz, f"{CUT_LIME_STAIR}[facing=west,half=top]")
        w.put(cx + 1, floor_y + 5, cz, f"{CUT_LIME_STAIR}[facing=east,half=top]")
        w.put(cx - 2, floor_y + 4, cz - 1, "amendments:wall_lantern[facing=north,attachment=block]")
        w.put(cx + 2, floor_y + 4, cz + 1, "amendments:wall_lantern[facing=south,attachment=block]")
        w.put(cx, floor_y + 5, cz, "minecraft:lantern[hanging=true]")
    else:
        # Spans Z = cz-2..cz+2 at X = cx (walkway Z = cz-1..cz+1!)
        for y in range(floor_y + 1, floor_y + 6):
            w.put(cx, y, cz - 2, LIME_CARVED if y in (floor_y + 1, floor_y + 5) else "decorative_blocks:stone_pillar")
            w.put(cx, y, cz + 2, LIME_CARVED if y in (floor_y + 1, floor_y + 5) else "decorative_blocks:stone_pillar")
        for z in range(cz - 2, cz + 3):
            w.put(cx, floor_y + 6, z, LIME_CARVED)
        w.put(cx, floor_y + 5, cz - 1, f"{CUT_LIME_STAIR}[facing=north,half=top]")
        w.put(cx, floor_y + 5, cz + 1, f"{CUT_LIME_STAIR}[facing=south,half=top]")
        w.put(cx, floor_y + 5, cz, "minecraft:lantern[hanging=true]")


def build_cliffside_staircase_ascent(w: WorldBuilder) -> list[tuple[int, int, int]]:
    """Build the sweeping stone cove bridge & 3-flight Cliffside Grand Staircase ascending
    from Boathouse East Quay (X=+14, Y=37, Z=-132) seamlessly up to Object #2's
    East Arrival Courtyard North Archway (X=+27, Y=64, Z=-41).
    Returns the exact centerline path for automated BFS walkability verification!
    """
    # ---- PART A: Stone Arched Cove Bridge (X = 14..29, Z = -134..-130, rising Y = 37 -> 40) ----
    # Exact monotonic elevation per X (strictly ΔY <= 1 so 100% smooth walking!)
    bridge_y = {
        14: 37, 15: 37, 16: 37,
        17: 38, 18: 38,
        19: 39, 20: 39,
        21: 40, 22: 40, 23: 40, 24: 40, 25: 40, 26: 40, 27: 40, 28: 40, 29: 40,
    }
    stair_xs = {17, 19, 21}
    for x in range(14, 30):
        fy = bridge_y[x]
        # Solid stone bridge piers & arched underside plunging down into the cove!
        is_pier_x = x in (15, 20, 25, 29)
        for z in range(-134, -129):
            w.clear(x, fy + 1, z, x, fy + 8, z)
            # Bridge deck & solid stone soffit
            w.put(x, fy - 1, z, masonry(x, fy - 1, z))
            if is_pier_x:
                tv_ = w.terrain_volume
                pb = max(-44, min(24, int(tv_.top_y[x - tv_.x0, z - tv_.z0]))) if (tv_ is not None and tv_.in_bounds(x, z) and bool(tv_.valid[x - tv_.x0, z - tv_.z0])) else 24
                for py in range(pb, fy - 1):
                    w.put(x, py, z, "minecraft:mossy_stone_bricks" if py <= 36 and (x + py) % 2 == 0 else masonry(x, py, z))
            elif z in (-134, -130):
                # Graceful stone bridge spandrel arch between piers
                w.put(x, fy - 2, z, LIME)

            if z in (-134, -130):
                # Leave South side open at the Turning Landing (X=26..28, Z=-130) where Flight 1 begins!
                if z == -130 and 26 <= x <= 28:
                    w.put(x, fy, z, CUT_LIME)
                else:
                    w.put(x, fy, z, LIME_CARVED if x in stair_xs else CUT_LIME)
                    w.put(x, fy + 1, z, "minecraft:stone_brick_wall")
            else:
                if x in stair_xs:
                    w.put(x, fy, z, f"{CUT_LIME_STAIR}[facing=east,half=bottom]")
                else:
                    w.put(x, fy, z, CUT_LIME if (x + z) % 2 == 0 else "minecraft:polished_andesite")

    # Cove Turning Landing parapet on East edge (X=29, Z=-134..-130, Y=40) + glowing brazier!
    for z in range(-134, -129):
        w.put(29, 41, z, "minecraft:stone_brick_wall")
    w.put(29, 41, -134, LIME_CARVED)
    w.put(29, 42, -134, "decorative_blocks:brazier[lit=true]")
    _place_gothic_stair_arch(w, 22, 40, -132, axis="x")

    # ---- PART B: Sweeping Cliffside Ascent Staircase (X = 25..29, Z = -129..-42, rising Y = 40 -> 64!) ----
    # Strictly outside Object #2 Great Hall buttresses (X <= 21)!
    # 3 smooth 8-step flights separated by 2 panoramic Cliff Overlook Landings!
    z_profile: dict[int, tuple[int, bool]] = {}
    # Flight 1: Z = -129 (Y=40), then 8 steps at -128,-126,-124,-122,-120,-118,-116,-114 (Y=41..48)
    z_profile[-129] = (40, False)
    cur_y = 40
    for z in range(-128, -112):
        if (z + 128) % 2 == 0:
            cur_y += 1
            z_profile[z] = (cur_y, True)
        else:
            z_profile[z] = (cur_y, False)
    # Overlook Landing #1: Z = -112..-105 (Y=48)
    for z in range(-112, -104):
        z_profile[z] = (48, False)
    # Flight 2: Z = -104..-89 (8 steps: Y=49..56)
    cur_y = 48
    for z in range(-104, -88):
        if (z + 104) % 2 == 0:
            cur_y += 1
            z_profile[z] = (cur_y, True)
        else:
            z_profile[z] = (cur_y, False)
    # Overlook Landing #2: Z = -88..-81 (Y=56)
    for z in range(-88, -80):
        z_profile[z] = (56, False)
    # Flight 3: Z = -80..-65 (8 steps: Y=57..64)
    cur_y = 56
    for z in range(-80, -64):
        if (z + 80) % 2 == 0:
            cur_y += 1
            z_profile[z] = (cur_y, True)
        else:
            z_profile[z] = (cur_y, False)
    # Upper Cliffside Promenade: Z = -64..-42 (Y=64 — arrives flush with East Courtyard!)
    for z in range(-64, -41):
        z_profile[z] = (64, False)

    assert z_profile[-42][0] == 64, f"Expected Y=64 at Z=-42, got {z_profile[-42]}"

    for z in range(-129, -41):
        fy, is_stair = z_profile[z]
        # Solid battered stone retaining foundation hugging the Scottish cliff below the stairs!
        for x in range(25, 30):
            w.clear(x, fy + 1, z, x, fy + 8, z)
            w.put(x, fy - 1, z, masonry(x, fy - 1, z))
            # Support foundation down into the rock slope (pillars every 4 blocks + battered wall on X=25 & X=29)
            if x in (25, 29) or (z % 4 == 0):
                for py in range(max(28, fy - 24), fy - 1):
                    if w.get(x, py, z) in ("minecraft:air", "minecraft:water[level=0]"):
                        w.put(x, py, z, "minecraft:mossy_stone_bricks" if py <= 38 and (x + py) % 2 == 0 else masonry(x, py, z))
                    else:
                        break

            if x in (25, 29):
                w.put(x, fy, z, LIME_CARVED if is_stair else CUT_LIME)
                w.put(x, fy + 1, z, "minecraft:stone_brick_wall")
                # Periodic sculpted stone posts with warm lanterns along the cliff balustrade!
                if z in (-124, -118, -100, -94, -76, -70, -58, -48):
                    w.put(x, fy + 1, z, LIME_CARVED)
                    w.put(x, fy + 2, z, "minecraft:lantern[hanging=false]")
            else:
                if is_stair:
                    w.put(x, fy, z, f"{CUT_LIME_STAIR}[facing=south,half=bottom]")
                else:
                    w.put(x, fy, z, CUT_LIME if (x + z) % 2 == 0 else "minecraft:polished_andesite")

    # ---- Scenic Panoramic Cliff Overlook Landings (#1 at Z=-111..-106 Y=48, #2 at Z=-87..-82 Y=56) ----
    # First clear any stray Object #2 slope pine trees colliding with the cliffside stairs & overlooks!
    for tx in range(24, 35):
        for tz in range(-120, -68):
            for ty in range(38, 72):
                b = w.get(tx, ty, tz)
                if "spruce_log" in b or "spruce_leaves" in b:
                    w.clear(tx, ty, tz, tx, ty, tz)

    for oz0, oz1, oy in ((-111, -106, 48), (-87, -82, 56)):
        for z in range(oz0, oz1 + 1):
            for x in range(29, 32):
                w.clear(x, oy + 1, z, x, oy + 8, z)
                w.put(x, oy, z, LIME_CARVED if (x == 31 or z in (oz0, oz1)) else CUT_LIME)
                w.put(x, oy - 1, z, masonry(x, oy - 1, z))
                # Solid stone retaining walls under the entire overlook perimeter down to cliff bedrock!
                if x == 31 or z in (oz0, oz1):
                    for py in range(max(28, oy - 22), oy - 1):
                        if w.get(x, py, z) in ("minecraft:air", "minecraft:water[level=0]"):
                            w.put(x, py, z, "minecraft:mossy_stone_bricks" if py <= 38 and (x + py) % 2 == 0 else masonry(x, py, z))
                    w.put(x, oy + 1, z, "minecraft:stone_brick_wall")
            # Clear the old X=29 balustrade along the middle of the overlook so you walk freely out onto the balcony!
            if oz0 < z < oz1:
                w.clear(29, oy + 1, z, 29, oy + 4, z)
        # Corner blazing braziers & oak scenic viewing bench!
        for bz in (oz0, oz1):
            w.put(31, oy + 1, bz, LIME_CARVED)
            w.put(31, oy + 2, bz, "decorative_blocks:brazier[lit=true]")
        for bz in (oz0 + 2, oz0 + 3):
            w.put(30, oy + 1, bz, "another_furniture:dark_oak_bench[facing=east,horizontal_1=middle,horizontal_2=middle,back=false]")
        # Dramatic Gothic stone archway framing the overlook landing!
        _place_gothic_stair_arch(w, 27, oy, oz0 + 2, axis="z")

    # Upper Promenade Gothic archways welcoming arriving First-Years up to the Castle Courtyard!
    _place_gothic_stair_arch(w, 27, 64, -60, axis="z")
    _place_gothic_stair_arch(w, 27, 64, -50, axis="z")

    # ---- PART C: Seamless North Archway Entry into Object #2's East Arrival Courtyard (X=25..29, Z=-41, Y=64) ----
    # Open 3-wide x 5-tall carved Gothic archway right through the courtyard North balustrade (X=26..28, Z=-41)!
    for x in (26, 27, 28):
        w.put(x, 64, -41, "minecraft:polished_andesite" if x == 27 else CUT_LIME)
        w.clear(x, 65, -41, x, 69, -41)
    _place_gothic_stair_arch(w, 27, 64, -41, axis="z")
    # Crown the courtyard gate pillars with twin welcoming braziers!
    w.put(25, 71, -41, "decorative_blocks:brazier[lit=true]")
    w.put(29, 71, -41, "decorative_blocks:brazier[lit=true]")

    # Build centerline verification list
    path = [(x, bridge_y[x], -132) for x in range(14, 28)]
    path += [(27, z_profile[z][0], z) for z in range(-131, -41) if z in z_profile]
    path.append((27, 64, -41))
    return path


def verify_boathouse_and_ascent(w: WorldBuilder, waterfall_cells: list[tuple[int, int, int, int]]) -> None:
    """Strict automated audit for Object #3:
    1) Verify BOTH 3-tier waterfalls have 100% solid rock backing/support AND 100% unobstructed open plunge lagoons!
    2) Verify Object #1 NE Turret & Object #2 Great Hall North Apse / East Buttresses are 100% intact!
    3) Verify interactive Hagrid's Lantern, 8 drivable boats, & >= 200 persistent living aquatic mobs!
    4) Verify 100% continuous walkable BFS path on foot (ΔY<=1, 2 blocks headroom, no jumps/flight!)
       from Boathouse West Quay (-8, 37, -140) -> East Quay (+8, 37, -132) -> Cliffside Stairs
       -> East Arrival Courtyard North Gate (27, 64, -41) -> Spawn (28, 64, -32)!
    """
    # 0) Strict solid-support + open-plunge-lagoon verification on EVERY block of BOTH waterfalls!
    for wx, wy, wz, back_dx in waterfall_cells:
        below = w.get(wx, wy - 1, wz)
        behind = w.get(wx + back_dx, wy, wz)
        if below == "minecraft:air" and behind in ("minecraft:air", "minecraft:water[level=0]"):
            raise RuntimeError(f"Floating waterfall block detected at {(wx, wy, wz)} (back_dx={back_dx}): below={below}, behind={behind}")
    # Open plunge lagoon #1 (East Gorge Waterfall, Z=-1124..-1116, X=1006..1018)
    for fx in range(1006, 1019):
        for fz in range(-1124, -1115):
            if w.get(fx, LAKE_Y, fz) != "minecraft:water[level=0]":
                raise RuntimeError(f"East Waterfall plunge lagoon obstructed at {(fx, LAKE_Y, fz)}: {w.get(fx, LAKE_Y, fz)}")
            for fy in range(LAKE_Y + 1, 80):
                if w.get(fx, fy, fz) != "minecraft:air":
                    raise RuntimeError(f"Stray rock/wall blocking front of East Waterfall at {(fx, fy, fz)}: {w.get(fx, fy, fz)}")
    # Open plunge lagoon #2 (SW High-Mountain Waterfall, Z=-1524..-1516, X=-852..-840)
    for fx in range(-852, -839):
        for fz in range(-1524, -1515):
            if w.get(fx, LAKE_Y, fz) != "minecraft:water[level=0]":
                raise RuntimeError(f"SW Waterfall plunge lagoon obstructed at {(fx, LAKE_Y, fz)}: {w.get(fx, LAKE_Y, fz)}")
            for fy in range(LAKE_Y + 1, 90):
                if w.get(fx, fy, fz) != "minecraft:air":
                    raise RuntimeError(f"Stray rock/wall blocking front of SW Waterfall at {(fx, fy, fz)}: {w.get(fx, fy, fz)}")
    # 1) Verify Object #1 & #2 seam integrity
    for ty in range(66, 81):
        for tx in (19, 20):
            if w.get(tx, ty, -23) == "minecraft:air":
                raise RuntimeError(f"Object #3 damaged Object #1 NE turret at {(tx, ty, -23)}")
    for bz in (-113, -95, -77, -59, -47):
        if w.get(21, 66, bz) == "minecraft:air":
            raise RuntimeError(f"Object #3 damaged Object #2 Great Hall buttress at {(21, 66, bz)}")
    if w.get(0, 66, -114) == "minecraft:air":
        raise RuntimeError("Object #3 damaged Object #2 Great Hall North Apse foundation!")

    # 2) Verify iconic Object #3 landmarks, boats & living aquatic ecosystem
    assert w.get(8, 39, -136) == HAGRID_LANTERN, "Missing Hagrid's Lantern at (8, 39, -136)"
    boats = [e for e in w.entities if str(e["id"]) == "minecraft:boat"]
    assert len(boats) >= 8, f"Expected >= 8 drivable boats, found {len(boats)}"
    aquatic_ids = {"minecraft:salmon", "minecraft:cod", "minecraft:squid", "minecraft:glow_squid", "minecraft:axolotl", "minecraft:turtle"}
    aq_mobs = [e for e in w.entities if str(e["id"]) in aquatic_ids]
    assert len(aq_mobs) >= 200, f"Expected >= 200 persistent aquatic mobs, found {len(aq_mobs)}"

    # 3) Independent BFS walkability check from Boathouse West Quay -> Castle Spawn (28, 64, -32)!
    from collections import deque

    walkable_bases = {
        "create:cut_limestone_bricks", "create:cut_limestone_brick_stairs",
        "hogwarts_core:hogwarts_limestone_carved", "minecraft:polished_andesite",
        "minecraft:stone_bricks", "hogwarts_core:hogwarts_limestone",
    }

    def is_walkable(x: int, y: int, z: int) -> bool:
        b0 = w.get(x, y, z).split("[", 1)[0]
        if b0 not in walkable_bases:
            return False
        b1 = w.get(x, y + 1, z).split("[", 1)[0]
        b2 = w.get(x, y + 2, z).split("[", 1)[0]
        return b1 in ("minecraft:air", "minecraft:red_carpet") and b2 == "minecraft:air"

    start = (-8, 37, -140)
    goal = (28, 64, -32)
    assert is_walkable(*start), f"Boathouse West Quay start blocked: {start}"
    assert is_walkable(*goal), f"Courtyard Spawn goal blocked: {goal}"

    q = deque([(start, 0)])
    seen = {start}
    steps_taken = None
    while q:
        (cx, cy, cz), dist = q.popleft()
        if (cx, cy, cz) == goal:
            steps_taken = dist
            break
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = cx + dx, cz + dz
            if nx < -14 or nx > 34 or nz < -152 or nz > -24:
                continue
            for dy in (-1, 0, 1):
                ny = cy + dy
                if ny < 36 or ny > 66:
                    continue
                np = (nx, ny, nz)
                if np not in seen and is_walkable(nx, ny, nz):
                    # Moving up/down by 1 requires extra head clearance on the lower cell
                    hi_y = max(cy, ny)
                    if w.get(cx, hi_y + 2, cz) == "minecraft:air" or dy == 0:
                        seen.add(np)
                        q.append((np, dist + 1))

    if steps_taken is None:
        raise RuntimeError("BFS FAILED: cannot walk on foot from Boathouse West Quay (-8,37,-140) to Castle Spawn (28,64,-32)!")
    print(f"  [OK] Object #3 audit passed! Boathouse -> Cliff Stairs -> Courtyard Spawn walkable on foot ({steps_taken} steps), {len(boats)} boats, 0 Object #1/#2 seam damage!")


def build_boathouse_and_black_lake(w: WorldBuilder) -> dict:
    """Master entrypoint for Object #3: Boathouse, Colossal Deep Living Black Lake (1024x896) & Cliffside Ascent."""
    print("  [3.1] Expanding COLOSSAL organic Scottish Black Lake (2560x2048, depth 60-80, Y=-44..36), 7 wild islands, 2 waterfalls & abyssal ecosystem...")
    waterfall_cells, meta = build_vast_black_lake_and_highlands(w)
    print("  [3.2] Building Hogwarts Boathouse, breakwater lantern towers, cozy hearth & 8 drivable boats...")
    build_hogwarts_boathouse(w)
    print("  [3.3] Building iconic 3-flight Cliffside Stone Staircase Ascent to East Arrival Courtyard...")
    build_cliffside_staircase_ascent(w)
    uw_stats = _populate_lake_wildlife(w, random.Random(202603))
    verify_boathouse_and_ascent(w, waterfall_cells)
    out = {
        "boathouse_boats": 8,
        "cliff_ascent_delta_y": 27,
        "waterfall_cells_verified": len(waterfall_cells),
    }
    out.update(meta)
    out.update(uw_stats)
    return out
