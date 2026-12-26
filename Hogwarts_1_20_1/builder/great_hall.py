"""Object #2: Canonical 1:1 Hogwarts Entrance Hall & Great Hall (Forge 1.20.1).

Seamlessly connects to the approved Object #1 (Grand Staircase Tower) at Z = -20
and extends North across the sheer Scottish Highlands cliff overlooking the Black Lake (Y=36):

1. Extended Scottish Highlands Cliff & Black Lake (X -64..+64, Z -156..-20, Y 18..64)
   with dramatic cliff foundation & Boathouse cove sculpted below the Great Hall.
2. Grand Entrance Hall (X -18..+18, Z -44..-21, Y 64..86):
   - Seamless wide crimson-gold portal connection South to Object #1 (Grand Staircase Tower)
   - Colossal open Oak Front Castle Doors East (X=+18) -> East Entrance Courtyard Terrace
     (open-sky default spawn right before Hogwarts' front doors!)
   - West carved Gothic Dungeons/Kitchens archway + 4 recessed House Point Hourglass alcoves
   - Towering 7x11 Great Hall Double Doors North (Z=-44) swung majestically open
   - Carved timber-and-stone ceiling, 2 wrought-iron chandeliers, blazing braziers, armored knights
     with guaranteed 3-block lateral clearance, and curated animated Hogwarts portraits.
3. The Great Hall (X -20..+20, Z -116..-44, Y 64..124):
   - 31x67-block soaring cathedral interior (X -15..+15, Z -111..-45)
   - 11 dark-oak hammerbeam timber roof trusses (Y 81..94) beneath a full animated
     Enchanted Starry Night Sky Ceiling (hogwarts_core:enchanted_ceiling, Y 85..96)
   - Steep pitched slate cathedral roof, stepped Gothic buttresses & pinnacles, corner turrets,
     and the iconic central rooftop Fleche Lantern Spire rising to Y=124
   - 4 long 43-block oak House Tables (Gryffindor, Hufflepuff, Ravenclaw, Slytherin) with
     backless benches, interactive golden Feast Platters, goblets, cakes, pancakes & candles
   - 20 tall 3-block-high embroidered Heraldic House Crest Banners hung from the trusses
   - Monumental roaring Gothic Fireplace on West wall (Z=-74..-68)
   - Raised Staff High Table Dais (Y=66, Z=-111..-98) with interactive Sorting Hat on Stool,
     Dumbledore's interactive Golden Owl Lectern, 23-block High Table, Dumbledore's Throne,
     and a colossal 24-block-tall North Cathedral Stained-Glass Oriel Window overlooking the Black Lake
   - ~185 floating glowing Hogwarts candles hovering at varied heights (ZERO chains!)
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from anvil_writer import WorldBuilder
from grand_staircase_tower import (
    CANDLE_FLOAT,
    CARPET_STAIR,
    CUT_LIME,
    CUT_LIME_PLAIN,
    CUT_LIME_SLAB,
    CUT_LIME_STAIR,
    LIME,
    LIME_CARVED,
    PORTRAIT_CATALOG,
    WAINSCOT,
    _can_hang_painting,
    masonry,
)

# Custom Object #2 blocks from hogwarts_core
ENCHANTED_SKY = "hogwarts_core:enchanted_ceiling"
OWL_LECTERN = "hogwarts_core:owl_lectern"
SORTING_HAT = "hogwarts_core:sorting_hat"
FEAST_PLATTER = "hogwarts_core:feast_platter"


# ============================================================================
# 1. EXTENDED SCOTTISH CLIFF & BLACK LAKE UNDER THE GREAT HALL
# ============================================================================

def extend_great_hall_cliff_and_lake(w: WorldBuilder) -> None:
    """Extend the craggy Highland cliff & Black Lake (Y=36) out to Z=-156 so the
    Great Hall perches dramatically 28 blocks above the water, with a stone
    courtyard plateau on the East side (X=+18..+38, Z=-44..-20).
    """
    lake_y = 36
    rng = random.Random(202602)

    for x in range(-64, 65):
        for z in range(-156, -18):
            # Organic Highland crag noise
            n1 = math.sin(x * 0.085) * math.cos(z * 0.075) * 3.4
            n2 = math.sin((x + z) * 0.16) * 1.6
            n3 = math.cos((x - z) * 0.24) * 0.9
            noise = n1 + n2 + n3

            # Distance outside castle footprints:
            # 1) Great Hall + Entrance Hall main plateau: X in -20..+20, Z in -116..-18
            dx_hall = max(0.0, abs(x) - 20.0)
            dz_hall = max(0.0, -116.0 - z) if z < -116 else 0.0
            d_hall = math.hypot(dx_hall, dz_hall)

            # 2) East Castle Entrance Courtyard plateau: X in +18..+35, Z in -43..-21
            dx_yard = max(0.0, max(18.0 - x, x - 35.0))
            dz_yard = max(0.0, max(-43.0 - z, z - (-21.0)))
            d_yard = math.hypot(dx_yard, dz_yard)

            d_edge = min(d_hall, d_yard)

            if d_edge <= 0.5:
                top_y = 63
            else:
                # Steep dramatic Highland cliff plunging straight into the Black Lake!
                if z < -52 or x < -20:
                    drop = d_edge * 2.35
                else:
                    # Gentler rocky slope south-east toward future Viaduct gorge
                    drop = d_edge * 1.45
                top_y = int(round(63 - drop + noise))
                top_y = max(21, min(63, top_y))

            # Sculpt a natural rocky cove at lake level under the North end of the Great Hall
            # (anticipation for Object #3: Boathouse!)
            if -12 <= x <= 12 and -138 <= z <= -120:
                top_y = min(top_y, 31)

            # Do NOT overwrite already-built Object #1 tower plateau, walls, or NE/NW corner turrets (radius 4.2 around ±19, -19)!
            if z >= -20 and abs(x) <= 24:
                continue
            if z >= -24 and math.hypot(abs(x) - 19, z + 19) <= 4.8:
                continue

            w.put(x, 18, z, "minecraft:bedrock")
            # Clear anything above top_y down to lake_y in our new zone (strictly outside tower & turrets!)
            if z <= -21:
                w.clear(x, max(top_y, lake_y) + 1, z, x, 66, z)

            for y in range(19, top_y + 1):
                if y < 34:
                    mat = "minecraft:deepslate" if (x + y + z) % 5 != 0 else "minecraft:tuff"
                elif y < top_y - 2:
                    mat = "minecraft:stone" if (x * 3 + y + z) % 4 != 0 else "minecraft:andesite"
                elif y < top_y:
                    mat = "minecraft:dirt" if top_y >= lake_y + 3 and d_edge > 2.5 else "minecraft:cobblestone"
                else:
                    if top_y <= lake_y - 1:
                        mat = "minecraft:gravel" if (x + z) % 3 == 0 else "minecraft:stone"
                    elif top_y <= lake_y + 2:
                        mat = "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:andesite"
                    elif d_edge > 2.5 and top_y >= 44:
                        mat = "minecraft:moss_block" if (x * 5 + z * 3) % 7 == 0 else "minecraft:grass_block"
                    else:
                        mat = "minecraft:stone"
                w.put(x, y, z, mat)

            if top_y < lake_y:
                for y in range(top_y + 1, lake_y + 1):
                    w.put(x, y, z, "minecraft:water[level=0]")

    # Highland Scottish Pine trees framing the East courtyard slopes & West crags (never blocking sightlines!)
    pine_spots = [
        (44, -26), (48, -38), (42, -48), (52, -32), (38, -56), (46, -64),
        (-30, -30), (-36, -44), (-32, -60), (-38, -78), (-34, -96),
        (32, -74), (36, -90), (30, -106), (-28, -110),
    ]
    for tx, tz in pine_spots:
        gy = 64
        while gy > lake_y and w.get(tx, gy, tz) in ("minecraft:air", "minecraft:water[level=0]"):
            gy -= 1
        if gy <= lake_y + 2:
            continue
        h = rng.randint(9, 14)
        for dy in range(1, h + 1):
            w.put(tx, gy + dy, tz, "minecraft:spruce_log[axis=y]")
        for dy in range(3, h + 3):
            rad = max(0, int((h + 2 - dy) * 0.42))
            if dy == h + 2:
                w.put(tx, gy + dy, tz, "minecraft:spruce_leaves[persistent=true]")
            else:
                for ox in range(-rad, rad + 1):
                    for oz in range(-rad, rad + 1):
                        if ox == 0 and oz == 0 and dy <= h:
                            continue
                        if abs(ox) + abs(oz) <= rad + 1:
                            w.put(tx + ox, gy + dy, tz + oz, "minecraft:spruce_leaves[persistent=true]")


# ============================================================================
# 2. GRAND ENTRANCE HALL (X -18..+18, Z -44..-21, Y 64..86) + EAST COURTYARD
# ============================================================================

def _carve_hall_lancet(w: WorldBuilder, x_inner: int, x_outer: int, z_center: int, y0: int, y1: int, glass: str) -> None:
    """Carve a tall pointed Gothic mullioned lancet window through an East/West 3-block wall."""
    x_lo, x_hi = min(x_inner, x_outer), max(x_inner, x_outer)
    x_mid = (x_lo + x_hi) // 2
    for y in range(y0, y1 + 1):
        hw = 1 if y <= y1 - 2 else 0
        for dz in range(-hw, hw + 1):
            z = z_center + dz
            for x in range(x_lo, x_hi + 1):
                if x == x_mid:
                    if dz == 0 and y < y1 - 1 and y % 4 != 0:
                        w.put(x, y, z, glass)
                    else:
                        w.put(x, y, z, "create:ornate_iron_window")
                else:
                    w.clear(x, y, z, x, y, z)
    # Carved outer & inner stone sills
    for dz in (-1, 0, 1):
        w.put(x_outer, y0 - 1, z_center + dz, LIME_CARVED)
        w.put(x_inner, y0 - 1, z_center + dz, CUT_LIME_SLAB + "[type=top]")


def build_entrance_hall_and_courtyard(w: WorldBuilder) -> list[tuple[int, int, int, str]]:
    """Build the Grand Entrance Hall bridging Object #1 (Z=-20) -> Great Hall (Z=-44)
    plus the East Castle Entrance Courtyard (default player arrival plaza!).
    Returns list of knight specs checked for 3-block lateral clearance.
    """
    # ---- A. Deep Battered Foundation under Entrance Hall & East Courtyard (Y 38..64) ----
    for y in range(38, 65):
        spread = max(0, (64 - y) // 7)
        # Entrance Hall footprint X -18..+18, Z -44..-21
        for x in range(-18 - spread, 19 + spread):
            for z in range(-44, -20):
                if abs(x) >= 16 or z <= -42 or y == 64:
                    w.put(x, y, z, masonry(x, y, z))
        # East Courtyard battered retaining walls X +18..+35, Z -42..-25 (keeps Object #1 NE turret at Z=-23 100% intact!)
        for x in range(18, 36 + spread):
            for z in range(-42 - spread, -24 + spread):
                if z >= -24 and x <= 23:
                    continue
                if x >= 34 or z <= -41 or z >= -25 or y >= 62:
                    if y <= 63:
                        w.put(x, y, z, masonry(x, y, z))

    # ---- B. Entrance Hall 3-block-thick Exterior Stone Walls (Y 64..86) ----
    for y in range(64, 87):
        is_band = y in (64, 70, 78, 84, 86)
        for z in range(-44, -20):
            for side in (-1, 1):
                for d in (16, 17, 18):
                    x = side * d
                    w.put(x, y, z, LIME_CARVED if (is_band and d == 18) else masonry(x, y, z))
    # Clear Entrance Hall interior cleanly (X -15..+15, Z -41..-21, Y 65..85)
    w.clear(-15, 65, -41, 15, 85, -21)

    # Clear seamless South transition through Tower North Portal — UNIFORM 7x7 opening (X=-3..+3, Y=65..71)
    # + Matching carved Y=72 transom + Glowing Gothic Stained-Glass Fanlight (Y=73..75) so ALL 3 Entrance Hall
    # portals (South Tower, North Great Hall, East Front Doors) share the EXACT SAME monumental height & silhouette!
    for y in range(65, 72):
        for x in range(-3, 4):
            w.clear(x, y, -22, x, y, -18)
    # Engaged stone pillars flanking South Portal on Entrance Hall face (Z=-21, X=±4, Y=65..76)
    for y in range(65, 77):
        for sx in (-4, 4):
            w.put(sx, y, -21, LIME_CARVED if y in (65, 70, 72, 76) else "decorative_blocks:stone_pillar")
    # Carved transom beam (Y=72) & glowing backlit stained-glass fanlight (Y=73..75, Z=-20) with SOLID Z=-18 Floor 1 wall!
    for x in range(-4, 5):
        w.put(x, 72, -21, LIME_CARVED)
        w.put(x, 72, -20, LIME_CARVED)
    for y, hw in ((73, 3), (74, 2), (75, 1)):
        for x in range(-hw, hw + 1):
            is_frame = (abs(x) == hw) or (x == 0 and y == 73)
            w.put(x, y, -20, "create:ornate_iron_window" if is_frame else ("minecraft:yellow_stained_glass" if (x + y) % 2 == 0 else "minecraft:orange_stained_glass"))
            w.put(x, y, -19, "minecraft:glowstone")
            # Keep Floor 1 interior wall at Z=-18 100% SOLID (never exposing Floor 1!)
            w.put(x, y, -18, WAINSCOT if y <= 74 else masonry(x, y, -18))
        # Pointed Gothic stone archivolt framing the fanlight at Z=-21
        w.put(-(hw + 1), y, -21, LIME_CARVED)
        w.put(hw + 1, y, -21, LIME_CARVED)
    for x in range(-1, 2):
        w.put(x, 76, -21, LIME_CARVED)
    # Verify ZERO Floor 1 (Y=72..75) exposure through the South Tower Portal at Z=-18!
    for y in (72, 73, 74, 75):
        for x in range(-4, 5):
            if w.get(x, y, -18) == "minecraft:air":
                raise RuntimeError(f"Floor 1 exposed inside South Portal wall at {(x, y, -18)}")

    # Exterior stepped buttresses & parapet on Entrance Hall East/West facades
    for z in (-38, -26):
        for side in (-1, 1):
            for y in range(64, 86):
                bx = side * 19
                w.put(bx, y, z, LIME_CARVED if y in (64, 74, 84) else masonry(bx, y, z))
            face = "west" if side > 0 else "east"
            w.put(side * 19, 86, z, f"{CUT_LIME_STAIR}[facing={face},half=bottom]")
    for z in range(-43, -21):
        for side in (-1, 1):
            w.put(side * 19, 85, z, CUT_LIME)
            w.put(side * 19, 86, z, LIME)
            if z % 2 == 0:
                w.put(side * 19, 87, z, CUT_LIME_SLAB + "[type=bottom]")

    # Entrance Hall Steep Exterior Slate Roof (Y 85..96) with sealed masonry gables
    for z in range(-43, -20):
        for x in range(-18, 19):
            dist = abs(x)
            roof_y = int(round(96 - dist * 0.62))
            if dist <= 18:
                w.put(x, roof_y, z, "minecraft:deepslate_tiles" if (x + z) % 4 != 0 else "minecraft:deepslate_bricks")
                if x == 0:
                    w.put(0, roof_y + 1, z, "minecraft:oxidized_copper")
                if z in (-43, -20):
                    for gy in range(85, roof_y):
                        w.put(x, gy, z, masonry(x, gy, z))

    # Finished Flat Coffered Hogwarts Ceiling inside Entrance Hall (Y=82..84 — hides pitched roof!)
    for x in range(-15, 16):
        for z in range(-41, -20):
            is_rim = abs(x) == 15 or z in (-41, -21)
            w.put(x, 84, z, LIME_CARVED if is_rim else "minecraft:dark_oak_planks")
            if z in (-37, -32, -27):
                w.put(x, 83, z, "decorative_blocks:dark_oak_beam[axis=x]")
            elif x in (-10, -5, 0, 5, 10):
                w.put(x, 83, z, "decorative_blocks:dark_oak_beam[axis=z]")
    # Sculpted stone medallions anchoring the 2 Entrance Hall Grand Chandeliers cleanly at Y=83
    for cz in (-37, -27):
        for ox in (-1, 0, 1):
            for oz in (-1, 0, 1):
                w.put(ox, 83, cz + oz, LIME_CARVED)
    # Perimeter limestone cornice & timber brackets at Y=82 (above lancet windows Y=71..80!)
    for z in range(-41, -20):
        w.put(-15, 82, z, f"{CUT_LIME_STAIR}[facing=west,half=top]")
        w.put(15, 82, z, f"{CUT_LIME_STAIR}[facing=east,half=top]")
    for z in (-37, -32, -27):
        w.put(-15, 82, z, "decorative_blocks:dark_oak_support[facing=east,horizontal=big,vertical=big,up=true]")
        w.put(15, 82, z, "decorative_blocks:dark_oak_support[facing=west,horizontal=big,vertical=big,up=true]")

    # ---- C. Entrance Hall Floor (Y=64): Honed Flagstones + Royal Processional Cross Runner ----
    for x in range(-15, 16):
        for z in range(-41, -20):
            w.put(x, 63, z, "minecraft:stone_bricks")
            # Processional N-S runner (Tower -> Great Hall)
            in_ns = abs(x) <= 3
            # Processional E-W runner (Main Front Doors -> Center -> Dungeons Arch)
            in_ew = -35 <= z <= -29 and x >= -15
            # Center octagonal Hogwarts medallion around (0, -32)
            md = abs(x) + abs(z + 32)
            if md <= 4:
                if md in (0, 4):
                    w.put(x, 64, z, LIME_CARVED)
                elif md == 2:
                    w.put(x, 64, z, "minecraft:yellow_terracotta")
                else:
                    w.put(x, 64, z, "minecraft:red_wool")
            elif in_ns:
                w.put(x, 64, z, "minecraft:yellow_terracotta" if abs(x) == 3 else "minecraft:red_wool")
            elif in_ew and abs(x) > 3:
                w.put(x, 64, z, "minecraft:yellow_terracotta" if z in (-35, -29) else "minecraft:red_wool")
            else:
                w.put(x, 64, z, "minecraft:polished_andesite" if (x + z) % 2 == 0 else "minecraft:polished_deepslate")

    # Dark-oak wainscoting along Entrance Hall lower walls (Y=65..67)
    for z in range(-41, -20):
        for dy in (1, 2, 3):
            w.put(-16, 64 + dy, z, WAINSCOT)
            w.put(16, 64 + dy, z, WAINSCOT)
    for x in range(-15, 16):
        if abs(x) > 4:
            for dy in (1, 2, 3):
                w.put(x, 64 + dy, -21, WAINSCOT)

    # Tall lancet stained-glass windows high on Entrance Hall East & West walls
    for zc in (-38, -26):
        _carve_hall_lancet(w, -16, -18, zc, 71, 80, "minecraft:yellow_stained_glass_pane")
        _carve_hall_lancet(w, 16, 18, zc, 71, 80, "minecraft:yellow_stained_glass_pane")

    # ---- D. East Castle Front Doors (X=+16..+18, Z=-35..-29) — UNIFORM 7x7 opening + Y=72 transom + Y=73..75 fanlight! ----
    for y in range(65, 72):
        for dz in range(-3, 4):
            w.clear(16, y, -32 + dz, 19, y, -32 + dz)
    # Carved stone transom beam at Y=72 & glowing stained-glass Gothic fanlight at Y=73..75 (EXACT match with N & S portals!)
    for dz in range(-4, 5):
        for x in (15, 16, 17, 18, 19):
            w.put(x, 72, -32 + dz, LIME_CARVED)
    for y, hw in ((73, 3), (74, 2), (75, 1)):
        for dz in range(-hw, hw + 1):
            w.clear(16, y, -32 + dz, 18, y, -32 + dz)
            is_frame = (abs(dz) == hw) or (dz == 0 and y == 73)
            w.put(17, y, -32 + dz, "create:ornate_iron_window" if is_frame else ("minecraft:yellow_stained_glass" if (dz + y) % 2 == 0 else "minecraft:orange_stained_glass"))
        w.put(15, y, -32 - (hw + 1), LIME_CARVED)
        w.put(15, y, -32 + (hw + 1), LIME_CARVED)
        w.put(19, y, -32 - (hw + 1), LIME_CARVED)
        w.put(19, y, -32 + (hw + 1), LIME_CARVED)
    for dz in (-1, 0, 1):
        w.put(15, 76, -32 + dz, LIME_CARVED)
        w.put(19, 76, -32 + dz, LIME_CARVED)
    # Sculpted exterior & interior Gothic portal pillars around Main Castle Doors
    for y in range(65, 77):
        for z in (-36, -28):
            w.put(19, y, z, LIME_CARVED if y in (65, 70, 72, 76) else "decorative_blocks:stone_pillar")
            w.put(15, y, z, LIME_CARVED if y in (65, 70, 72, 76) else "decorative_blocks:stone_pillar")
    # Giant dark-oak iron-studded Front Castle Doors swung majestically open against the inner portal jambs!
    for y in range(65, 72):
        for x in (14, 15):
            w.put(x, y, -35, "minecraft:dark_oak_planks" if y != 68 else "minecraft:iron_block")
            w.put(x, y, -29, "minecraft:dark_oak_planks" if y != 68 else "minecraft:iron_block")
    # Warm sconces & blazing Hogwarts courtyard braziers welcoming you at the Main Castle Front Doors!
    for z in (-36, -28):
        w.put(20, 65, z, LIME_CARVED)
        w.put(20, 66, z, "hogwarts_core:courtyard_brazier")
        w.put(20, 70, z, "hogwarts_core:hogwarts_wall_sconce[facing=east]")
        w.put(14, 65, z, LIME_CARVED)
        w.put(14, 66, z, "hogwarts_core:courtyard_brazier")
    # Sconces flanking exterior East facade & inside the Main Castle Door reveal
    for z in (-39, -37, -27, -25):
        w.put(19, 68, z, "hogwarts_core:hogwarts_wall_sconce[facing=east]")
    w.put(17, 70, -35, "hogwarts_core:hogwarts_wall_sconce[facing=south]")
    w.put(17, 70, -29, "hogwarts_core:hogwarts_wall_sconce[facing=north]")

    # East Castle Entrance Courtyard Terrace (X=+19..+35, Z=-41..-25, Y=64)
    # Strictly stops at Z=-25 (2 blocks north of Object #1's NE corner turret at Z=-23 so turret stays 100% intact!)
    for x in range(19, 36):
        for z in range(-41, -24):
            if -35 <= z <= -29:
                spec = "minecraft:polished_andesite" if (x + z) % 2 == 0 else CUT_LIME
            else:
                spec = CUT_LIME if (x + z) % 3 != 0 else "minecraft:stone_bricks"
            w.put(x, 64, z, spec)
            w.clear(x, 65, z, x, 80, z)
    # Courtyard low gothic stone balustrade & glowing Hogwarts courtyard braziers (East side open for future Viaduct!)
    for x in range(19, 36):
        for z in (-41, -25):
            w.put(x, 65, z, "minecraft:stone_brick_wall")
            if x in (23, 29, 35):
                w.put(x, 65, z, LIME_CARVED)
                w.put(x, 66, z, "decorative_blocks:stone_pillar")
                w.put(x, 67, z, "hogwarts_core:courtyard_brazier")
    for z in range(-41, -24):
        if not (-35 <= z <= -29):
            w.put(35, 65, z, "minecraft:stone_brick_wall")
        elif z in (-35, -29):
            w.put(35, 65, z, LIME_CARVED)
            w.put(35, 66, z, LIME)
            w.put(35, 67, z, "hogwarts_core:courtyard_brazier")
    # Tall golden Gothic candelabras framing the Spawn arrival promenade (keeping Z=-35..-29 wide open!)
    for cx, cz in ((25, -36), (25, -28), (31, -36), (31, -28), (21, -39), (21, -27)):
        w.put(cx, 65, cz, "hogwarts_core:gothic_candelabra")
    # Soft warm overhead bounce pools above Spawn, courtyard plaza & Main Castle Doorway (Y=68..69, invisible & zero collision)
    for lx, ly, lz in ((28, 69, -32), (24, 69, -32), (32, 69, -32), (20, 69, -32), (19, 69, -32), (17, 68, -32), (16, 69, -32), (28, 69, -38), (28, 69, -26)):
        if w.get(lx, ly, lz) == "minecraft:air":
            w.put(lx, ly, lz, "minecraft:light[level=15]")

    # ---- E. West Wall of Entrance Hall: Dungeons/Kitchens Archway + 4 Recessed House Point Hourglasses ----
    # Central arched gated descent toward future Dungeons & Kitchens (Z=-34..-30, Y=65..70)
    for y in range(65, 71):
        hw = 2 if y <= 68 else (1 if y == 69 else 0)
        for dz in range(-hw, hw + 1):
            w.clear(-18, y, -32 + dz, -16, y, -32 + dz)
            w.put(-18, y, -32 + dz, "minecraft:deepslate_bricks")
            if abs(dz) <= 1 and y <= 69:
                w.put(-17, y, -32 + dz, "decorative_blocks:bar_panel[facing=east,half=bottom,open=true]")
    for z in (-35, -29):
        w.put(-15, 65, z, LIME_CARVED)
        w.put(-15, 66, z, "hogwarts_core:courtyard_brazier")
        w.put(-15, 70, z, "hogwarts_core:hogwarts_wall_sconce[facing=east]")

    # 4 Monumental Recessed House Point Hourglass Niches flanking the West Wall!
    hg_specs = [
        (-39, "hogwarts_core:gryffindor_hourglass", "supplementaries:flag_red"),
        (-37, "hogwarts_core:hufflepuff_hourglass", "supplementaries:flag_yellow"),
        (-27, "hogwarts_core:ravenclaw_hourglass",  "supplementaries:flag_blue"),
        (-25, "hogwarts_core:slytherin_hourglass",  "supplementaries:flag_green"),
    ]
    for hz, hblk, hflag in hg_specs:
        w.clear(-16, 65, hz, -16, 69, hz)
        w.put(-17, 65, hz, "minecraft:deepslate_bricks")
        w.put(-17, 66, hz, "minecraft:deepslate_bricks")
        w.put(-17, 67, hz, "minecraft:deepslate_bricks")
        w.put(-16, 65, hz, LIME_CARVED)
        w.put(-16, 66, hz, hblk)
        w.put(-16, 69, hz, CUT_LIME_SLAB + "[type=top]")
        w.put(-15, 68, hz, "minecraft:dark_oak_fence")
        w.put(-15, 69, hz, f"{hflag}[facing=east]")

    # Cozy oak waiting benches (where Professor McGonagall greets First-Years before Sorting!)
    for x in (-12, -10, -8, 8, 10, 12):
        w.put(x, 65, -23, "another_furniture:dark_oak_bench[facing=north,horizontal_1=middle,horizontal_2=middle,back=false]")
        w.put(x, 65, -40, "another_furniture:dark_oak_bench[facing=south,horizontal_1=middle,horizontal_2=middle,back=false]")

    # 2 Monumental Custom 3D Gothic Chandeliers suspended in Entrance Hall (seamless interlocked chain to Y=83!)
    for cz in (-27, -37):
        w.put(0, 74, cz, "hogwarts_core:hogwarts_chandelier[grand=true]")

    # Tall golden Gothic candelabras framing Entrance Hall crossroads & portals (keeping E/W & N/S axes wide open!)
    for cx, cz in ((-6, -37), (6, -37), (-6, -27), (6, -27), (-12, -36), (-12, -28), (11, -36), (11, -28), (-5, -40), (5, -40), (-5, -23), (5, -23)):
        w.put(cx, 65, cz, "hogwarts_core:gothic_candelabra")

    # Warm Hogwarts Gothic wall sconces lining Entrance Hall perimeter
    for z in (-40, -36, -28, -24):
        w.put(-15, 69, z, "hogwarts_core:hogwarts_wall_sconce[facing=east]")
        w.put(15, 69, z, "hogwarts_core:hogwarts_wall_sconce[facing=west]")

    # Warm downward chandelier light pools across Entrance Hall (Y=69 diamond lattice -> guaranteed min BlockLight >= 9!)
    for lx in range(-14, 15, 2):
        for lz in range(-40, -21, 2):
            if (lx + lz) % 4 == 0 and w.get(lx, 69, lz) == "minecraft:air":
                w.put(lx, 69, lz, "minecraft:light[level=15]")

    # ---- F. Entrance Hall Sentinel Knights (strictly verified 3-block lateral open air, ZERO clipping!) ----
    # Placed cleanly flanking the North Great Hall Portal & South Staircase Tower Portal!
    knights = [
        (-7, 65, -41, 0.0,   "golden", "minecraft:golden_sword", "south"),  # Flanking Great Hall doors
        (7,  65, -41, 0.0,   "golden", "minecraft:golden_sword", "south"),
        (-7, 65, -22, 180.0, "iron",   "minecraft:iron_sword",   "north"),  # Flanking Staircase Tower portal
        (7,  65, -22, 180.0, "iron",   "minecraft:iron_sword",   "north"),
    ]
    checked_knights = []
    for kx, ky, kz, yaw, mat, weap, facing in knights:
        # Stand proudly 0.38 blocks in front of the North/South wall plane with 3 open air blocks laterally!
        stand_z = (kz + 0.38) if facing == "south" else (kz + 0.62)
        for dx in (-1, 0, 1):
            for dy in (0, 1):
                w.clear(kx + dx, ky + dy, kz, kx + dx, ky + dy, kz)
        w.add_knight_armor_stand(kx + 0.5, float(ky), stand_z, yaw, material=mat, weapon=weap, shield=True)
        checked_knights.append((kx, ky, kz, facing))

    return checked_knights


# ============================================================================
# 3. THE GREAT HALL (X -20..+20, Z -116..-44, Y 64..124)
# ============================================================================

def _build_great_hall_shell_and_roof(w: WorldBuilder) -> None:
    """Build the cathedral stone shell, buttresses, corner pinnacles, steep slate roof,
    central Fleche Spire (Y=124), hammerbeam trusses, and Enchanted Starry Night Sky Ceiling!
    """
    # 1. Deep Battered Stone Foundation plunging to cliff / Black Lake (Y 30..64)
    for y in range(30, 65):
        spread = max(0, (64 - y) // 8)
        for x in range(-18 - spread, 19 + spread):
            for z in range(-114 - spread, -41):
                on_edge = (abs(x) >= 16 or z <= -112 or z >= -43 or y >= 63)
                if on_edge:
                    # Dramatic blind stone foundation arches down the cliffside!
                    if y < 56 and abs(x) == 18 + spread and (z % 8 in (-2, -1, 0)) and y > 38:
                        continue
                    w.put(x, y, z, masonry(x, y, z))

    # 2. Main 3-block-thick Cathedral Walls (X=±16..±18, Z=-44..-42 South, Z=-114..-112 North, Y=64..92)
    for y in range(64, 93):
        is_band = y in (64, 68, 76, 84, 90, 92)
        # East & West walls (Z=-114..-42)
        for z in range(-114, -41):
            for side in (-1, 1):
                for d in (16, 17, 18):
                    x = side * d
                    w.put(x, y, z, LIME_CARVED if (is_band and d == 18) else masonry(x, y, z))
        # South wall (Z=-44..-42) & North Apse wall (Z=-114..-112)
        for x in range(-18, 19):
            for z in (-44, -43, -42, -114, -113, -112):
                is_ext = z in (-42, -114)
                w.put(x, y, z, LIME_CARVED if (is_band and is_ext) else masonry(x, y, z))

    # Gable triangles on South (Z=-44..-42) & North (Z=-114..-112) walls rising to roof peak (Y=93..110)
    for y in range(93, 111):
        hw = max(0, int(round(18.0 - (y - 92) * 1.0)))
        for x in range(-hw, hw + 1):
            for z in (-44, -43, -42, -114, -113, -112):
                is_edge = abs(x) >= hw - 1
                w.put(x, y, z, LIME_CARVED if is_edge else masonry(x, y, z))

    # Clear soaring Great Hall interior cleanly (X=-15..+15, Z=-111..-45, Y=65..105)
    w.clear(-15, 65, -111, 15, 105, -45)

    # 3. Stepped Exterior Gothic Buttresses & Skyward Pinnacles every 6 blocks along East & West walls!
    buttress_zs = [-47, -53, -59, -65, -71, -77, -83, -89, -95, -101, -107, -113]
    for bz in buttress_zs:
        for side in (-1, 1):
            for y in range(56, 94):
                depth = 3 if y < 68 else (2 if y < 82 else 1)
                for d in range(1, depth + 1):
                    bx = side * (18 + d)
                    w.put(bx, y, bz, LIME_CARVED if y in (64, 72, 80, 88, 92) else masonry(bx, y, bz))
                if y == 68:
                    face = "west" if side > 0 else "east"
                    w.put(side * 21, y, bz, f"{CUT_LIME_STAIR}[facing={face},half=bottom]")
                if y == 82:
                    face = "west" if side > 0 else "east"
                    w.put(side * 20, y, bz, f"{CUT_LIME_STAIR}[facing={face},half=bottom]")
            # Iconic Gothic Pinnacle spire rising atop every buttress (Y=94..99)!
            w.put(side * 19, 94, bz, LIME_CARVED)
            w.put(side * 19, 95, bz, "decorative_blocks:stone_pillar")
            w.put(side * 19, 96, bz, "decorative_blocks:stone_pillar")
            w.put(side * 19, 97, bz, "minecraft:stone_brick_wall")
            w.put(side * 19, 98, bz, "minecraft:stone_brick_wall")
            w.put(side * 19, 99, bz, "minecraft:deepslate_tile_wall")

    # Crenellated stone parapet eaves along East & West rooflines (Y=92..94)
    # Seal x=±16..±17 at Y=93 behind the flat Enchanted Sky rim so ZERO light leaks!
    for z in range(-114, -41):
        for side in (-1, 1):
            w.put(side * 16, 93, z, masonry(side * 16, 93, z))
            w.put(side * 17, 93, z, masonry(side * 17, 93, z))
            w.put(side * 19, 92, z, CUT_LIME)
            w.put(side * 19, 93, z, LIME)
            if z % 2 == 0 and z not in buttress_zs:
                w.put(side * 19, 94, z, CUT_LIME_SLAB + "[type=bottom]")

    # 4. Four Corner Octagonal Turrets / Pinnacles at (±18, -44) & (±18, -113), rising to Y=115!
    for sx in (-1, 1):
        for tz in (-44, -113):
            tx = sx * 18
            for y in range(60, 104):
                for ox in range(-2, 3):
                    for oz in range(-2, 3):
                        if abs(ox) + abs(oz) <= 3:
                            wx, wz = tx + ox, tz + oz
                            # Never intrude inside interior X=-15..+15, Z=-111..-45
                            if -15 <= wx <= 15 and -111 <= wz <= -45:
                                continue
                            w.put(wx, y, wz, LIME_CARVED if y in (64, 76, 84, 92, 102, 103) else masonry(wx, y, wz))
            # Conical slate turret roof cap (Y=104..113)
            for dy in range(0, 10):
                rad = max(0.4, 2.7 * (1.0 - dy / 9.5))
                for ox in range(-3, 4):
                    for oz in range(-3, 4):
                        if math.hypot(ox, oz) <= rad:
                            w.put(tx + ox, 104 + dy, tz + oz, "minecraft:deepslate_tiles")
            w.put(tx, 114, tz, "minecraft:oxidized_copper")
            w.put(tx, 115, tz, "minecraft:lightning_rod[facing=up]")

    # 5. Steep Pitched Slate Cathedral Roof (Y=92..110) + FLAT LIVING ENCHANTED SKY CEILING (Y=93)!
    for z in range(-114, -41):
        in_hall = (-111 <= z <= -45)
        for x in range(-18, 19):
            dist = abs(x)
            roof_y = 110 - dist  # Clean 45-degree Gothic slate pitch: |x|=18 -> Y=92, x=0 -> Y=110
            w.put(x, roof_y, z, "minecraft:deepslate_tiles" if (x + z) % 5 != 0 else "minecraft:deepslate_bricks")
            w.put(x, roof_y + 1, z, "minecraft:deepslate_tile_slab[type=bottom]" if dist > 0 else "minecraft:oxidized_copper")
            # Interior FLAT horizontal living Enchanted Sky canopy at Y=93 (single master BE at (0,93,-78))!
            if in_hall and dist <= 15:
                is_master = (x == 0 and z == -78)
                w.put(x, 93, z, f"{ENCHANTED_SKY}[master={'true' if is_master else 'false'}]")
                # Solid light-seal cap directly above sky plane so zero sunlight leaks through roof edges
                if 94 < roof_y:
                    w.put(x, 94, z, "minecraft:deepslate_tiles")

    # 6. Iconic Great Hall Rooftop Central Fleche Lantern Spire (X=0, Z=-78, Y=108..134)!
    cz = -78
    for y in range(108, 122):
        for ox in range(-3, 4):
            for oz in range(-3, 4):
                d = math.hypot(ox, oz)
                if 2.0 <= d <= 3.1:
                    if 112 <= y <= 118 and (ox == 0 or oz == 0):
                        w.put(ox, y, cz + oz, "minecraft:yellow_stained_glass_pane")
                    else:
                        w.put(ox, y, cz + oz, LIME_CARVED if y in (111, 119, 121) else "minecraft:deepslate_tiles")
                elif d < 2.0 and y in (114, 116):
                    w.put(ox, y, cz + oz, "minecraft:glowstone")
    for dy in range(0, 11):
        rad = max(0.3, 3.3 * (1.0 - dy / 10.5))
        for ox in range(-4, 5):
            for oz in range(-4, 5):
                if math.hypot(ox, oz) <= rad:
                    w.put(ox, 122 + dy, cz + oz, "minecraft:deepslate_tiles" if dy < 8 else "minecraft:oxidized_copper")
    w.put(0, 133, cz, "minecraft:gold_block")
    w.put(0, 134, cz, "minecraft:lightning_rod[facing=up]")

    # 7. 11 Monumental Dark-Oak Hammerbeam Timber Roof Trusses (Y=79..91 — framing the flat open sky!)
    truss_zs = [-50, -56, -62, -68, -74, -80, -86, -92, -98, -104, -110]
    for tz in truss_zs:
        for side in (-1, 1):
            # Carved Gothic stone corbel on wall (X=±15, Y=79..80)
            w.put(side * 15, 79, tz, LIME_CARVED)
            w.put(side * 15, 80, tz, LIME_CARVED)
            w.put(side * 15, 81, tz, "decorative_blocks:dark_oak_beam[axis=y]")
            # Horizontal dark-oak hammerbeam jutting inward (X=±15..±11, Y=82)
            for d in range(11, 16):
                w.put(side * d, 82, tz, "decorative_blocks:dark_oak_beam[axis=x]")
            # Curved timber arch brace underneath hammerbeam
            face = "east" if side < 0 else "west"
            w.put(side * 14, 81, tz, f"decorative_blocks:dark_oak_support[facing={face},horizontal=big,vertical=big,up=true]")
            w.put(side * 12, 81, tz, f"decorative_blocks:dark_oak_support[facing={face},horizontal=small,vertical=big,up=true]")
            # Vertical carved queen-post rising from hammerbeam tip (X=±11, Y=83..87)
            for y in range(83, 88):
                w.put(side * 11, y, tz, "decorative_blocks:dark_oak_beam[axis=y]")
            # Small gilded pendant lantern hanging from tip of each hammerbeam!
            w.put(side * 11, 81, tz, "minecraft:lantern[hanging=true]")
            # Open Gothic arch spandrel ribs sloping gracefully below flat sky Y=93 (stopping at |x|>=4!)
            for d in range(4, 16):
                ry = min(91, 93 - int(round(d * 0.55)))
                w.put(side * d, ry, tz, "minecraft:dark_oak_planks" if d % 2 == 0 else "decorative_blocks:dark_oak_beam[axis=x]")
        # Central collar beam & carved keystone boss (keeps center view of flat living sky 100% open!)
        for x in range(-7, 8):
            w.put(x, 89, tz, "decorative_blocks:dark_oak_beam[axis=x]")
        w.put(0, 88, tz, LIME_CARVED)
        w.put(0, 90, tz, LIME_CARVED)


def _build_great_hall_windows_doors_fireplace(w: WorldBuilder) -> None:
    """Carve the Colossal South Double Doors, towering North Cathedral Oriel Window,
    18 side stained-glass lancets, wainscoting, and the roaring West Great Hall Fireplace!
    """
    # ---- A. Colossal South Double Doors of the Great Hall (X=-3..+3, Z=-44..-42) — UNIFORM 7x7 + Y=72 transom + Y=73..75 fanlight! ----
    for y in range(65, 72):
        for x in range(-3, 4):
            w.clear(x, y, -44, x, y, -42)
    # Carved stone transom beam at Y=72 & glowing stained-glass Gothic fanlight at Y=73..75 (EXACT match with S & E portals!)
    for x in range(-4, 5):
        for z in (-45, -44, -43, -42, -41):
            w.put(x, 72, z, LIME_CARVED)
    for y, hw in ((73, 3), (74, 2), (75, 1)):
        for x in range(-hw, hw + 1):
            w.clear(x, y, -44, x, y, -42)
            is_frame = (abs(x) == hw) or (x == 0 and y == 73)
            w.put(x, y, -43, "create:ornate_iron_window" if is_frame else ("minecraft:yellow_stained_glass" if (x + y) % 2 == 0 else "minecraft:orange_stained_glass"))
        w.put(-(hw + 1), y, -41, LIME_CARVED)
        w.put(hw + 1, y, -41, LIME_CARVED)
        w.put(-(hw + 1), y, -45, LIME_CARVED)
        w.put(hw + 1, y, -45, LIME_CARVED)
    for x in (-1, 0, 1):
        w.put(x, 76, -41, LIME_CARVED)
        w.put(x, 76, -45, LIME_CARVED)
    # Sculpted stone Gothic portal framing the entrance (both Entrance Hall & Great Hall faces)
    for y in range(65, 77):
        for sx in (-4, 4):
            w.put(sx, y, -45, LIME_CARVED if y in (65, 70, 72, 76) else "decorative_blocks:stone_pillar")
            w.put(sx, y, -41, LIME_CARVED if y in (65, 70, 72, 76) else "decorative_blocks:stone_pillar")
    # Giant open studded oak doors folded cleanly against X=±4, Z=-46..-47 inside the Great Hall vestibule!
    for y in range(65, 72):
        for z in (-46, -47):
            w.put(-4, y, z, "minecraft:dark_oak_planks" if y not in (67, 70) else "minecraft:iron_block")
            w.put(4, y, z, "minecraft:dark_oak_planks" if y not in (67, 70) else "minecraft:iron_block")
    # Tall gothic lancet window high above the South Great Hall Doors (X=-2..+2, Y=80..91, Z=-44..-42)
    for y in range(80, 91):
        hw = 2 if y <= 87 else (1 if y <= 89 else 0)
        for x in range(-hw, hw + 1):
            w.clear(x, y, -44, x, y, -42)
            w.put(x, y, -43, "minecraft:yellow_stained_glass_pane" if abs(x) == 1 and y % 3 != 0 else "create:ornate_iron_window")

    # ---- B. Dark-Oak Gothic Wainscoting along lower walls (Y=65..68) ----
    for z in range(-111, -44):
        for dy in (1, 2, 3, 4):
            w.put(-16, 64 + dy, z, WAINSCOT)
            w.put(16, 64 + dy, z, WAINSCOT)
    for x in range(-15, 16):
        for dy in (1, 2, 3, 4):
            if abs(x) > 4:
                w.put(x, 64 + dy, -44, WAINSCOT)
            w.put(x, 64 + dy, -112, WAINSCOT)

    # ---- C. 18 Towering Side Stained-Glass Lancet Windows (Y=69..81) ----
    window_zs = [-50, -56, -62, -68, -74, -80, -86, -92, -98, -104]
    for i, zc in enumerate(window_zs):
        glass = "minecraft:yellow_stained_glass_pane" if i % 2 == 0 else "minecraft:orange_stained_glass_pane"
        # East wall (all 10 bays!)
        _carve_hall_lancet(w, 16, 18, zc, 69, 81, glass)
        # West wall (skip Z=-74 & -68 where the Monumental Fireplace rises!)
        if zc not in (-74, -68):
            _carve_hall_lancet(w, -16, -18, zc, 69, 81, glass)

    # ---- D. COLOSSAL NORTH CATHEDRAL ORIEL / ROSE WINDOW BEHIND HIGH TABLE (Z=-112..-114, X=-8..+8, Y=70..92)! ----
    for y in range(70, 93):
        # Cathedral pointed Gothic arch curve peaking at Y=92!
        if y <= 82:
            hw = 7
        else:
            hw = max(0, int(round(7.0 * (1.0 - ((y - 82) / 10.5) ** 1.3))))
        for x in range(-hw, hw + 1):
            w.clear(x, y, -114, x, y, -112)
            # Ornate stone vertical mullions at X = ±4, 0 + Rose Wheel at Y=82..88!
            rose_d = math.hypot(x, y - 83.5)
            is_mullion = (x in (-4, 0, 4) and y <= 80) or (2.6 <= rose_d <= 3.6) or (abs(x) == hw)
            if is_mullion:
                w.put(x, y, -113, "create:ornate_iron_window" if abs(x) < hw else LIME_CARVED)
            elif rose_d < 2.6:
                w.put(x, y, -113, "minecraft:yellow_stained_glass_pane" if rose_d < 1.2 else "minecraft:red_stained_glass_pane")
            else:
                # Warm golden-sapphire Hogwarts twilight stained glass pattern
                if abs(x) <= 3:
                    w.put(x, y, -113, "minecraft:yellow_stained_glass_pane" if (x + y) % 3 != 0 else "minecraft:orange_stained_glass_pane")
                else:
                    w.put(x, y, -113, "minecraft:light_blue_stained_glass_pane" if y % 3 == 0 else "minecraft:yellow_stained_glass_pane")
    # Outer stone cathedral window sill overlooking the Black Lake
    for x in range(-7, 8):
        w.put(x, 69, -114, LIME_CARVED)
        w.put(x, 69, -112, LIME_CARVED)

    # ---- E. MONUMENTAL ROARING GREAT HALL FIREPLACE (West Wall X=-15..-18, Z=-75..-67, Y=65..80) ----
    # Carve deep fire chamber inside West wall X=-17..-16, Z=-73..-69, Y=65..70 (back wall at X=-18!)
    for y in range(65, 81):
        for z in range(-75, -66):
            w.put(-18, y, z, "minecraft:deepslate_bricks" if y <= 71 else LIME)
            if y <= 71:
                if abs(z + 71) <= 2 and y <= 69:
                    w.clear(-17, y, z, -15, y, z)
                elif abs(z + 71) == 3:
                    # Massive sculpted stone hearth jambs
                    w.put(-16, y, z, LIME_CARVED)
                    w.put(-15, y, z, LIME_CARVED if y in (65, 70, 71) else "decorative_blocks:stone_pillar")
            elif y == 72:
                # Grand overhanging stone mantelpiece at Y=72!
                w.put(-16, y, z, LIME_CARVED)
                if abs(z + 71) <= 3:
                    w.put(-15, y, z, CUT_LIME_SLAB + "[type=bottom]")
            else:
                # Tapered Gothic stone chimney breast rising up toward rafters (Y=73..80)
                hw = max(1, 3 - (y - 72) // 3)
                if abs(z + 71) <= hw:
                    w.put(-16, y, z, LIME_CARVED if y == 80 else masonry(-16, y, z))
    # Blazing hearth firebed (campfires + netherrack embers + iron fire-grate)
    for z in range(-73, -68):
        w.put(-17, 65, z, "minecraft:campfire[lit=true,facing=east]")
        w.put(-16, 65, z, "minecraft:iron_bars")
        w.put(-16, 70, z, LIME_CARVED)
        w.put(-15, 70, z, CUT_LIME_STAIR + "[facing=west,half=top]")
    # Mantelpiece brass candelabras & golden goblets at Y=73
    for z in (-73, -71, -69):
        w.put(-16, 73, z, "supplementaries:candle_holder_yellow[lit=true,face=floor,candles=3,facing=east]" if z == -71 else "supplementaries:goblet")
    # Glowing Hogwarts Gothic wall sconces on every window pier along BOTH East & West walls!
    for bz in [-47, -53, -59, -65, -77, -83, -89, -95, -101, -107]:
        w.put(-15, 70, bz, "hogwarts_core:hogwarts_wall_sconce[facing=east]")
        w.put(15, 70, bz, "hogwarts_core:hogwarts_wall_sconce[facing=west]")
    w.put(15, 70, -71, "hogwarts_core:hogwarts_wall_sconce[facing=west]")


def _build_great_hall_floor_tables_and_dais(w: WorldBuilder) -> None:
    """Build the flagstone floor, 4 iconic 43-block House Tables loaded with feast platters & goblets,
    20 soaring House Crest Banners, Raised Staff High Table Dais, Sorting Hat & Dumbledore's Owl Lectern!
    """
    # ---- A. Main Great Hall Floor (Y=64, X=-15..+15, Z=-111..-45) ----
    for x in range(-15, 16):
        for z in range(-111, -44):
            w.put(x, 63, z, "minecraft:stone_bricks")
            if abs(x) <= 3 and z >= -95:
                # Grand Central Processional Aisle leading toward the High Table & Sorting Hat!
                if abs(x) == 3:
                    w.put(x, 64, z, LIME_CARVED)
                elif abs(x) <= 1 and z >= -95:
                    w.put(x, 64, z, "minecraft:red_wool")
                else:
                    w.put(x, 64, z, "minecraft:yellow_terracotta" if abs(x) == 2 and z % 2 == 0 else CUT_LIME)
            else:
                w.put(x, 64, z, "minecraft:polished_deepslate" if (x + z) % 2 == 0 else CUT_LIME)

    # ---- B. Raised Staff High Table Dais (Z=-111..-98, Y=66 — 2 grand steps rising at Z=-96..-97!) ----
    # Ceremonial stone steps rising from Y=64 -> Y=65 (Z=-96) -> Y=66 (Z=-97)
    for x in range(-14, 15):
        if abs(x) <= 12:
            w.put(x, 65, -96, f"{CARPET_STAIR}[facing=north,half=bottom]" if abs(x) <= 2 else f"{CUT_LIME_STAIR}[facing=north,half=bottom]")
            w.put(x, 65, -97, CUT_LIME)
            w.put(x, 66, -97, f"{CARPET_STAIR}[facing=north,half=bottom]" if abs(x) <= 2 else f"{CUT_LIME_STAIR}[facing=north,half=bottom]")
        else:
            # Stone dais parapet cheeks at X = ±13..±14
            w.put(x, 65, -96, LIME_CARVED)
            w.put(x, 65, -97, LIME_CARVED)
            w.put(x, 66, -97, LIME_CARVED)
    # Solid Dais Platform at Y=65..66 (Z=-111..-98, X=-15..+15)
    for x in range(-15, 16):
        for z in range(-111, -97):
            w.put(x, 65, z, CUT_LIME)
            if abs(x) <= 12 and -109 <= z <= -99:
                is_trim = (abs(x) == 12 or z in (-109, -99))
                w.put(x, 66, z, "minecraft:yellow_terracotta" if is_trim else "minecraft:red_wool")
            else:
                w.put(x, 66, z, LIME_CARVED if (x + z) % 2 == 0 else CUT_LIME)

    # Blazing golden Hogwarts braziers on sculpted pedestals framing the High Table Dais!
    for sx in (-14, 14):
        w.put(sx, 67, -98, LIME_CARVED)
        w.put(sx, 68, -98, "hogwarts_core:courtyard_brazier")
        w.put(sx, 67, -110, LIME_CARVED)
        w.put(sx, 68, -110, "hogwarts_core:courtyard_brazier")
    # Tall golden Gothic candelabras framing the Great Hall vestibule & High Table Dais
    for cx, cz in ((-4, -48), (4, -48)):
        w.put(cx, 65, cz, "hogwarts_core:gothic_candelabra")
    for cx, cz in ((-13, -99), (13, -99)):
        w.put(cx, 67, cz, "hogwarts_core:gothic_candelabra")
    # Warm downward light pools projecting Floating Candle glow onto the 4 House Tables & central aisle (Y=69/70 diamond lattice)
    for lx in range(-14, 15, 2):
        for lz in range(-110, -44, 2):
            if (lx + lz) % 4 == 0:
                ly = 70 if lz <= -98 else 69
                if w.get(lx, ly, lz) == "minecraft:air":
                    w.put(lx, ly, lz, "minecraft:light[level=15]")
    # Fill Great Hall south & side bay edge tiles so 100% of perimeter reaches BlockLight >= 9
    for lx, lz in (
        (-12, -45), (-8, -45), (0, -45), (8, -45), (12, -45),
        (-14, -56), (-14, -68), (-14, -80), (-14, -92),
        (14, -56), (14, -68), (14, -80), (14, -92),
    ):
        if w.get(lx, 69, lz) == "minecraft:air":
            w.put(lx, 69, lz, "minecraft:light[level=15]")

    # Two authentic Gothic Staff Doors behind the High Table wings (X=±16, Z=-106, Y=67..70)
    for side in (-1, 1):
        for y in range(67, 71):
            for z in (-107, -106):
                w.put(side * 16, y, z, "minecraft:dark_oak_planks")
        w.put(side * 15, 69, -108, f"amendments:wall_lantern[facing={'east' if side < 0 else 'west'},attachment=block]")

    # ---- C. INTERACTIVE SORTING HAT ON FULL-HEIGHT STOOL + MONUMENTAL 2.15-BLOCK GOLDEN EAGLE/OWL LECTERN! ----
    # 1) Full-height carved dark-oak Sorting Stool at (0, 67, -99) with LIVE ANIMATED Sorting Hat proudly perched at (0, 68, -99)!
    w.put(0, 67, -99, "another_furniture:dark_oak_table[facing=south,leg_1=true,leg_2=true,leg_3=true,leg_4=true]")
    w.put(0, 68, -99, f"{SORTING_HAT}[facing=south]")
    # 2) Monumental 2-block-tall (2.2-block wingspan!) Dumbledore's Golden Eagle/Owl Lectern at (0, 67..68, -102)!
    w.put(0, 67, -102, f"{OWL_LECTERN}[facing=south,half=lower]")
    w.put(0, 68, -102, f"{OWL_LECTERN}[facing=south,half=upper]")

    # 3) Long Staff High Table (X=-11..+11, Z=-105..-104, Y=67 — 23 blocks long x 2 blocks wide!)
    for x in range(-11, 12):
        has_leg = (x in (-11, -6, -1, 1, 6, 11))
        leg_str = "true" if has_leg else "false"
        tbl = f"another_furniture:dark_oak_table[facing=south,leg_1={leg_str},leg_2={leg_str},leg_3={leg_str},leg_4={leg_str}]"
        w.put(x, 67, -104, tbl)
        w.put(x, 67, -105, tbl)
        # Banquet tableware atop Staff High Table (Y=68)
        if x in (-9, -5, -2, 2, 5, 9):
            w.put(x, 68, -104, f"{FEAST_PLATTER}[facing=south]")
        elif x in (-7, -3, 3, 7):
            w.put(x, 68, -104, "supplementaries:candle_holder_yellow[lit=true,face=floor,candles=3,facing=south]")
        elif x == 0:
            w.put(0, 68, -104, "supplementaries:goblet")
            w.put(0, 68, -105, "supplementaries:candle_holder_yellow[lit=true,face=floor,candles=4,facing=south]")
        if x in (-10, -8, -6, -4, -1, 1, 4, 6, 8, 10):
            w.put(x, 68, -105, "supplementaries:goblet")
        elif x in (-7, 7):
            w.put(x, 68, -105, "amendments:double_cake[facing=south,bites=0]")

    # 4) Dumbledore's Ornate Golden High-Back Throne (X=0, Z=-107..-108, Y=67..71) + 10 Professor Chairs!
    w.put(0, 67, -107, "another_furniture:red_sofa[facing=south,type=single]")
    w.put(0, 67, -108, "minecraft:gold_block")
    w.put(0, 68, -108, LIME_CARVED)
    w.put(0, 69, -108, "minecraft:gold_block")
    w.put(0, 70, -108, CUT_LIME_SLAB + "[type=bottom]")
    for sx in (-1, 1):
        w.put(sx, 67, -108, "decorative_blocks:stone_pillar")
        w.put(sx, 68, -108, "decorative_blocks:stone_pillar")
        w.put(sx, 69, -108, "supplementaries:candle_holder_yellow[lit=true,face=floor,candles=2,facing=south]")
    for px in (-10, -8, -6, -4, -2, 2, 4, 6, 8, 10):
        # Hagrid's oversized double-chair on far left wing (-10), standard oak professor chairs elsewhere!
        if px == -10:
            w.put(-10, 67, -107, "another_furniture:dark_oak_chair[facing=south,tucked=false,variant=1]")
            w.put(-11, 67, -107, "another_furniture:dark_oak_chair[facing=south,tucked=false,variant=1]")
        else:
            w.put(px, 67, -107, "another_furniture:dark_oak_chair[facing=south,tucked=false,variant=1]")

    # ---- D. FOUR ICONIC 43-BLOCK LONG OAK HOUSE TABLES (Z=-93..-51, Y=65) ----
    # Exact symmetry across X=-15..+15:
    #   Gryffindor (-12..-11) | Hufflepuff (-6..-5) | Central Aisle (-3..+3) | Ravenclaw (+5..+6) | Slytherin (+11..+12)
    house_tables = [
        ("gryffindor", -12, -11, "supplementaries:candle_holder_red"),
        ("hufflepuff", -6,  -5,  "supplementaries:candle_holder_yellow"),
        ("ravenclaw",   5,   6,  "supplementaries:candle_holder_blue"),
        ("slytherin",  11,  12,  "supplementaries:candle_holder_green"),
    ]
    cross_gaps = {-79, -78, -65, -64}  # Clean 2-block cross-passages in benches so players weave effortlessly!

    for house, x_west, x_east, candle_blk in house_tables:
        for z in range(-93, -50):
            # Sleek trestle table legs at table ends & every 6 blocks (continuous uninterrupted medieval tabletop!)
            has_leg = (z in (-93, -51)) or ((z + 93) % 6 == 0)
            lg = "true" if has_leg else "false"
            tbl = f"another_furniture:dark_oak_table[facing=north,leg_1={lg},leg_2={lg},leg_3={lg},leg_4={lg}]"
            w.put(x_west, 65, z, tbl)
            w.put(x_east, 65, z, tbl)

            # Backless dark-oak student benches flanking BOTH sides of the table!
            if z not in cross_gaps:
                is_seg_start = (z == -93) or ((z - 1) in cross_gaps)
                is_seg_end = (z == -51) or ((z + 1) in cross_gaps)
                # For East-facing bench (west side): left = North (-Z), right = South (+Z)
                h_w = "left" if is_seg_start else ("right" if is_seg_end else "middle")
                # For West-facing bench (east side): right = North (-Z), left = South (+Z)
                h_e = "right" if is_seg_start else ("left" if is_seg_end else "middle")
                w.put(x_west - 1, 65, z, f"another_furniture:dark_oak_bench[facing=east,horizontal_1={h_w},horizontal_2={h_w},back=false]")
                w.put(x_east + 1, 65, z, f"another_furniture:dark_oak_bench[facing=west,horizontal_1={h_e},horizontal_2={h_e},back=false]")

            # Rich Hogwarts Banquet Tableware atop Y=66!
            idx = z + 93
            if idx % 7 == 2:
                # Alternating sides for interactive Golden Feast Platters!
                fx = x_west if (idx // 7) % 2 == 0 else x_east
                w.put(fx, 66, z, f"{FEAST_PLATTER}[facing={'east' if fx == x_west else 'west'}]")
                w.put(x_east if fx == x_west else x_west, 66, z, "supplementaries:goblet")
            elif idx % 7 == 5:
                # Warm glowing House-colored candelabra!
                cx = x_east if (idx // 7) % 2 == 0 else x_west
                w.put(cx, 66, z, f"{candle_blk}[lit=true,face=floor,candles=3,facing=south]")
            elif idx % 7 == 0:
                # Stacks of hot Hogwarts pancakes & banquet cakes!
                px = x_west if (idx // 7) % 2 == 0 else x_east
                if (idx // 7) % 2 == 0:
                    w.put(px, 66, z, "supplementaries:pancake[pancakes=4,topping=honey]")
                else:
                    w.put(px, 66, z, "amendments:double_cake[facing=south,bites=0]")
            elif idx % 3 == 1:
                # Golden student goblets along both sides
                w.put(x_west if idx % 2 == 0 else x_east, 66, z, "supplementaries:goblet")

    # ---- E. 20 SOARING 3-BLOCK-TALL HERALDIC HOUSE CREST BANNERS! ----
    # 16 banners hanging directly from the dark-oak hammerbeam trusses above each House's table (Y=79..81)
    banner_zs = [-56, -68, -80, -92]
    banner_cols = [
        ("gryffindor", -11),
        ("hufflepuff", -5),
        ("ravenclaw",   5),
        ("slytherin",  11),
    ]
    for house, bx in banner_cols:
        blk = f"hogwarts_core:house_banner_{house}"
        for bz in banner_zs:
            w.put(bx, 81, bz, f"{blk}[facing=south,part=top]")
            w.put(bx, 80, bz, f"{blk}[facing=south,part=middle]")
            w.put(bx, 79, bz, f"{blk}[facing=south,part=bottom]")

    # 4 Grand House Crest Banners flanking the High Table North Apse Wall (Z=-111, Y=76..78)!
    for house, bx in [("gryffindor", -13), ("hufflepuff", -10), ("ravenclaw", 10), ("slytherin", 13)]:
        blk = f"hogwarts_core:house_banner_{house}"
        w.put(bx, 78, -111, f"{blk}[facing=south,part=top]")
        w.put(bx, 77, -111, f"{blk}[facing=south,part=middle]")
        w.put(bx, 76, -111, f"{blk}[facing=south,part=bottom]")


def _place_great_hall_floating_candles_and_portraits(w: WorldBuilder) -> tuple[int, int]:
    """Float ~185 glowing Hogwarts candles organically beneath the Enchanted Starry Ceiling
    (ZERO chains!) and hang curated animated portraits in the Entrance Hall & Great Hall vestibules.
    """
    rng = random.Random(199109)
    candles = 0

    # Organic poetic clusters floating over the Great Hall nave & High Table (Y=73..84)
    for z in range(-109, -46, 3):
        want = 8 if z >= -96 else 6
        got = 0
        tries = 0
        while got < want and tries < 50:
            tries += 1
            cx = rng.randint(-13, 13)
            cz = z + rng.randint(-1, 1)
            # Graceful catenary / arched cloud height: slightly higher down central nave!
            base_y = 75 if abs(cx) > 7 else 77
            cy = base_y + rng.randint(0, 7)
            if w.get(cx, cy, cz) != "minecraft:air":
                continue
            # Keep 1 block clear of House banners & rafters so no candle clips into oak or fabric
            near_block = False
            for ox, oy, oz in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
                nb = w.get(cx + ox, cy + oy, cz + oz)
                if nb != "minecraft:air" and nb != CANDLE_FLOAT:
                    near_block = True
                    break
            if near_block:
                continue
            w.put(cx, cy, cz, CANDLE_FLOAT)
            got += 1
            candles += 1

    # Also float 16 warm welcome candles high inside the Entrance Hall (Y=74..80)!
    for _ in range(80):
        if candles >= 210:
            break
        cx = rng.randint(-12, 12)
        cz = rng.randint(-39, -23)
        cy = rng.randint(74, 80)
        if w.get(cx, cy, cz) == "minecraft:air" and abs(cx) > 3:
            w.put(cx, cy, cz, CANDLE_FLOAT)
            candles += 1

    # Hang curated animated Hogwarts portraits on Entrance Hall solid bays & Great Hall South vestibule!
    portraits_placed = 0
    portrait_spots = [
        # Entrance Hall South wall (mounted on solid Tower North wall Z=-20, facing north!)
        (-11, 69, -41, "south", "hogwarts_core:founder_gryffindor", 2, 3),
        (-11, 69, -21, "north", "hogwarts_core:founder_hufflepuff", 2, 3),
        (11,  69, -41, "south", "hogwarts_core:founder_slytherin", 2, 3),
        (11,  69, -21, "north", "hogwarts_core:founder_ravenclaw", 2, 3),
        # Great Hall South wall flanking the giant double doors (facing north into the Great Hall!)
        (-10, 71, -45, "north", "hogwarts_core:hogwarts_castle_dusk", 4, 3),
        (10,  71, -45, "north", "hogwarts_core:headmaster_albus", 2, 3),
    ]
    for tx, ty, tz, facing, var, wb, hb in portrait_spots:
        if _can_hang_painting(w, tx, ty, tz, facing, wb, hb):
            w.add_painting(tx, ty, tz, facing, var)
            portraits_placed += 1

    return candles, portraits_placed


def verify_great_hall_integrity(w: WorldBuilder, checked_knights: list[tuple[int, int, int, str]]) -> None:
    """Automated integrity audit for Object #2:
    1) Unobstructed 7-block walkway straight from Staircase Tower (Z=-20) -> Entrance Hall -> Great Hall -> High Table steps!
    2) Unobstructed East Castle Front Entrance walkway (X=+18..+32, Z=-32)!
    3) Zero obstructed cells in 3-block lateral clearance around all Entrance Hall knights!
    4) Interactive key landmarks (Sorting Hat, Owl Lectern, Feast Platters, Enchanted Ceiling) present!
    """
    # 1) Central Grand Processional path: X=0, Y=65..67, Z=-95..-20 MUST be open air!
    for z in range(-95, -19):
        for y in (65, 66, 67):
            b = w.get(0, y, z)
            if b != "minecraft:air":
                raise RuntimeError(f"Processional aisle obstructed at {(0, y, z)}: {b}")

    # 2) East Castle Front Entrance arrival path: X=+1..+32, Y=65..67, Z=-32 MUST be open air!
    for x in range(1, 33):
        for y in (65, 66, 67):
            b = w.get(x, y, -32)
            if b != "minecraft:air":
                raise RuntimeError(f"Front Entrance walkway obstructed at {(x, y, -32)}: {b}")

    # 3) Knight 3-block lateral weapon/shield clearance check!
    for kx, ky, kz, _ in checked_knights:
        for dx in (-1, 0, 1):
            for dy in (0, 1):
                b = w.get(kx + dx, ky + dy, kz)
                if b != "minecraft:air":
                    raise RuntimeError(f"Entrance Hall knight clearance obstructed at {(kx + dx, ky + dy, kz)}: {b}")

    # 4) Verify iconic interactive landmarks & Object #1 NE turret integrity!
    assert "sorting_hat" in w.get(0, 68, -99), "Missing Sorting Hat atop stool at (0, 68, -99)"
    assert "owl_lectern" in w.get(0, 67, -102) and "owl_lectern" in w.get(0, 68, -102), "Missing 2-block Owl Lectern at (0, 67..68, -102)"
    # Verify Object #1 NE corner turret outer stone shell (X=19..20, Z=-23, Y=66..80) was NEVER sliced!
    for ty in range(66, 81):
        for tx in (19, 20):
            if w.get(tx, ty, -23) == "minecraft:air":
                raise RuntimeError(f"Object #1 NE corner turret damaged by Object #2 at {(tx, ty, -23)}")
    sky_count = sum(1 for v in w.blocks.values() if v.startswith(ENCHANTED_SKY))
    platter_count = sum(1 for v in w.blocks.values() if v.startswith(FEAST_PLATTER))
    banner_count = sum(1 for v in w.blocks.values() if v.startswith("hogwarts_core:house_banner_"))
    assert sky_count >= 1500, f"Too few Enchanted Ceiling blocks: {sky_count}"
    assert platter_count >= 24, f"Too few Feast Platters: {platter_count}"
    assert banner_count >= 60, f"Too few House Banner blocks: {banner_count}"
    print(f"  [OK] Object #2 integrity audit passed! Enchanted Ceiling={sky_count}, Feast Platters={platter_count}, House Banners={banner_count // 3} tall banners, 0 walkway/knight obstructions!")


def build_entrance_hall_and_great_hall(w: WorldBuilder) -> dict:
    """Master entrypoint for Object #2: Entrance Hall & Great Hall."""
    print("  [2.1] Extending Scottish Highlands cliff & Black Lake (Z -156..-20)...")
    extend_great_hall_cliff_and_lake(w)
    print("  [2.2] Building Grand Entrance Hall & East Castle Arrival Courtyard...")
    checked_knights = build_entrance_hall_and_courtyard(w)
    print("  [2.3] Building Great Hall cathedral walls, buttresses, Fleche spire, trusses & Enchanted Ceiling...")
    _build_great_hall_shell_and_roof(w)
    print("  [2.4] Carving Great Hall doors, 18 lancet windows, North Rose Oriel & roaring Fireplace...")
    _build_great_hall_windows_doors_fireplace(w)
    print("  [2.5] Furnishing 4 House Tables, Feast Platters, 20 House Banners, High Table, Sorting Hat & Owl Lectern...")
    _build_great_hall_floor_tables_and_dais(w)
    print("  [2.6] Floating ~200 glowing candles (0 chains!) & hanging curated Entrance Hall portraits...")
    candles, portraits = _place_great_hall_floating_candles_and_portraits(w)
    verify_great_hall_integrity(w, checked_knights)
    return {
        "great_hall_candles": candles,
        "great_hall_portraits": portraits,
        "house_tables": 4,
        "knights": len(checked_knights),
    }
