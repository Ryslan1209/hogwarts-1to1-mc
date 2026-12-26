"""Object #1: Canonical 1:1 Hogwarts Grand Staircase Tower (Forge 1.20.1).

Builds:
- Rugged Scottish Highlands cliffside & Black Lake (Y=36) plateau (Y=64)
- Monumental 7-story Gothic Grand Staircase Tower (X -22..+22, Z -22..+22, Y 38..186)
  with 4 corner turrets, stepped buttresses, tall lancet stained-glass windows,
  gothic ribbed vault ceiling (Y=129..142), and conical slate spire roof
- Ground Floor Grand Foyer (Y=64) with checkered marble, royal scarlet runner,
  4 House Point Hourglasses, Gothic fireplace, antique grandfather clock, owl cage,
  armored knight statues, and Grand Ceremonial Marble Staircase (Floor 0 -> Floor 1)
  containing the Book-1 Trick Vanishing Step
- 7 stacked Gothic arched portrait galleries (Floors 1..7, Y=72..120) with themed
  canonical doorways (Third-Floor Forbidden Corridor, Trophy Alcove, Prefects' Gallery,
  Headmaster's Gargoyle, Room of Requirement wall, and interactive Fat Lady Portrait
  Door into Gryffindor Tower on Floor 7)
- 6 REAL physical Create Mechanical Bearing + Sequenced Gearshift moving staircases
  alternating diagonally between NW and SE corners (NW<->SE pre-mirror; SW<->NE
  after canonical Variant A Z-mirror) with a 7-block buffer from Floor 1 (Y=72)
  to Floor 7 (Y=120). Each rests 24-39s solidly at Landing A, rumbles & smoothly
  pivots 90 deg to dock flush at Landing B, rests solidly, and pivots back
  (plus 18 addressed brass wall switches!)
- 100+ animated museum-grade Hogwarts portraits covering all 8 levels
- ~90 floating glowing candles hovering across the 78-block atrium (zero chains!)
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from nbtlib import Byte, Compound, Float, Int, List, String

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from anvil_writer import WorldBuilder

# Tower interior bounds: X -17..+17, Z -17..+17 (35x35), open atrium -13..+13 (27x27)
IN_MIN, IN_MAX = -17, 17
AT_MIN, AT_MAX = -13, 13
FLOORS = [64, 72, 80, 88, 96, 104, 112, 120]  # Ground (0) .. Floor 7
CEIL_BASE = 129
VAULT_TOP = 142

# Palette helpers
LIME = "hogwarts_core:hogwarts_limestone"
LIME_CARVED = "hogwarts_core:hogwarts_limestone_carved"
WAINSCOT = "hogwarts_core:hogwarts_wainscot"
CUT_LIME = "create:cut_limestone_bricks"
CUT_LIME_PLAIN = "create:cut_limestone"
CUT_LIME_STAIR = "create:cut_limestone_brick_stairs"
CUT_LIME_SLAB = "create:cut_limestone_brick_slab"
CARPET_STAIR = "hogwarts_core:carpeted_limestone_stair"
TRICK_STAIR = "hogwarts_core:trick_step"
CANDLE_FLOAT = "hogwarts_core:floating_candle"


def masonry(x: int, y: int, z: int) -> str:
    """Organic warm Scottish castle stone mix (never monotonous flat gray)."""
    h = ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) & 0xFF
    if y <= 66 and h < 34:
        return "minecraft:mossy_stone_bricks"
    if h < 120:
        return LIME
    if h < 190:
        return CUT_LIME
    if h < 230:
        return "minecraft:stone_bricks"
    return CUT_LIME_PLAIN


# ============================================================================
# 1. SCOTTISH HIGHLANDS CLIFF & BLACK LAKE
# ============================================================================

def build_cliff_and_lake(w: WorldBuilder) -> None:
    lake_y = 36
    rng = random.Random(76129)

    for x in range(-64, 65):
        for z in range(-64, 65):
            # Distance from tower plateau center (0, 2)
            dx = x / 31.0
            dz = (z - 4.0) / 31.0
            dist = math.sqrt(dx * dx + dz * dz)

            # Organic Highland rock noise
            n1 = math.sin(x * 0.09) * math.cos(z * 0.08) * 3.5
            n2 = math.sin((x + z) * 0.17) * 1.8
            n3 = math.cos((x - z) * 0.25) * 1.0
            noise = n1 + n2 + n3

            if dist <= 0.86:
                top_y = 63
            elif z < -18 and dist > 0.86:
                # Steep dramatic cliff dropping straight into the Black Lake!
                drop = (dist - 0.86) * 58.0
                top_y = int(round(63 - drop + noise))
                top_y = max(22, min(63, top_y))
            else:
                # Rolling craggy Scottish hillside toward South/East/West
                slope = max(0.0, dist - 0.86) * 28.0
                top_y = int(round(63 - slope + noise))
                top_y = max(32, min(65, top_y))

            # Keep clear flat forecourt on North side (future Object #2: Entrance Hall & Great Hall)
            if -16 <= x <= 16 and -38 <= z <= -18:
                top_y = 63

            # Bedrock & deep Scottish slate strata
            w.put(x, 18, z, "minecraft:bedrock")
            for y in range(19, top_y + 1):
                if y < 34:
                    mat = "minecraft:deepslate" if (x + y + z) % 5 != 0 else "minecraft:tuff"
                elif y < top_y - 2:
                    mat = "minecraft:stone" if (x * 3 + y + z) % 4 != 0 else "minecraft:andesite"
                elif y < top_y:
                    mat = "minecraft:dirt" if top_y >= lake_y + 2 and dist > 1.02 else "minecraft:cobblestone"
                else:
                    if top_y <= lake_y - 1:
                        mat = "minecraft:gravel" if (x + z) % 3 == 0 else "minecraft:stone"
                    elif top_y <= lake_y + 2:
                        mat = "minecraft:mossy_cobblestone" if (x + z) % 2 == 0 else "minecraft:andesite"
                    elif dist > 1.02 and top_y >= 46:
                        mat = "minecraft:moss_block" if (x * 5 + z * 3) % 7 == 0 else "minecraft:grass_block"
                    else:
                        mat = "minecraft:grass_block" if abs(x) > 22 or abs(z) > 22 else "minecraft:stone"
                w.put(x, y, z, mat)

            # Black Lake water fill
            if top_y < lake_y:
                for y in range(top_y + 1, lake_y + 1):
                    w.put(x, y, z, "minecraft:water[level=0]")

    # Highland Scottish Pine trees along outer rocky slopes (never blocking tower or North forecourt!)
    tree_spots = [
        (-40, 12), (-46, 26), (-36, 36), (-26, 46), (-12, 48), (18, 48),
        (36, 38), (44, 22), (46, -4), (38, 14), (-44, -8), (34, -34),
        (-38, -26), (48, 36), (-50, 18), (52, 10), (26, 42), (-22, 42),
    ]
    for tx, tz in tree_spots:
        # find ground y
        gy = 64
        while gy > 36 and w.get(tx, gy, tz) in ("minecraft:air", "minecraft:water[level=0]"):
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
# 2. TOWER EXTERIOR, CORNER TURRETS, LANCET WINDOWS & CONICAL SLATE SPIRE
# ============================================================================

def build_tower_exterior(w: WorldBuilder, standalone_forecourt: bool = True) -> None:
    # Battered cliff foundation plunging into bedrock/rock (Y 38..64)
    for y in range(38, 65):
        spread = 22 + max(0, (64 - y) // 6)
        for x in range(-spread, spread + 1):
            for z in range(-spread, spread + 1):
                if abs(x) >= 19 or abs(z) >= 19:
                    if abs(x) + abs(z) <= spread * 2 - 4:
                        w.put(x, y, z, masonry(x, y, z))

    # Main 3-block-thick Gothic tower walls (|x| or |z| in 18..20, Y 64..143)
    for y in range(64, 144):
        is_band = (y in FLOORS) or (y in (128, 136, 140, 142))
        for x in range(-20, 21):
            for z in range(-20, 21):
                on_wall = (abs(x) >= 18 or abs(z) >= 18)
                if not on_wall:
                    continue
                if is_band and (abs(x) == 20 or abs(z) == 20):
                    w.put(x, y, z, LIME_CARVED)
                else:
                    w.put(x, y, z, masonry(x, y, z))

    # Stepped Gothic exterior buttresses (protruding at ±21..22)
    buttress_u = (-12, -4, 4, 12)
    for u in buttress_u:
        for side in (-1, 1):
            # East/West walls
            for y in range(64, 140):
                depth = 2 if y < 110 else 1
                for d in range(1, depth + 1):
                    bx = side * (20 + d)
                    w.put(bx, y, u, LIME_CARVED if y in FLOORS else masonry(bx, y, u))
                if y == 110:
                    face = "west" if side > 0 else "east"
                    w.put(side * 22, y, u, f"{CUT_LIME_STAIR}[facing={face},half=bottom]")
                if y == 139:
                    face = "west" if side > 0 else "east"
                    w.put(side * 21, y + 1, u, f"{CUT_LIME_STAIR}[facing={face},half=bottom]")
            # North/South walls (skip North center ±4 at Ground Floor for Entrance Portal!)
            for y in range(64, 140):
                if side == -1 and abs(u) == 4 and y < 78:
                    continue
                depth = 2 if y < 110 else 1
                for d in range(1, depth + 1):
                    bz = side * (20 + d)
                    w.put(u, y, bz, LIME_CARVED if y in FLOORS else masonry(u, y, bz))
                if y == 110:
                    face = "north" if side > 0 else "south"
                    w.put(u, y, side * 22, f"{CUT_LIME_STAIR}[facing={face},half=bottom]")
                if y == 139:
                    face = "north" if side > 0 else "south"
                    w.put(u, y + 1, side * 21, f"{CUT_LIME_STAIR}[facing={face},half=bottom]")

    # Tall Gothic Lancet Stained-Glass Windows on all 4 facades (spanning floors!)
    window_bands = [
        (74, 86, "minecraft:yellow_stained_glass_pane"),
        (90, 102, "minecraft:orange_stained_glass_pane"),
        (106, 118, "minecraft:light_blue_stained_glass_pane"),
        (122, 134, "minecraft:yellow_stained_glass_pane"),
    ]
    for y0, y1, glass in window_bands:
        for u in (-8, 0, 8):
            # Don't cut window over Floor 7 West Fat Lady doorway (u=0, y 121..126)
            for wall in ("north", "south", "east", "west"):
                if wall == "west" and u == 0 and y0 >= 120:
                    continue
                if wall == "east" and u == 0 and y0 >= 120:
                    continue
                # When Entrance Hall (Object #2) attaches to North wall (Y 64..96), never punch
                # lower North tower windows into the Entrance Hall interior or pitched roof!
                if not standalone_forecourt and wall == "north" and y0 < 104:
                    continue
                _carve_lancet_window(w, wall, u, y0, y1, glass)

    # Stone machicolations & crenellated parapet at Y=140..145
    for x in range(-21, 22):
        for z in range(-21, 22):
            if abs(x) == 21 or abs(z) == 21:
                if (x + z) % 2 == 0:
                    w.put(x, 141, z, LIME_CARVED)
                w.put(x, 142, z, CUT_LIME)
                w.put(x, 143, z, LIME)
                if (x + z) % 2 == 0:
                    w.put(x, 144, z, CUT_LIME_SLAB + "[type=bottom]")

    # 4 Iconic Cylindrical Corner Turrets at (±19, ±19), Y 52..168
    for sx in (-1, 1):
        for sz in (-1, 1):
            tx, tz = sx * 19, sz * 19
            _build_corner_turret(w, tx, tz, y_base=52, y_eave=152, spire_h=17)

    # Soaring Conical/Octagonal Slate Spire Roof (Y 143..186) + 4 lit Gothic dormers!
    for dy in range(0, 40):
        y = 143 + dy
        rad = max(0.5, 21.0 * (1.0 - dy / 40.0))
        ir = int(math.ceil(rad)) + 1
        for x in range(-ir, ir + 1):
            for z in range(-ir, ir + 1):
                # Octagonal-circular Hogwarts cone metric
                d = max(math.hypot(x, z), (abs(x) + abs(z)) * 0.72)
                if rad - 1.6 <= d <= rad + 0.35:
                    mat = "minecraft:deepslate_tiles" if (x + y + z) % 5 != 0 else "minecraft:deepslate_bricks"
                    if dy in (0, 12, 24):
                        mat = "minecraft:oxidized_copper" if (x + z) % 3 == 0 else "minecraft:deepslate_tiles"
                    w.put(x, y, z, mat)
                elif d < rad - 1.6 and dy == 0:
                    w.put(x, y, z, "minecraft:deepslate_tiles")
    # Fill all 4 outer roof-corner decks at Y=143 inside the ±20 parapet so ZERO corner sky-gaps exist above vault!
    for x in range(-20, 21):
        for z in range(-20, 21):
            if w.get(x, 143, z) == "minecraft:air":
                w.put(x, 143, z, "minecraft:deepslate_tiles")
    # Oxidized copper & gold finial needle at apex (Y 182..188)
    for y in range(181, 187):
        w.put(0, y, 0, "minecraft:oxidized_copper" if y < 185 else "minecraft:lightning_rod[facing=up]")
    w.put(0, 184, 0, "minecraft:gold_block")

    # 4 Lit Gothic Dormer Windows projecting from the conical spire roof (Y 148..156)
    for wall in ("north", "south", "east", "west"):
        _build_roof_dormer(w, wall, y_base=148)

    # North Grand Entrance Forecourt Porch (Z -21..-36, Y 64) when building Tower standalone
    if standalone_forecourt:
        _build_north_forecourt_porch(w)


def _carve_lancet_window(w: WorldBuilder, wall: str, u: int, y0: int, y1: int, glass: str) -> None:
    for y in range(y0, y1 + 1):
        # Pointed Gothic lancet top taper
        half_w = 1 if y <= y1 - 2 else 0
        for du in range(-half_w, half_w + 1):
            for depth in (18, 19, 20):
                if wall == "north":
                    x, z = u + du, -depth
                elif wall == "south":
                    x, z = u + du, depth
                elif wall == "west":
                    x, z = -depth, u + du
                else:
                    x, z = depth, u + du
                if depth == 19:
                    # Recessed ornate iron/stained glass tracery
                    if du == 0 and y < y1 - 1 and y % 4 != 0:
                        w.put(x, y, z, glass)
                    else:
                        w.put(x, y, z, "create:ornate_iron_window")
                elif depth == 18 and y in FLOORS:
                    # Solid stone floor bridging gallery (depth=17) seamlessly to glass (depth=19) — ZERO floor holes!
                    w.put(x, y, z, LIME_CARVED)
                else:
                    w.clear(x, y, z, x, y, z)
    # Stone sill beneath window
    for du in (-1, 0, 1):
        if wall == "north":
            w.put(u + du, y0 - 1, -20, LIME_CARVED)
        elif wall == "south":
            w.put(u + du, y0 - 1, 20, LIME_CARVED)
        elif wall == "west":
            w.put(-20, y0 - 1, u + du, LIME_CARVED)
        else:
            w.put(20, y0 - 1, u + du, LIME_CARVED)


def _build_corner_turret(w: WorldBuilder, cx: int, cz: int, y_base: int, y_eave: int, spire_h: int) -> None:
    r = 4.2
    for y in range(y_base, y_eave + 1):
        for ox in range(-5, 6):
            for oz in range(-5, 6):
                d = math.hypot(ox, oz)
                if 2.6 <= d <= r:
                    # Keep interior atrium cleanly open inside (-17..+17)
                    wx, wz = cx + ox, cz + oz
                    if IN_MIN <= wx <= IN_MAX and IN_MIN <= wz <= IN_MAX:
                        continue
                    if y in FLOORS or y in (y_eave - 1, y_eave):
                        w.put(wx, y, wz, LIME_CARVED)
                    else:
                        w.put(wx, y, wz, masonry(wx, y, wz))
                elif d < 2.6 and y in (y_base, y_eave):
                    wx, wz = cx + ox, cz + oz
                    if not (IN_MIN <= wx <= IN_MAX and IN_MIN <= wz <= IN_MAX):
                        w.put(wx, y, wz, "minecraft:deepslate_tiles")
    # Arrow-slit warm windows on turret (symmetrical warm glowstone behind BOTH X-facing & Z-facing arrow-slits!)
    for sy in (92, 114, 136):
        dx = 4 if cx > 0 else -4
        dz = 4 if cz > 0 else -4
        in_x = 3 if cx > 0 else -3
        in_z = 3 if cz > 0 else -3
        for dy in range(0, 4):
            w.put(cx + dx, sy + dy, cz, "create:ornate_iron_window")
            w.put(cx, sy + dy, cz + dz, "create:ornate_iron_window")
            w.put(cx + in_x, sy + dy, cz, "minecraft:glowstone")
            w.put(cx, sy + dy, cz + in_z, "minecraft:glowstone")
    # Conical slate turret roof
    for dy in range(0, spire_h):
        y = y_eave + 1 + dy
        rad = max(0.4, 4.9 * (1.0 - dy / spire_h))
        ir = int(math.ceil(rad)) + 1
        for ox in range(-ir, ir + 1):
            for oz in range(-ir, ir + 1):
                if math.hypot(ox, oz) <= rad:
                    w.put(cx + ox, y, cz + oz, "minecraft:deepslate_tiles")
    w.put(cx, y_eave + spire_h + 1, cz, "minecraft:oxidized_copper")
    w.put(cx, y_eave + spire_h + 2, cz, "minecraft:lightning_rod[facing=up]")


def _build_roof_dormer(w: WorldBuilder, wall: str, y_base: int) -> None:
    for dy in range(0, 8):
        y = y_base + dy
        for du in range(-2, 3):
            for dist in range(13, 21):
                if wall == "north":
                    x, z = du, -dist
                elif wall == "south":
                    x, z = du, dist
                elif wall == "west":
                    x, z = -dist, du
                else:
                    x, z = dist, du
                if dy <= 4:
                    if abs(du) == 2 or dist == 20:
                        if abs(du) <= 1 and 1 <= dy <= 3 and dist == 20:
                            w.put(x, y, z, "minecraft:yellow_stained_glass")
                        else:
                            w.put(x, y, z, LIME)
                    else:
                        # Hide warm dormer lantern tucked inside the upper soffit (dy==4) instead of floating mid-air!
                        w.put(x, y, z, "minecraft:glowstone" if dy == 4 and du == 0 and dist == 18 else "minecraft:air")
                else:
                    # Pointed gable roof over dormer
                    gw = max(0, 2 - (dy - 5))
                    if abs(du) <= gw:
                        w.put(x, y, z, "minecraft:deepslate_tiles")


def _build_north_forecourt_porch(w: WorldBuilder) -> None:
    # Cobblestone / limestone grand approach terrace outside the North Entrance Arch (Z -21..-36)
    for x in range(-14, 15):
        for z in range(-36, -20):
            if abs(x) <= 4:
                spec = "minecraft:polished_andesite" if (x + z) % 2 == 0 else CUT_LIME
            else:
                spec = CUT_LIME if (x + z) % 3 != 0 else "minecraft:stone_bricks"
            w.put(x, 64, z, spec)
    # Stone parapet walls flanking the approach terrace (with glowing braziers!)
    for z in range(-36, -20):
        for sx in (-14, 14):
            w.put(sx, 65, z, "minecraft:stone_brick_wall")
            if z in (-35, -28, -22):
                w.put(sx, 65, z, LIME_CARVED)
                w.put(sx, 66, z, LIME)
                w.put(sx, 67, z, "decorative_blocks:brazier[lit=true]")
    # Grand arched entrance portal frame on the outside of North wall (Z=-21..-23)
    for y in range(65, 76):
        for sx in (-5, 5):
            w.put(sx, y, -21, LIME_CARVED if y in (65, 70, 75) else LIME)
            w.put(sx, y, -22, "decorative_blocks:stone_pillar")
    for x in range(-5, 6):
        h_arch = 75 + max(0, 3 - abs(x) // 2)
        for y in range(74, h_arch + 1):
            w.put(x, y, -21, LIME_CARVED)
            w.put(x, y, -22, CUT_LIME)
    # Warm lanterns welcoming you into the Grand Staircase Tower
    for sx in (-4, 4):
        w.put(sx, 69, -23, "amendments:wall_lantern[facing=north,attachment=block]")
        w.put(sx, 65, -23, LIME_CARVED)
        w.put(sx, 66, -23, "supplementaries:candle_holder[lit=true,face=floor,candles=3,facing=north]")


# ============================================================================
# 3. INTERIOR ATRIUM, 7 GOTHIC ARCHED GALLERIES & GROUND FOYER
# ============================================================================

def build_interior_shell_and_galleries(w: WorldBuilder) -> None:
    # Clear the entire towering 35x35x78 interior atrium cleanly first!
    w.clear(IN_MIN, 65, IN_MIN, IN_MAX, VAULT_TOP, IN_MAX)

    # Ground Floor (Y=64) grand marble checkerboard + royal scarlet carpet runner
    for x in range(IN_MIN, IN_MAX + 1):
        for z in range(IN_MIN, IN_MAX + 1):
            # Support sub-floor Y=63
            w.put(x, 63, z, "minecraft:stone_bricks")
            if abs(x) <= 3 and -17 <= z <= 6:
                if abs(x) == 3:
                    w.put(x, 64, z, "minecraft:yellow_terracotta")
                else:
                    w.put(x, 64, z, "minecraft:red_wool")
            elif abs(x) >= 14 or abs(z) >= 14:
                w.put(x, 64, z, CUT_LIME)
            else:
                w.put(x, 64, z, "minecraft:polished_andesite" if (x + z) % 2 == 0 else "minecraft:polished_deepslate")

    # Dark oak gothic wainscoting along bottom 2 blocks of every floor's SOLID interior walls
    # (never blocking carved Gothic lancet window openings!)
    for fy in FLOORS:
        for u in range(IN_MIN, IN_MAX + 1):
            for dy in (1, 2):
                for wx, wz in ((u, IN_MIN - 1), (u, IN_MAX + 1), (IN_MIN - 1, u), (IN_MAX + 1, u)):
                    if w.get(wx, fy + dy, wz) != "minecraft:air":
                        w.put(wx, fy + dy, wz, WAINSCOT)

    # Grand North Entrance Archway (Z = -18..-20, X = -3..+3, Y = 65..71) — uniform 7x7 cathedral portal
    # matching the Great Hall & Main Front Doors identically, topped by a carved Y=72 transom + Y=73..75 fanlight!
    for y in range(65, 72):
        for x in range(-3, 4):
            for z in (-20, -19, -18):
                w.clear(x, y, z, x, y, z)
    # Stone portal jambs at X = ±4, Y = 65..71
    for y in range(65, 72):
        for sx in (-4, 4):
            for z in (-20, -19, -18):
                w.put(sx, y, z, LIME_CARVED if y in (65, 68, 71) else LIME)
    # Solid carved stone transom beam at Y=72 & sealed Floor 1 backing at Z=-18 (Y=72..75)
    for x in range(-5, 6):
        for z in (-20, -19, -18):
            w.put(x, 72, z, LIME_CARVED if z in (-20, -18) else LIME)
            w.put(x, 73, z, WAINSCOT if z == -18 else masonry(x, 73, z))
            w.put(x, 74, z, WAINSCOT if z == -18 else masonry(x, 74, z))
            w.put(x, 75, z, masonry(x, 75, z))
    # Grand crimson runner through portal
    for z in range(-21, -17):
        for x in range(-3, 4):
            w.put(x, 64, z, "minecraft:yellow_terracotta" if abs(x) == 3 else "minecraft:red_wool")

    # 7 Stacked Perimeter Galleries (Floors 1..7: Y=72..120), 4 blocks wide (|x| or |z| in 14..17)
    for f_idx, fy in enumerate(FLOORS[1:], start=1):
        for x in range(IN_MIN, IN_MAX + 1):
            for z in range(IN_MIN, IN_MAX + 1):
                in_gal = (abs(x) >= 14 or abs(z) >= 14)
                if not in_gal:
                    continue
                # Floor deck (inner rim strictly on max(|x|,|z|)==14 so corner walkways stay 100% open!)
                on_inner_rim = (max(abs(x), abs(z)) == 14)
                if on_inner_rim:
                    w.put(x, fy, z, CUT_LIME)
                elif (abs(x) == 16 and abs(z) <= 16) or (abs(z) == 16 and abs(x) <= 16):
                    w.put(x, fy, z, "minecraft:dark_oak_planks")
                else:
                    w.put(x, fy, z, "minecraft:spruce_planks")

                # Royal crimson carpet runner flowing UNBROKEN around all 4 corners (|x|==16 or |z|==16)
                if (abs(x) == 16 and abs(z) <= 16) or (abs(z) == 16 and abs(x) <= 16):
                    w.put(x, fy + 1, z, "minecraft:red_carpet")

                # Inner Gothic balustrade & arcade piers STRICTLY along inner atrium rim max(|x|,|z|)==14!
                # NEVER place stone_brick_wall across gallery corners (min==14, max in 15..17)!
                if on_inner_rim:
                    is_pier = (abs(x) == 14 and abs(z) in (14, 12, 6, 0)) or (abs(z) == 14 and abs(x) in (14, 12, 6, 0))
                    if is_pier:
                        for dy in range(1, 8):
                            w.put(x, fy + dy, z, LIME_CARVED if dy in (1, 4, 7) else "decorative_blocks:stone_pillar")
                        # Warm glowing medieval wall lanterns on piers!
                        if abs(x) == 14 and abs(z) == 6:
                            face = "east" if x < 0 else "west"
                            w.put(x + (1 if x < 0 else -1), fy + 4, z, f"amendments:wall_lantern[facing={face},attachment=block]")
                        if abs(z) == 14 and abs(x) == 6:
                            face = "south" if z < 0 else "north"
                            w.put(x, fy + 4, z + (1 if z < 0 else -1), f"amendments:wall_lantern[facing={face},attachment=block]")
                    else:
                        # Stone balustrade wall along open inner rim ONLY
                        w.put(x, fy + 1, z, "minecraft:stone_brick_wall")
                        # Overhead pointed Gothic arch spandrel along gallery opening!
                        w.put(x, fy + 7, z, CUT_LIME)
                        if (abs(x) == 14 and abs(z) in (13, 11, 7, 5, 1)) or (abs(z) == 14 and abs(x) in (13, 11, 7, 5, 1)):
                            w.put(x, fy + 6, z, CUT_LIME_SLAB + "[type=top]")

        # Subtle glowing Hogwarts Gothic wall sconces on corner piers of every floor
        for sx in (-14, 14):
            for sz in (-14, 14):
                s_face = "west" if sx > 0 else "east"
                sconce_blk = (
                    f"hogwarts_core:hogwarts_wall_sconce[facing={s_face}]"
                    if fy == 64
                    else f"supplementaries:sconce_wall[lit=true,facing={s_face}]"
                )
                w.put(sx + (-1 if sx > 0 else 1), fy + 5, sz, sconce_blk)

    # Ground Floor arcade piers supporting Floor 1 gallery (Y 65..71) — aligned cleanly with ±14, ±12, ±6, 0!
    for x in (-14, 14):
        for z in (-14, -12, -6, 0, 6, 12, 14):
            for dy in range(1, 8):
                w.put(x, 64 + dy, z, LIME_CARVED if dy in (1, 7) else "decorative_blocks:stone_pillar")
            if abs(z) in (0, 6, 12):
                face = "east" if x < 0 else "west"
                w.put(x + (1 if x < 0 else -1), 68, z, f"hogwarts_core:hogwarts_wall_sconce[facing={face}]")
    for z in (-14, 14):
        for x in (-12, -6, 6, 12):
            for dy in range(1, 8):
                w.put(x, 64 + dy, z, LIME_CARVED if dy in (1, 7) else "decorative_blocks:stone_pillar")
            if abs(x) == 6:
                face = "south" if z < 0 else "north"
                w.put(x, 68, z + (1 if z < 0 else -1), f"hogwarts_core:hogwarts_wall_sconce[facing={face}]")
    # Tall golden Gothic candelabras illuminating the Tower Foyer & arrival aisle!
    for cx, cz in ((-6, -9), (6, -9), (-6, -3), (6, -3), (-9, 0), (9, 0), (-9, 8), (9, 8)):
        w.put(cx, 65, cz, "hogwarts_core:gothic_candelabra")
        w.clear(cx, 66, cz, cx, 66, cz)
    # Warm ambient ceiling-bounce light pools in Foyer (Y=69 diamond lattice -> guaranteed min BlockLight >= 9, outside stairs!)
    for lx in range(-12, 13, 2):
        for lz in range(-12, 13, 2):
            if (lx + lz) % 4 == 0 and w.get(lx, 69, lz) == "minecraft:air":
                w.put(lx, 69, lz, "minecraft:light[level=15]")
    for lx, lz in ((-14, 0), (14, 0), (0, -14), (0, 14), (-10, -13), (-2, -13), (2, -13)):
        if w.get(lx, 69, lz) == "minecraft:air":
            w.put(lx, 69, lz, "minecraft:light[level=15]")

    # Clean, Bright, 100% Flat Coffered Hogwarts Limestone Ceiling (Y=135..137 — above Floor 7 windows Y=122..134!)
    w.clear(IN_MIN, 130, IN_MIN, IN_MAX, 141, IN_MAX)
    # 1) Carved perimeter cornice at Y=135 (facing inward) & shallow 1-block coffer ribs (NOT crossing (0,135,0)!)
    for u in range(IN_MIN, IN_MAX + 1):
        w.put(IN_MIN, 135, u, f"{CUT_LIME_STAIR}[facing=west,half=top]")
        w.put(IN_MAX, 135, u, f"{CUT_LIME_STAIR}[facing=east,half=top]")
        if u not in (IN_MIN, IN_MAX):
            w.put(u, 135, IN_MIN, f"{CUT_LIME_STAIR}[facing=north,half=top]")
            w.put(u, 135, IN_MAX, f"{CUT_LIME_STAIR}[facing=south,half=top]")
    for x in range(IN_MIN + 1, IN_MAX):
        for z in range(IN_MIN + 1, IN_MAX):
            if x in (-12, -6, 6, 12) or z in (-12, -6, 6, 12):
                w.put(x, 135, z, f"{CUT_LIME_SLAB}[type=top]")
    # 2) 100% Flat continuous bright limestone ceiling deck at Y=136 + solid deepslate roof seal at Y=137!
    for x in range(IN_MIN, IN_MAX + 1):
        for z in range(IN_MIN, IN_MAX + 1):
            on_rib = (x in (-12, -6, 6, 12)) or (z in (-12, -6, 6, 12))
            on_rim = (max(abs(x), abs(z)) == 17)
            in_medallion = (abs(x) <= 1 and abs(z) <= 1)
            w.put(x, 136, z, LIME_CARVED if (on_rib or on_rim or in_medallion) else CUT_LIME)
            w.put(x, 137, z, "minecraft:deepslate_tiles")
    # Sculpted central gold rosette directly anchoring the Grand Chandelier chain!
    w.put(0, 136, 0, "minecraft:gold_block")
    # 3) Warm upper-ceiling illumination at Y=134 (above floating candles Y<=132 & chandelier Y=130)
    for lx in (-15, -9, -3, 3, 9, 15):
        for lz in (-15, -9, -3, 3, 9, 15):
            if w.get(lx, 134, lz) == "minecraft:air":
                w.put(lx, 134, lz, "minecraft:light[level=15]")
    # Monumental Custom 3D Gothic Chandelier (5 blocks open air Y=131..135; seamless chain seats flush into (0,136,0)!)
    w.put(0, 130, 0, "hogwarts_core:hogwarts_chandelier[grand=true]")


# ============================================================================
# 4. GRAND CEREMONIAL ENTRANCE STAIRCASE (FLOOR 0 -> FLOOR 1) + BOOK-1 TRICK STEP!
# ============================================================================

def build_ceremonial_ground_stair(w: WorldBuilder) -> None:
    """Monumental 7-wide marble & scarlet-carpet staircase rising South from Y=64 to Y=72.
    Includes the Book-1 Trick Vanishing Step on Step 5 (Z=+9, Y=69)!
    """
    # Clear floor-1 gallery opening where the ceremonial stair arrives (X=-3..+3, Z=14)
    for x in range(-3, 4):
        w.clear(x, 73, 14, x, 79, 14)

    for step in range(8):  # step 0..7 -> Z=6..13, Y=65..72
        z = 6 + step
        y = 65 + step
        for x in range(-4, 5):
            # Solid carved masonry under-support
            for yy in range(65, y):
                w.put(x, yy, z, LIME if abs(x) == 4 else "minecraft:stone_bricks")
            if abs(x) == 4:
                # Monumental carved limestone balustrades flanking the stair
                w.put(x, y, z, LIME_CARVED if step in (0, 7) else LIME)
                w.put(x, y + 1, z, "minecraft:stone_brick_wall")
                if step in (0, 4, 7):
                    w.put(x, y + 1, z, LIME_CARVED)
                    w.put(x, y + 2, z, "supplementaries:candle_holder[lit=true,face=floor,candles=3,facing=north]")
            elif abs(x) == 3:
                w.put(x, y, z, f"{CUT_LIME_STAIR}[facing=south,half=bottom]")
            else:
                # Center 5 treads: scarlet carpeted limestone stairs — with Book-1 TRICK STEP on step 4 (Y=69)!
                stair_blk = TRICK_STAIR if step == 4 else CARPET_STAIR
                w.put(x, y, z, f"{stair_blk}[facing=south,half=bottom]")

    # Grand flanking limestone plinths at foot of stairs (Z=5, X=±4) with glowing Hogwarts braziers!
    for sx in (-4, 4):
        w.put(sx, 65, 5, LIME_CARVED)
        w.put(sx, 66, 5, LIME)
        w.put(sx, 67, 5, "hogwarts_core:courtyard_brazier")


# ============================================================================
# 5. SIX REAL CREATE MOVING STAIRCASES (MECHANICAL BEARING + SEQUENCED GEARSHIFT)
# ============================================================================

# Helper to rotate local (dx, dz) around Y axis
def _rot_dir(dx: int, dz: int, facing: str) -> tuple[int, int]:
    """Map canonical +X (east) staircase coords (dx, dz) into target cardinal direction."""
    if facing == "east":
        return (dx, dz)
    if facing == "south":
        return (-dz, dx)
    if facing == "west":
        return (-dx, -dz)
    if facing == "north":
        return (dz, -dx)
    raise ValueError(facing)


CW_NEXT = {"east": "south", "south": "west", "west": "north", "north": "east"}


def _build_create_moving_staircase(
    w: WorldBuilder,
    idx: int,
    px: int,
    y0: int,
    pz: int,
    dir_a: str,
    interval_ticks: int,
    initial_timer: int,
    bridge_a_to_next_pivot: bool,
) -> tuple[tuple[int, int, int, int, int, int], tuple[int, int]]:
    """Build one complete Create Mechanical Bearing moving staircase from y0 to y0+8.

    Position A: heads along dir_a (e.g. 'east').
    Position B: rotates 90° CLOCKWISE to dir_b = CW_NEXT[dir_a] (e.g. 'south').
    Both positions dock 100% FLUSH against fixed arched stone balconies on Floor y0+8!
    Returns bounding sweep cylinder (px, pz, y0, y0+10) for floating-candle exclusion.
    """
    dir_b = CW_NEXT[dir_a]
    y1 = y0 + 8

    # ---- A. Fixed approach bridges from nearest corner gallery at floor y0 ----
    # Connect pivot pad edges (±1 from pivot) cleanly to the ±14 corner galleries with
    # 3-wide carpeted walkways (strictly inside ±1) and balustrades stopping at |d|>=3
    # so neither Position A nor Position B rotating staircase EVER clips a corner post!
    sx = -1 if px < 0 else 1
    sz = -1 if pz < 0 else 1

    # Approach along X toward x = sx * 14 (dx from sx*2 to sx*4, dz in -1..+1)
    x_start, x_end = (px + sx * 2, sx * 13)
    for x in range(min(x_start, x_end), max(x_start, x_end) + 1):
        for dz in (-1, 0, 1):
            z = pz + dz
            w.put(x, y0, z, CUT_LIME)
            w.put(x, y0 + 1, z, "minecraft:red_carpet")
        if abs(x - px) >= 3:
            # Atrium-facing balustrade ONLY (keep outer corner open for full 3x3 plaza deck!)
            z = pz - sz * 2
            w.put(x, y0, z, CUT_LIME)
            w.put(x, y0 + 1, z, "minecraft:stone_brick_wall")
        # Clear gallery railing where approach enters gallery at x = sx * 14!
        for dz in (-1, 0, 1):
            w.clear(sx * 14, y0 + 1, pz + dz, sx * 14, y0 + 4, pz + dz)
            w.put(sx * 14, y0 + 1, pz + dz, "minecraft:red_carpet")

    # Approach along Z toward z = sz * 14 (dz from sz*2 to sz*4, dx in -1..+1)
    z_start, z_end = (pz + sz * 2, sz * 13)
    for z in range(min(z_start, z_end), max(z_start, z_end) + 1):
        for dx in (-1, 0, 1):
            x = px + dx
            w.put(x, y0, z, CUT_LIME)
            w.put(x, y0 + 1, z, "minecraft:red_carpet")
        if abs(z - pz) >= 3:
            # Atrium-facing balustrade ONLY (keep outer corner open for full 3x3 plaza deck!)
            x = px - sx * 2
            w.put(x, y0, z, CUT_LIME)
            w.put(x, y0 + 1, z, "minecraft:stone_brick_wall")
        # Clear gallery railing where approach enters gallery at z = sz * 14!
        for dx in (-1, 0, 1):
            w.clear(px + dx, y0 + 1, sz * 14, px + dx, y0 + 4, sz * 14)
            w.put(px + dx, y0 + 1, sz * 14, "minecraft:red_carpet")

    # Fill the entire 3x3 outer corner landing plaza cleanly (ZERO floor holes beside pivot!)
    cx0, cx1 = min(px + sx * 2, sx * 13), max(px + sx * 2, sx * 13)
    cz0, cz1 = min(pz + sz * 2, sz * 13), max(pz + sz * 2, sz * 13)
    for x in range(cx0, cx1 + 1):
        for z in range(cz0, cz1 + 1):
            w.put(x, y0, z, CUT_LIME)
            w.put(x, y0 + 1, z, "minecraft:red_carpet")
            w.clear(x, y0 + 2, z, x, y0 + 4, z)

    # Mount ADDRESSED Brass Stair Switch medallions (direct O(1) BlockEntity pointer to StairController!)
    # Placed at LOWER pier AND BOTH UPPER balcony entrance piers so players can call the stairs from ANY landing!
    ctrl_x, ctrl_y, ctrl_z = px + sx, y0 - 2, pz
    sw_nbt = {"TargetX": Int(ctrl_x), "TargetY": Int(ctrl_y), "TargetZ": Int(ctrl_z)}
    sw_face = "west" if sx < 0 else "east"
    w.put_be(sx * 15, y0 + 2, sz * 12, f"hogwarts_core:brass_stair_switch[facing={sw_face}]", "hogwarts_core:brass_stair_switch", sw_nbt)
    # Upper balcony switches (both Position A & Position B entrances at Y = y1 + 2, mounted solidly on the ±6/±12 stone piers!)
    for bdir in (dir_a, dir_b):
        rx, rz = _rot_dir(23, 3, bdir)
        ux, uz = px + rx, pz + rz
        # Mount flush on the adjacent ±12 gallery pier facing into the gallery walkway!
        if abs(ux) == 14:
            u_face = "west" if ux < 0 else "east"
            w.put_be(ux + (-1 if ux < 0 else 1), y1 + 2, uz, f"hogwarts_core:brass_stair_switch[facing={u_face}]", "hogwarts_core:brass_stair_switch", sw_nbt)
        elif abs(uz) == 14:
            u_face = "north" if uz < 0 else "south"
            w.put_be(ux, y1 + 2, uz + (-1 if uz < 0 else 1), f"hogwarts_core:brass_stair_switch[facing={u_face}]", "hogwarts_core:brass_stair_switch", sw_nbt)

    # ---- B. Hidden Create Machinery inside sculpted Gothic stone corbel bracket under pivot ----
    # Bracket spans y0-4 .. y0-1 (tapered architectural corbel so it looks medieval from below!)
    for ox in (-1, 0, 1):
        for oz in (-1, 0, 1):
            w.put(px + ox, y0 - 1, pz + oz, LIME_CARVED)
            w.put(px + ox, y0 - 2, pz + oz, LIME)
            w.put(px + ox, y0 - 3, pz + oz, CUT_LIME)
    w.put(px, y0 - 4, pz, LIME_CARVED)
    for ox, oz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        w.put(px + ox, y0 - 4, pz + oz, CUT_LIME_SLAB + "[type=top]")

    # 1) Create Mechanical Bearing at (px, y0 - 1, pz), facing=up!
    w.put_be(
        px, y0 - 1, pz,
        "create:mechanical_bearing[facing=up]",
        "create:mechanical_bearing",
        {
            "Running": Byte(0),
            "Angle": Float(0.0),
            "ScrollValue": Int(2),  # RotationMode.ROTATE_NEVER_PLACE (ZERO disassembly / ZERO vanish flicker on dock!)
        },
    )

    # 2) Create Sequenced Gearshift at (px, y0 - 2, pz), vertical=true, axis=x (vertical Y shaft!)
    #    Instructions:
    #      0: TURN_ANGLE 90 BACK     -> rotates -90 deg (CLOCKWISE_90: dir_a -> dir_b!)
    #      1: AWAIT                  -> stops & disassembles bearing into SOLID blocks at Position B!
    #      2: TURN_ANGLE 90 FORWARD  -> rotates +90 deg (COUNTERCLOCKWISE_90: dir_b -> dir_a!)
    #      3: END                    -> stops & disassembles bearing into SOLID blocks at Position A!
    instructions = List[Compound]([
        Compound({"Type": String("TURN_ANGLE"), "Modifier": String("BACK"), "Value": Int(90)}),
        Compound({"Type": String("AWAIT"), "Modifier": String("FORWARD"), "Value": Int(0)}),
        Compound({"Type": String("TURN_ANGLE"), "Modifier": String("FORWARD"), "Value": Int(90)}),
        Compound({"Type": String("END"), "Modifier": String("FORWARD"), "Value": Int(0)}),
    ])
    w.put_be(
        px, y0 - 2, pz,
        "create:sequenced_gearshift[axis=x,vertical=true,state=0]",
        "create:sequenced_gearshift",
        {
            "InstructionIndex": Int(-1),
            "InstructionDuration": Int(-1),
            "InstructionProgress": Float(0.0),
            "Timer": Int(0),
            "PrevPowered": Byte(0),
            "Instructions": instructions,
        },
    )

    # 3) Create Creative Motor at (px, y0 - 3, pz), facing=up, majestic smooth 4 RPM (4.0s per 90 deg turn!)
    w.put_be(
        px, y0 - 3, pz,
        "create:creative_motor[facing=up]",
        "create:motor",
        {
            "ScrollValue": Int(4),
        },
    )

    # 4) Our custom Hogwarts StairController directly adjacent at (px + sx, y0 - 2, pz)!
    w.put_be(
        px + sx, y0 - 2, pz,
        "hogwarts_core:stair_controller[powered=false]",
        "hogwarts_core:stair_controller",
        {
            "Interval": Int(interval_ticks),
            "Timer": Int(initial_timer),
            "TurnDuration": Int(80),
            "WarnTicks": Int(0),
            "PulseTicks": Int(0),
            "LockTicks": Int(0),
            "Cooldown": Int(0),
            "PivotDx": Int(-sx),
            "PivotDy": Int(2),
            "PivotDz": Int(0),
            "DirA": String(dir_a),
            "DirB": String(dir_b),
        },
    )

    # ---- C. The MOVING Staircase Contraption (Position A = dir_a, strictly glued!) ----
    # Clear air above the pivot & staircase sweep envelope first so nothing blocks rotation!
    moving_coords = []

    # 1) 3x3 Pivot Deck at y0: dx in -1..+1, dz in -1..+1
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            wx, wz = px + dx, pz + dz
            spec = "minecraft:red_wool" if (dx == 0 and dz == 0) else CUT_LIME
            w.put(wx, y0, wz, spec)
            moving_coords.append((wx, y0, wz))
    # Glue 3x3 pivot deck
    w.add_super_glue(px - 1, y0, pz - 1, px + 1, y0, pz + 1)

    # 2) 8 Rising Steps along dir_a: local dx = 2..9, dz = -2..+2, y = y0+1 .. y0+8
    #    First connect step 0 (dx=2) to pivot deck (dx=1, y=y0) via overlapping glue box!
    step_boxes = []
    for i in range(8):
        dx = 2 + i
        sy = y0 + 1 + i
        for dz in (-2, -1, 0, 1, 2):
            rx, rz = _rot_dir(dx, dz, dir_a)
            wx, wz = px + rx, pz + rz
            if abs(dz) == 2:
                # Sculpted stone balustrade cheek + wall railing
                w.put(wx, sy - 1, wz, LIME)
                w.put(wx, sy, wz, LIME_CARVED if i in (0, 7) else LIME)
                w.put(wx, sy + 1, wz, "minecraft:stone_brick_wall")
                moving_coords.extend([(wx, sy - 1, wz), (wx, sy, wz), (wx, sy + 1, wz)])
                if i in (0, 7):
                    w.put(wx, sy + 2, wz, "minecraft:lantern[hanging=false]")
                    moving_coords.append((wx, sy + 2, wz))
            else:
                # Royal crimson carpeted Hogwarts limestone stair + solid stone soffit under it
                w.put(wx, sy - 1, wz, LIME)
                w.put(wx, sy, wz, f"{CARPET_STAIR}[facing={dir_a},half=bottom]")
                moving_coords.extend([(wx, sy - 1, wz), (wx, sy, wz)])
        # Per-step SuperGlue AABB (never touching ±2 at dx=1 so fixed approaches are 100% untouched!)
        y_hi = sy + 2 if i in (0, 7) else sy + 1
        if i == 0:
            # Narrow center bridge glue linking pivot pad (dx=1, dz=-1..+1) -> step 0 (dx=2, dz=-1..+1)
            c1x, c1z = _rot_dir(1, -1, dir_a)
            c2x, c2z = _rot_dir(2, 1, dir_a)
            step_boxes.append((px + c1x, y0, pz + c1z, px + c2x, sy, pz + c2z))
            # Full width glue strictly on step 0 itself (dx=2, dz=-2..+2)
            p1x, p1z = _rot_dir(2, -2, dir_a)
            p2x, p2z = _rot_dir(2, 2, dir_a)
            step_boxes.append((px + p1x, sy - 1, pz + p1z, px + p2x, y_hi, pz + p2z))
        else:
            p1x, p1z = _rot_dir(dx - 1, -2, dir_a)
            p2x, p2z = _rot_dir(dx, 2, dir_a)
            step_boxes.append((px + p1x, sy - 1, pz + p1z, px + p2x, y_hi, pz + p2z))

    for bx0, by0, bz0, bx1, by1, bz1 in step_boxes:
        w.add_super_glue(bx0, by0, bz0, bx1, by1, bz1)

    # ---- D. Fixed Upper Docking Balconies on Floor y1 = y0 + 8 (for BOTH Position A & Position B!) ----
    # Both Position A (dir_a) and Position B (dir_b = 90 deg CW) dock flush at dx=10 and run
    # straight to the outer gallery edge (dx=22, coordinate ±13).
    # - Candle plinths shifted to dx=11 (clear of 14.7 deg mid-swing!)
    # - Automatic Magical Safety Gates installed at dx=10 (open=true at docked A, open=false at undocked B!)
    for bdir in (dir_a, dir_b):
        is_docked_init = (bdir == dir_a)
        gate_open = "true" if is_docked_init else "false"
        for dx in range(10, 23):
            for dz in (-2, -1, 0, 1, 2):
                rx, rz = _rot_dir(dx, dz, bdir)
                wx, wz = px + rx, pz + rz
                if abs(wx) >= 14 or abs(wz) >= 14:
                    continue
                w.put(wx, y1, wz, CUT_LIME)
                if abs(dz) == 2:
                    if dx == 10:
                        # Keep dx=10 cheek strictly clean stone railing (no protruding plinth at 14.7 deg swing!)
                        w.put(wx, y1 + 1, wz, "minecraft:stone_brick_wall")
                    elif dx == 11:
                        w.put(wx, y1 + 1, wz, LIME_CARVED)
                        w.put(wx, y1 + 2, wz, "supplementaries:candle_holder[lit=true,face=floor,candles=2,facing=north]")
                    else:
                        w.put(wx, y1 + 1, wz, "minecraft:stone_brick_wall")
                else:
                    if dx == 10:
                        # Auto-closing Magical Safety Barrier at upper balcony drop-off!
                        w.put(wx, y1 + 1, wz, f"hogwarts_core:stair_safety_gate[facing={bdir},open={gate_open}]")
                    else:
                        w.put(wx, y1 + 1, wz, "minecraft:red_carpet")
        # Clear gallery railing cleanly where balcony enters outer gallery!
        for dz in (-1, 0, 1):
            rx, rz = _rot_dir(23, dz, bdir)
            gx, gz = px + rx, pz + rz
            w.clear(gx, y1 + 1, gz, gx, y1 + 4, gz)
            w.put(gx, y1 + 1, gz, "minecraft:red_carpet")

    # Compute exact moving cells in Position A (0 deg) and Position B (90 deg CW) for collision verification!
    pos_a_cells = set(moving_coords)
    pos_b_cells = set()
    for (mx, my, mz) in moving_coords:
        rx, rz = mx - px, mz - pz
        # 90 deg CW around Y: (rx, rz) -> (-rz, rx)
        pos_b_cells.add((px - rz, my, pz + rx))

    return (px - 10, y0 - 4, pz - 10, px + 10, y1 + 3, pz + 10), (pos_a_cells, pos_b_cells)


def build_all_moving_staircases(w: WorldBuilder) -> tuple[list[tuple[int, int, int, int, int, int]], list[tuple[set, set]]]:
    """Install all 6 staggered Create moving staircases from Floor 1 (Y=72) to Floor 7 (Y=120).

    Alternating diagonal corners (NW -> SE -> NW -> SE -> NW -> SE) guarantee a massive
    7-block clearance buffer between EVERY rotating staircase and ALL balconies/approaches!
    """
    configs = [
        # (idx, px, y0, pz, dir_a, interval_ticks, initial_timer, bridge_a_to_next_pivot)
        (1, -9,  72, -9, "east",  480,  70, False),  # Floor 1->2 (NW): EAST <-> SOUTH
        (2,  9,  80,  9, "west",  540, 160, False),  # Floor 2->3 (SE): WEST <-> NORTH
        (3, -9,  88, -9, "east",  600, 250, False),  # Floor 3->4 (NW): EAST <-> SOUTH
        (4,  9,  96,  9, "west",  660, 340, False),  # Floor 4->5 (SE): WEST <-> NORTH
        (5, -9, 104, -9, "east",  700, 420, False),  # Floor 5->6 (NW): EAST <-> SOUTH
        (6,  9, 112,  9, "west",  560, 190, False),  # Floor 6->7 (SE): WEST (Fat Lady / Gryffindor!) <-> NORTH
    ]
    sweep_boxes = []
    stair_envelopes = []
    for cfg in configs:
        box, env = _build_create_moving_staircase(w, *cfg)
        sweep_boxes.append(box)
        stair_envelopes.append(env)
    return sweep_boxes, stair_envelopes


def verify_zero_stair_collisions(w: WorldBuilder, stair_envelopes: list[tuple[set, set]]) -> None:
    """Strictly verify mathematically that NO rotating staircase at 90 deg CW overlaps ANY fixed block!"""
    all_pos_a = set()
    for pos_a, _ in stair_envelopes:
        all_pos_a.update(pos_a)
    fixed_blocks = set(w.blocks.keys()) - all_pos_a
    collisions = []
    for i, (pos_a, pos_b) in enumerate(stair_envelopes, 1):
        hits = pos_b & fixed_blocks
        if hits:
            collisions.append((i, len(hits), sorted(hits)[:6]))
    if collisions:
        raise RuntimeError(f"MOVING STAIRCASE COLLISION DETECTED: {collisions}")
    print("  [OK] Mathematical collision check: 0 overlapping blocks across all 6 staircases (0 deg & 90 deg)!")


# ============================================================================
# 6. CANONICAL FLOOR LANDMARKS, FAT LADY DOOR, FURNITURE, ARMOR & FLOATING CANDLES
# ============================================================================

def build_foyer_and_floor_landmarks(w: WorldBuilder, sweep_boxes: list[tuple[int, int, int, int, int, int]]) -> None:
    # ---- Ground Floor (Y=64): 4 House Crest Flags flanking the North Entrance ----
    # (Canonical set of 4 House Point Hourglasses lives in the Entrance Hall, see great_hall.py!)
    entrance_flags = [
        (-8, "supplementaries:flag_red"),
        (-6, "supplementaries:flag_yellow"),
        (6,  "supplementaries:flag_blue"),
        (8,  "supplementaries:flag_green"),
    ]
    for hx, flag in entrance_flags:
        w.put(hx, 67, -17, "minecraft:dark_oak_fence")
        w.put(hx, 68, -17, f"{flag}[facing=south]")

    # ---- Ground Floor West Alcove: Grandfather Clock, Owl Cage & Scholar's Study Nook ----
    # Antique Grandfather Clock at (-16, 65..69, -4)
    w.put(-16, 65, -4, "minecraft:dark_oak_planks")
    w.put(-16, 66, -4, "minecraft:dark_oak_log[axis=y]")
    w.put(-16, 67, -4, "supplementaries:clock_block[facing=east,two_faced=false]")
    w.put(-16, 68, -4, "minecraft:dark_oak_slab[type=bottom]")
    w.put(-16, 66, -5, "minecraft:dark_oak_trapdoor[facing=north,half=bottom,open=true]")
    # Owl cage & study desk (-16, 65, 2..6)
    w.put(-16, 65, 1, LIME_CARVED)
    w.put(-16, 66, 1, "supplementaries:cage")
    w.put(-15, 65, 4, "another_furniture:dark_oak_table")
    w.put(-15, 65, 5, "another_furniture:dark_oak_table")
    w.put(-15, 66, 4, "supplementaries:globe_sepia[facing=east]")
    w.put(-15, 66, 5, "supplementaries:book_pile")
    w.put(-14, 65, 4, "another_furniture:dark_oak_chair[facing=west,tucked=false,variant=1]")
    w.put(-16, 65, 4, "minecraft:bookshelf")
    w.put(-16, 66, 4, "minecraft:bookshelf")
    w.put(-16, 65, 5, "minecraft:bookshelf")
    w.put(-16, 66, 5, "minecraft:bookshelf")
    w.put(-16, 67, 4, "beautify:lamp_candelabra[on=true,facing=east,hanging=false]")

    # ---- Ground Floor East Alcove: Roaring Gothic Fireplace & Cozy Velvet Reading Lounge ----
    for z in (-5, -4, -3):
        w.put(17, 65, z, LIME_CARVED)
        w.put(17, 66, z, "minecraft:stone_bricks")
        w.put(17, 67, z, LIME_CARVED)
        # Top-half mantelpiece slab so the candelabra at (16, 68, -4) rests 100% flush with zero floating gap!
        w.put(16, 67, z, CUT_LIME_SLAB + "[type=top]")
    w.put(16, 65, -5, LIME_CARVED)
    w.put(16, 66, -5, "decorative_blocks:stone_pillar")
    w.put(16, 65, -3, LIME_CARVED)
    w.put(16, 66, -3, "decorative_blocks:stone_pillar")
    w.put(16, 65, -4, "minecraft:campfire[lit=true,facing=west]")
    w.put(16, 68, -4, "supplementaries:candle_holder[lit=true,face=floor,candles=3,facing=west]")
    w.put(13, 65, -5, "another_furniture:red_sofa[facing=east,type=left]")
    w.put(13, 65, -4, "another_furniture:red_sofa[facing=east,type=middle]")
    w.put(13, 65, -3, "another_furniture:red_sofa[facing=east,type=right]")
    w.put(15, 65, 4, "another_furniture:dark_oak_table")
    w.put(15, 66, 4, "supplementaries:goblet")
    w.put(16, 65, 4, "beautify:bookstack")

    # ---- Medieval Suits of Armor Sentinels (recessed into carved wall alcoves on upper floors!) ----
    # Ground foyer knights spaced generously wide (±7.5) so the grand foyer stays wide open!
    foyer_knights = [
        (-7.5, 65.0, -11.5, 315.0, "iron", "minecraft:iron_sword"),
        (7.5,  65.0, -11.5, 45.0,  "iron", "minecraft:iron_sword"),
        (-7.5, 65.0,  4.5,  215.0, "golden", "minecraft:golden_sword"),
        (7.5,  65.0,  4.5,  145.0, "golden", "minecraft:golden_sword"),
    ]
    for ax, ay, az, yaw, mat, weap in foyer_knights:
        w.add_knight_armor_stand(ax, ay, az, yaw, material=mat, weapon=weap, shield=True)

    # Upper-floor knights will be placed AFTER floor landmarks (so no passage wall ever overwrites an alcove!)

    # ---- Floor 3 (Y=88): Third-Floor Forbidden Corridor Gate (East) & Trophy Alcove (West) ----
    # East ominous iron-barred Gothic arch — STRICTLY SEALED on Z=±2, Y=93, and outer wall X=20 (0 cliff holes!)
    for y in range(89, 94):
        for z in (-2, -1, 0, 1, 2):
            if abs(z) == 2 or y == 93:
                # Solid Gothic stone jambs & top arch lintel connecting cleanly under the Y=94 window!
                w.put(18, y, z, LIME_CARVED if (abs(z) == 2 or y == 93) else LIME)
                w.put(19, y, z, LIME)
                w.put(20, y, z, masonry(20, y, z))
            else:
                # Recessed iron-barred ominous sealed doorway (solid dark stone backing at X=19..20!)
                w.put(18, y, z, "decorative_blocks:bar_panel[facing=west,half=bottom,open=true]")
                w.put(19, y, z, "minecraft:deepslate_bricks")
                w.put(20, y, z, masonry(20, y, z))
    # Strict verification: ZERO open cliff holes in East outer wall around Forbidden Corridor Gate!
    for y in range(89, 94):
        for z in (-2, -1, 0, 1, 2):
            if w.get(20, y, z) == "minecraft:air" or w.get(19, y, z) == "minecraft:air":
                raise RuntimeError(f"Floor 3 Forbidden Corridor cliff hole at {(19, y, z)}")
    w.put(17, 89, -3, LIME_CARVED)
    w.put(17, 90, -3, "decorative_blocks:brazier[lit=true]")
    w.put(17, 89, 3, LIME_CARVED)
    w.put(17, 90, 3, "decorative_blocks:brazier[lit=true]")
    # West Trophy Alcove pedestals & goblets
    for z in (-4, 0, 4):
        w.put(-17, 89, z, "supplementaries:pedestal")
        w.put(-17, 90, z, "supplementaries:goblet")

    # ---- Floor 4 (Y=96): Study & Reading Galleries ----
    for z in (-6, 6):
        w.put(-17, 97, z, "another_furniture:dark_oak_bench")
        w.put(17, 97, z, "another_furniture:dark_oak_table")
        w.put(17, 98, z, "supplementaries:book_pile")
    w.put(0, 97, -17, "another_furniture:dark_oak_table")
    w.put(0, 98, -17, "supplementaries:globe[facing=south]")

    # ---- Floor 5 (Y=104): Prefects' Gallery ----
    for x in (-4, 4):
        w.put(x, 105, 17, "another_furniture:red_sofa[facing=north,type=single]")
        # Solid carved dark-oak console table directly beneath each candelabra (zero floating lamps!)
        w.put(x, 105, -17, "another_furniture:dark_oak_table[facing=south,leg_1=true,leg_2=true,leg_3=true,leg_4=true]")
        w.put(x, 106, -17, "beautify:lamp_candelabra[on=true,facing=south,hanging=false]")

    # ---- Floor 6 (Y=112): Headmaster's Office Gargoyle Alcove (West) ----
    w.put(-17, 113, 0, LIME_CARVED)
    w.put(-17, 114, 0, "supplementaries:statue[facing=east]")
    for z in (-2, 2):
        w.put(-17, 113, z, LIME_CARVED)
        w.put(-17, 114, z, "decorative_blocks:brazier[lit=true]")

    # ---- Floor 7 (Y=120): INTERACTIVE FAT LADY PORTRAIT DOOR -> GRYFFINDOR TOWER (West)! ----
    # Carve a cozy crimson-and-gold Gryffindor entry passage inside West wall X=-18..-25, Z=-2..+2, Y=121..125
    for x in range(-25, -17):
        for z in range(-3, 4):
            for y in range(120, 127):
                is_shell = (x == -25 or abs(z) == 3 or y in (120, 126))
                if is_shell:
                    w.put(x, y, z, LIME if y != 120 else "minecraft:dark_oak_planks")
                else:
                    w.clear(x, y, z, x, y, z)
    # Crimson runner carpet & glowing sconces inside Gryffindor passage!
    for x in range(-24, -17):
        w.put(x, 121, 0, "minecraft:red_carpet")
        if x in (-23, -20):
            w.put(x, 123, -2, "supplementaries:sconce_wall[lit=true,facing=south]")
            w.put(x, 123, 2, "supplementaries:sconce_wall[lit=true,facing=north]")
    w.put(-24, 121, -2, "minecraft:gold_block")
    w.put(-24, 122, -2, "hogwarts_core:gryffindor_hourglass")
    w.put(-24, 121, 2, "minecraft:gold_block")
    w.put(-24, 122, 2, "supplementaries:candle_holder[lit=true,face=floor,candles=4,facing=east]")

    # Place ONE GIGANTIC SEAMLESS 3x4 animated Fat Lady Portrait Door across X = -18, Z = -1..+1, Y = 121..124!
    # First hermetically seal the perimeter of X = -18 (Z = ±2 pilasters & Y = 125 arch lintel) so nobody
    # can ever squeeze past the sides or top of the Fat Lady without opening her portrait!
    for y in range(121, 126):
        for z in (-2, 2):
            w.put(-18, y, z, LIME_CARVED if y in (121, 124, 125) else LIME)
    for z in (-1, 0, 1):
        w.put(-18, 125, z, LIME_CARVED if z == 0 else CUT_LIME)

    # Viewer looking West at facing=east sees Z=+1 on their LEFT (part_u=0) and Z=-1 on their RIGHT (part_u=2);
    # part_v=0 is bottom (Y=121), part_v=3 is top (Y=124)!
    for v_idx, y in enumerate(range(121, 125)):
        for u_idx, z in enumerate((1, 0, -1)):
            w.put(-18, y, z, f"hogwarts_core:fat_lady_frame[facing=east,open=false,part_u={u_idx},part_v={v_idx}]")
    # Strict verification: ZERO air gaps anywhere around the 3x4 Fat Lady frame at X = -18!
    for y in range(121, 126):
        for z in range(-2, 3):
            if -1 <= z <= 1 and 121 <= y <= 124:
                continue
            if w.get(-18, y, z) == "minecraft:air":
                raise RuntimeError(f"Fat Lady wall gap detected at {(-18, y, z)}")

    # Frame the Fat Lady archway with warm wall lanterns & crimson banners (mounted solidly on X=-18 pilasters!)
    for z in (-2, 2):
        w.put(-17, 123, z, "amendments:wall_lantern[facing=east,attachment=block]")
        w.put(-17, 124, z, "minecraft:dark_oak_fence")
        w.put(-17, 125, z, "supplementaries:flag_red[facing=east]")

    # ---- Floor 7 East: Room of Requirement Tapestry Corridor ----
    for z in (-4, -2, 0, 2, 4):
        w.put(17, 123, z, "minecraft:dark_oak_fence")
        w.put(17, 124, z, "supplementaries:flag_blue[facing=west]" if z % 4 == 0 else "supplementaries:flag_purple[facing=west]")
    w.put(17, 121, 0, "another_furniture:dark_oak_bench")

    # ---- Upper-floor Knights Standing Proudly Before Carved Gothic Wall Niches (placed AFTER all passages!) ----
    # Each knight stands at the front threshold of its carved X = ±18 Gothic arch (x = -16.62 West / +17.62 East)
    # with arms tucked cleanly forward in Guard Parade Pose and 3 full blocks of lateral open air (Z = wz-1..wz+1)
    # so NEITHER sword NOR shield can ever clip into any wall, while leaving 2.4+ blocks of gallery walkway wide open!
    alcove_knights = [
        (18,  89, -5,  90.0,  "iron",   "minecraft:iron_sword"),    # Floor 3 Forbidden Corridor East
        (18,  89,  5,  90.0,  "iron",   "minecraft:iron_sword"),
        (-18, 113, -4, 270.0, "golden", "minecraft:golden_sword"),  # Floor 6 Headmaster's Gargoyle West
        (-18, 113,  4, 270.0, "golden", "minecraft:golden_sword"),
        (-18, 121, -4, 270.0, "golden", "minecraft:golden_sword"),  # Floor 7 Fat Lady Gryffindor West!
        (-18, 121,  4, 270.0, "golden", "minecraft:golden_sword"),
    ]
    for wx, wy, wz, yaw, mat, weap in alcove_knights:
        # Carved decorative Gothic arch niche directly behind the knight in X = ±18
        w.put(wx, wy - 1, wz, LIME_CARVED)
        w.clear(wx, wy, wz, wx, wy + 2, wz)
        w.put(wx, wy + 3, wz, CUT_LIME_SLAB + "[type=top]")

        # Standing position just in front of the X = ±18 wall face (entirely inside open X = ±17 air!)
        front_x = -17 if wx < 0 else 17
        stand_x = -16.62 if wx < 0 else 17.62

        # Strict assertion: recessed niche + standing column + both side cells (Z = wz ± 1) are 100% open air!
        for cy in (wy, wy + 1):
            if w.get(wx, cy, wz) != "minecraft:air":
                raise RuntimeError(f"Knight niche obstructed at {(wx, cy, wz)}: {w.get(wx, cy, wz)}")
            for dz in (-1, 0, 1):
                if w.get(front_x, cy, wz + dz) != "minecraft:air":
                    raise RuntimeError(f"Knight weapon/shield clearance obstructed at {(front_x, cy, wz + dz)}: {w.get(front_x, cy, wz + dz)}")
        w.add_knight_armor_stand(stand_x, float(wy), wz + 0.5, yaw, material=mat, weapon=weap, shield=True)

    # ---- ~155 FLOATING GLOWING HOGWARTS CANDLES (ZERO CHAINS, strictly clear of stairs, ceilings & walkways!) ----
    def _candle_spot_clean(cx: int, cy: int, cz: int) -> bool:
        if w.get(cx, cy, cz) != "minecraft:air":
            return False
        # Must have clear air immediately above (so animated bobbing flames NEVER touch ceiling stone!)
        if w.get(cx, cy + 1, cz) != "minecraft:air":
            return False
        # Must have at least 2 full air blocks below (so candles NEVER hover over carpets, heads, or railings!)
        if w.get(cx, cy - 1, cz) != "minecraft:air" or w.get(cx, cy - 2, cz) != "minecraft:air":
            return False
        return True

    rng = random.Random(99341)
    candles_placed = 0
    for y in range(69, 133, 3):
        attempts = 0
        want = 4 if y < 126 else 5
        got = 0
        while got < want and attempts < 60:
            attempts += 1
            cx = rng.randint(-12, 12)
            cz = rng.randint(-12, 12)
            if abs(cx) <= 3 and abs(cz) <= 3 and y >= 128:
                continue
            if not _candle_spot_clean(cx, y, cz):
                continue
            blocked = False
            if -5 <= cx <= 5 and 4 <= cz <= 14 and y <= 76:
                blocked = True
            for (bx0, by0, bz0, bx1, by1, bz1) in sweep_boxes:
                if bx0 - 1 <= cx <= bx1 + 1 and by0 <= y <= by1 and bz0 - 1 <= cz <= bz1 + 1:
                    blocked = True
                    break
            if blocked:
                continue
            w.put(cx, y, cz, CANDLE_FLOAT)
            got += 1
            candles_placed += 1

    # Warm floating candles high over the galleries (Y = fy + 5 so air above & 3+ blocks above floor!)
    for fy in FLOORS:
        cy = fy + 5
        for cx, cz in [(-15, -15), (15, -15), (-15, 15), (15, 15), (0, -15), (0, 15), (-15, 0), (15, 0)]:
            if _candle_spot_clean(cx, cy, cz):
                w.put(cx, cy, cz, CANDLE_FLOAT)
                candles_placed += 1

    print(f"  Placed {candles_placed} floating candles (0 chains!)")


# ============================================================================
# 7. 100+ ANIMATED MUSEUM-GRADE HOGWARTS PORTRAITS ACROSS ALL 8 LEVELS!
# ============================================================================

# (variant_id, width_blocks, height_blocks)
PORTRAIT_CATALOG = [
    ("hogwarts_core:founder_gryffindor", 2, 3),
    ("hogwarts_core:founder_slytherin", 2, 3),
    ("hogwarts_core:founder_ravenclaw", 2, 3),
    ("hogwarts_core:founder_hufflepuff", 2, 3),
    ("hogwarts_core:headmaster_albus", 2, 3),
    ("hogwarts_core:fawkes_phoenix", 2, 3),
    ("hogwarts_core:glowing_potions", 2, 3),
    ("hogwarts_core:candlelit_arch", 2, 3),
    ("hogwarts_core:sir_cadogan", 2, 2),
    ("hogwarts_core:grimoire_spells", 1, 2),
    ("hogwarts_core:candle_gallery", 1, 2),
    ("hogwarts_core:wizard_scholar_3", 2, 3),
    ("hogwarts_core:hogwarts_crest", 2, 2),
    ("hogwarts_core:golden_phoenix", 2, 3),
    ("hogwarts_core:alchemy_vials", 1, 2),
    ("hogwarts_core:witch_portrait_1", 1, 2),
    ("hogwarts_core:black_lake_boats", 2, 3),
    ("hogwarts_core:magical_orrery", 2, 2),
    ("hogwarts_core:phoenix_flame", 1, 2),
    ("hogwarts_core:witch_portrait_5", 2, 3),
    ("hogwarts_core:runes_tome", 2, 2),
    ("hogwarts_core:heraldic_shield", 2, 2),
    ("hogwarts_core:golden_snitch", 2, 2),
    ("hogwarts_core:medieval_noble_3", 1, 2),
    ("hogwarts_core:medieval_noble_4", 1, 2),
    ("hogwarts_core:hogwarts_castle_dusk", 4, 3),
    ("hogwarts_core:forbidden_forest_moon", 3, 2),
    ("hogwarts_core:quidditch_skies", 3, 2),
    ("hogwarts_core:astronomical_chart", 2, 2),
    ("hogwarts_core:ancient_library", 3, 2),
    ("hogwarts_core:moonlit_black_lake", 2, 3),
]


def _can_hang_painting(w: WorldBuilder, tx: int, ty: int, tz: int, facing: str, wb: int, hb: int) -> bool:
    """Exact Minecraft 1.20.1 HangingEntity.survives() verification so ZERO paintings pop off!"""
    # Facing normal (points into room) & CCW horizontal tangent
    normals = {"south": (0, 1), "west": (-1, 0), "north": (0, -1), "east": (1, 0)}
    ccw = {"south": (1, 0), "west": (0, 1), "north": (-1, 0), "east": (0, -1)}
    nx, nz = normals[facing]
    cx, cz = ccw[facing]

    # Exact block offsets occupied by painting of size (wb, hb) anchored at (tx, ty, tz)
    u_start = -((wb - 1) // 2)
    v_start = -((hb - 1) // 2)
    for du in range(u_start, u_start + wb):
        for dv in range(v_start, v_start + hb):
            ax = tx + du * cx
            ay = ty + dv
            az = tz + du * cz
            # Front cell MUST be air
            if w.get(ax, ay, az) != "minecraft:air":
                return False
            # Backing wall cell directly behind MUST be solid full block (not window/air/bar)
            back = w.get(ax - nx, ay, az - nz)
            if back in ("minecraft:air", "create:ornate_iron_window", "decorative_blocks:bar_panel") or "stained_glass" in back or "fat_lady_frame" in back:
                return False
    return True


# True visual motif group for each painting variant (prevents duplicate adjacent motifs!)
PORTRAIT_MOTIF = {
    "hogwarts_core:founder_gryffindor": "gryffindor",
    "hogwarts_core:founder_slytherin": "slytherin",
    "hogwarts_core:founder_ravenclaw": "ravenclaw",
    "hogwarts_core:founder_hufflepuff": "hufflepuff",
    "hogwarts_core:headmaster_albus": "dumbledore",
    "hogwarts_core:fawkes_phoenix": "phoenix",
    "hogwarts_core:glowing_potions": "potions",
    "hogwarts_core:candlelit_arch": "arch",
    "hogwarts_core:sir_cadogan": "cadogan",
    "hogwarts_core:grimoire_spells": "grimoire",
    "hogwarts_core:candle_gallery": "arch",
    "hogwarts_core:wizard_scholar_3": "dumbledore",
    "hogwarts_core:hogwarts_crest": "crest",
    "hogwarts_core:golden_phoenix": "phoenix",
    "hogwarts_core:alchemy_vials": "potions",
    "hogwarts_core:witch_portrait_1": "ravenclaw",
    "hogwarts_core:black_lake_boats": "lake",
    "hogwarts_core:magical_orrery": "orrery",
    "hogwarts_core:phoenix_flame": "phoenix",
    "hogwarts_core:witch_portrait_5": "hufflepuff",
    "hogwarts_core:runes_tome": "grimoire",
    "hogwarts_core:heraldic_shield": "crest",
    "hogwarts_core:golden_snitch": "snitch",
    "hogwarts_core:medieval_noble_3": "gryffindor",
    "hogwarts_core:medieval_noble_4": "slytherin",
    "hogwarts_core:hogwarts_castle_dusk": "castle",
    "hogwarts_core:forbidden_forest_moon": "patronus",
    "hogwarts_core:quidditch_skies": "snitch",
    "hogwarts_core:astronomical_chart": "orrery",
    "hogwarts_core:ancient_library": "grimoire",
    "hogwarts_core:moonlit_black_lake": "lake",
}


def hang_gallery_portraits(w: WorldBuilder) -> int:
    """Pack all 8 levels of the Grand Staircase Tower walls with curated living Hogwarts portraits!
    - Floor 1 prominently features the Hall of Founders (all 4 Founders on the 4 walls!)
    - Strictly prevents two paintings of the same visual motif from hanging next to each other!
    """
    placed_cells: set[tuple[int, int, int]] = set()
    ccw = {"south": (1, 0), "west": (0, 1), "north": (-1, 0), "east": (0, -1)}

    count = 0
    cat_idx = 0

    def _try_place(tx: int, ty: int, tz: int, facing: str, var: str, wb: int, hb: int) -> bool:
        if not _can_hang_painting(w, tx, ty, tz, facing, wb, hb):
            return False
        cx, cz = ccw[facing]
        u_start = -((wb - 1) // 2)
        v_start = -((hb - 1) // 2)
        cells = []
        for du in range(u_start, u_start + wb):
            for dv in range(v_start, v_start + hb):
                cpos = (tx + du * cx, ty + dv, tz + du * cz)
                if cpos in placed_cells:
                    return False
                cells.append(cpos)
        w.add_painting(tx, ty, tz, facing, var)
        placed_cells.update(cells)
        return True

    # Hand-placed Hall of Founders on Floor 1 (Y=75) — one Founder prominently on each wall!
    floor1_founders = [
        (-4, 75, -17, "south", "hogwarts_core:founder_gryffindor", 2, 3),
        (4,  75,  17, "north", "hogwarts_core:founder_slytherin", 2, 3),
        (-17, 75, -4, "east",  "hogwarts_core:founder_hufflepuff", 2, 3),
        (17,  75,  4, "west",  "hogwarts_core:founder_ravenclaw", 2, 3),
    ]
    used_motifs_by_floor: dict[int, set[str]] = {i: set() for i in range(len(FLOORS))}
    for tx, ty, tz, facing, var, wb, hb in floor1_founders:
        if _try_place(tx, ty, tz, facing, var, wb, hb):
            used_motifs_by_floor[1].add(PORTRAIT_MOTIF[var])
            count += 1

    wall_slots = [
        ("south", -17),
        ("north",  17),
        ("east",  -17),
        ("west",   17),
    ]

    for f_idx, fy in enumerate(FLOORS):
        for facing, fixed in wall_slots:
            last_motif_on_wall = None
            for u in range(-14, 15, 5):
                if facing == "east" and f_idx == 7 and -5 <= u <= 5:
                    continue
                if facing == "east" and f_idx == 6 and -5 <= u <= 5:
                    continue
                if facing == "west" and f_idx == 3 and -6 <= u <= 6:
                    continue

                if facing in ("south", "north"):
                    tx, ty, tz = u, fy + 3, fixed
                else:
                    tx, ty, tz = fixed, fy + 3, u

                # Prefer an unused motif on this floor first; never repeat the previous motif on the same wall!
                placed = False
                for pass_unique in (True, False):
                    if placed:
                        break
                    for step in range(len(PORTRAIT_CATALOG)):
                        var, wb, hb = PORTRAIT_CATALOG[(cat_idx * 5 + step) % len(PORTRAIT_CATALOG)]
                        motif = PORTRAIT_MOTIF[var]
                        if motif == last_motif_on_wall:
                            continue
                        if pass_unique and motif in used_motifs_by_floor[f_idx]:
                            continue
                        if _try_place(tx, ty, tz, facing, var, wb, hb):
                            used_motifs_by_floor[f_idx].add(motif)
                            last_motif_on_wall = motif
                            count += 1
                            cat_idx += 1
                            placed = True
                            break

    print(f"  Hung {count} curated animated Hogwarts portraits across all 8 floors (0 adjacent duplicate motifs)!")
    return count


# ============================================================================
# MAIN BUILD ENTRYPOINT
# ============================================================================

def build_world() -> dict:
    w = WorldBuilder(default_biome="minecraft:taiga")
    print("1/6 Building Scottish Highlands cliff & Black Lake...")
    build_cliff_and_lake(w)
    print("2/6 Building 7-story Gothic Grand Staircase Tower & turrets...")
    build_tower_exterior(w)
    print("3/6 Building interior atrium, 7 arched galleries & ribbed vault...")
    build_interior_shell_and_galleries(w)
    print("4/6 Building Grand Ceremonial Marble Staircase + Book-1 Trick Step...")
    build_ceremonial_ground_stair(w)
    print("5/6 Installing 6 Create Mechanical Bearing moving staircases...")
    sweep_boxes, stair_envelopes = build_all_moving_staircases(w)
    print("6/6 Furnishing foyer, landmarks, Fat Lady door, floating candles & curated portraits...")
    build_foyer_and_floor_landmarks(w, sweep_boxes)
    portraits = hang_gallery_portraits(w)
    verify_zero_stair_collisions(w, stair_envelopes)

    out_world = ROOT / "game_instance" / "saves" / "Hogwarts_1to1"
    print(f"Writing Minecraft 1.20.1 world to {out_world}...")
    stats = w.write_world(
        out_world,
        level_name="Hogwarts 1:1 — Башня Парадной лестницы",
        spawn=(0, 65, -24),
        spawn_angle=0.0,  # Facing SOUTH (+Z) straight through the Grand Gothic Portal into the Tower!
        day_time=13000,   # Golden dusk light streaming through stained glass & candles!
        margin_chunks=2,
    )
    stats["portraits"] = portraits + 1  # + Fat Lady hero portrait
    stats["moving_staircases"] = 6
    stats["floors"] = len(FLOORS)

    art = ROOT / "artifacts" / "01_grand_staircase_tower"
    art.mkdir(parents=True, exist_ok=True)
    (art / "build_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("WORLD BUILT:", json.dumps(stats, ensure_ascii=False))
    return stats


if __name__ == "__main__":
    build_world()
