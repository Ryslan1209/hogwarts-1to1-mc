"""Object #4: Canonical Gryffindor Tower, Common Room, Girls' & Boys' Dormitories.

Faithful to the Harry Potter books & films (canonical Variant A, symmetric around Z=0):
  - Tower cylinder center: (CX = -37, CZ = 0), outer radius 15 (X -52..-22, Z -15..+15)
  - Octagonal-circular interior chamber: 4 dead-flat 11-block cardinal walls (X=-48, X=-26,
    Z=-11, Z=+11) + 4 chamfered corners so every bed, window, curtain, bookshelf, fireplace,
    notice board, banner, portrait & sconce sits 100% flush against solid stone!
  - Two REAL climbable exterior 6x6 spiral staircase turrets around 2x2 carved stone newels:
      * Turret A (Girls' Staircase, pre-mirror NW / post-mirror SW):
        Common Room (Y=120) -> 12 steps (exact 1 full 360° turn) -> 1st Dorm Floor: Girls' Dorm (Y=132)
      * Turret B (Boys' Staircase, pre-mirror SW / post-mirror NW):
        Common Room (Y=120) -> 24 steps (exact 2 full 360° turns, sealed past Girls' Dorm)
        -> 2nd Dorm Floor: Boys' Dorm (Y=144)
    ZERO stairs cut through any room!
  - Interior Floor Hierarchy (matching J.K. Rowling's canon):
      * Level 0 (Y=120 floor, Y=131 ceiling): Cozy circular Gryffindor Common Room behind the
        Fat Lady's round portrait hole — roaring West fireplace with Founder portrait & House
        Hourglass, squashy scarlet sofas & armchairs, oak coffee table, study alcoves, flush
        bookshelves, Notice Board, 4 House Crest Banners, curtains & Grand Chandelier!
      * Level 1 (Y=132 floor, Y=142 ceiling): Girls' Dormitory (1st Dorm Floor) — 5 true
        four-poster scarlet-and-gold canopy beds (each with 4 grounded dark-oak posts, red wool
        canopy, student trunk, nightstand & glowing lamp), central iron stove with chimney flue,
        Hermione's study desk, tall orthogonal windows with curtains, banners & chandelier!
      * Level 2 (Y=144 floor, Y=153 ceiling): Boys' Dormitory (2nd Dorm Floor — Harry, Ron,
        Neville, Seamus, Dean) — 5 true four-poster scarlet-and-gold canopy beds, central iron
        stove with chimney flue, Wizard Chess / study table, bookshelves, banners & chandelier!
  - Exterior: battered cliff base (Y=44..64), 2 East bartizan turrets (Y=136..176), 2 full-height
    West spiral stair turrets with conical slate caps, machicolated parapet (Y=156..158),
    and soaring conical slate spire + 4 lit dormers + golden finial (Y=157..195).
"""
from __future__ import annotations

import math

from anvil_writer import WorldBuilder
from grand_staircase_tower import _can_hang_painting, masonry

CX = -37
CZ = 0
R_OUT = 15.0

LIME = "hogwarts_core:hogwarts_limestone"
LIME_CARVED = "hogwarts_core:hogwarts_limestone_carved"
CUT_LIME = "create:cut_limestone_bricks"
CUT_LIME_STAIR = "create:cut_limestone_brick_stairs"
CUT_LIME_SLAB = "create:cut_limestone_brick_slab"
WAINSCOT = "hogwarts_core:hogwarts_wainscot"
CARPET_STAIR = "hogwarts_core:carpeted_limestone_stair"
BANNER_GF = "hogwarts_core:house_banner_gryffindor"
CHANDELIER = "hogwarts_core:hogwarts_chandelier"
CANDELABRA = "hogwarts_core:gothic_candelabra"
BRAZIER = "hogwarts_core:courtyard_brazier"
SCONCE = "hogwarts_core:hogwarts_wall_sconce"
NOTICE_BOARD = "hogwarts_core:gryffindor_notice_board"

Y_CR_FLOOR = 120
Y_CR_CEIL = 131
Y_GIRLS_FLOOR = 132
Y_GIRLS_CEIL = 142
Y_BOYS_FLOOR = 144
Y_BOYS_CEIL = 153


def _dist(x: int, z: int) -> float:
    return math.hypot(x - CX, z - CZ)


def _in_chamber(x: int, z: int) -> bool:
    """Octagonal-circular interior with 4 dead-flat 11-block cardinal walls & 45° chamfers."""
    dx = abs(x - CX)
    dz = abs(z - CZ)
    return max(dx, dz) <= 11 and (dx + dz) <= 16


def _oak_table(facing: str = "north", l1: bool = True, l2: bool = True, l3: bool = True, l4: bool = True) -> str:
    b = lambda v: "true" if v else "false"
    return f"another_furniture:dark_oak_table[facing={facing},leg_1={b(l1)},leg_2={b(l2)},leg_3={b(l3)},leg_4={b(l4)}]"


def _place_flush_curtains(w: WorldBuilder, wall: str, fixed: int, u_left: int, u_right: int, y_top: int) -> None:
    """Place valid 2-block open scarlet curtains (`vertical=up` + `vertical=down` ONLY!)
    flush against solid stone piers flanking an orthogonal window.
    """
    if wall == "north":
        # North wall solid at Z = fixed - 1; curtain sits at Z = fixed facing SOUTH (+Z)
        for u, h in ((u_left, "left"), (u_right, "right")):
            w.put(u, y_top, fixed, f"another_furniture:red_curtain[facing=south,horizontal={h},open=true,vertical=up]")
            w.put(u, y_top - 1, fixed, f"another_furniture:red_curtain[facing=south,horizontal={h},open=true,vertical=down]")
    elif wall == "south":
        # South wall solid at Z = fixed + 1; curtain sits at Z = fixed facing NORTH (-Z)
        for u, h in ((u_left, "right"), (u_right, "left")):
            w.put(u, y_top, fixed, f"another_furniture:red_curtain[facing=north,horizontal={h},open=true,vertical=up]")
            w.put(u, y_top - 1, fixed, f"another_furniture:red_curtain[facing=north,horizontal={h},open=true,vertical=down]")
    elif wall == "west":
        # West wall solid at X = fixed - 1; curtain sits at X = fixed facing EAST (+X)
        for u, h in ((u_left, "right"), (u_right, "left")):
            w.put(fixed, y_top, u, f"another_furniture:red_curtain[facing=east,horizontal={h},open=true,vertical=up]")
            w.put(fixed, y_top - 1, u, f"another_furniture:red_curtain[facing=east,horizontal={h},open=true,vertical=down]")
    elif wall == "east":
        # East wall solid at X = fixed + 1; curtain sits at X = fixed facing WEST (-X)
        for u, h in ((u_left, "left"), (u_right, "right")):
            w.put(fixed, y_top, u, f"another_furniture:red_curtain[facing=west,horizontal={h},open=true,vertical=up]")
            w.put(fixed, y_top - 1, u, f"another_furniture:red_curtain[facing=west,horizontal={h},open=true,vertical=down]")


def _carve_ortho_window(
    w: WorldBuilder,
    wall: str,
    center_u: int,
    y0: int,
    y1: int,
    glass: str = "minecraft:yellow_stained_glass_pane",
    half_w: int = 1,
) -> None:
    """Carve a crisp orthogonal pointed Gothic lancet window cleanly through the solid cardinal wall."""
    for y in range(y0, y1 + 1):
        hw = half_w if y <= y1 - 2 else max(0, half_w - 1)
        for du in range(-hw, hw + 1):
            u = center_u + du
            for depth in (12, 13, 14, 15, 16):
                if wall == "north":
                    x, z = u, CZ - depth
                elif wall == "south":
                    x, z = u, CZ + depth
                elif wall == "west":
                    x, z = CX - depth, u
                else:
                    x, z = CX + depth, u
                if x >= -21:
                    continue
                if depth == 13:
                    if abs(du) == 0 and y < y1 - 1 and y % 4 != 0:
                        w.put(x, y, z, glass)
                    elif half_w >= 1 and abs(du) <= half_w - 1 and y < y1 - 1 and y % 3 != 0:
                        w.put(x, y, z, glass)
                    else:
                        w.put(x, y, z, "create:ornate_iron_window")
                else:
                    w.clear(x, y, z, x, y, z)
    # Carved limestone window sill protruding subtly outside & flush inside
    for du in range(-half_w, half_w + 1):
        u = center_u + du
        if wall == "north":
            w.put(u, y0 - 1, CZ - 12, LIME_CARVED)
            w.put(u, y0 - 1, CZ - 13, LIME_CARVED)
        elif wall == "south":
            w.put(u, y0 - 1, CZ + 12, LIME_CARVED)
            w.put(u, y0 - 1, CZ + 13, LIME_CARVED)
        elif wall == "west":
            w.put(CX - 12, y0 - 1, u, LIME_CARVED)
            w.put(CX - 13, y0 - 1, u, LIME_CARVED)
        else:
            w.put(CX + 12, y0 - 1, u, LIME_CARVED)
            w.put(CX + 13, y0 - 1, u, LIME_CARVED)


def _place_four_poster_bed(
    w: WorldBuilder,
    foot_x: int,
    foot_y: int,
    foot_z: int,
    facing: str,
    nightstand_side: tuple[int, int],
    trunk: bool = True,
) -> None:
    """Place a TRUE Hogwarts scarlet-and-gold four-poster canopy bed:
    - Paired red_bed (foot -> head along `facing`, headboard flush against flat wall!)
    - ALL 4 grounded dark_oak_fence corner posts (Y=foot_y..foot_y+2) directly flanking bed corners
    - Solid 2x3 crimson velvet canopy (red_wool at Y=foot_y+3, gold yellow_carpet trim at Y=foot_y+4)
      resting directly atop the 4 corner posts — ZERO floating wool, 2+ full blocks headroom!
    - Student oak trunk (barrel) at foot & bedside nightstand (dark_oak_drawer) + warm red lamp!
    """
    dirs = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
    dx, dz = dirs[facing]
    sx, sz = (-dz, dx)  # perpendicular axis
    hx, hz = foot_x + dx, foot_z + dz

    w.put(foot_x, foot_y, foot_z, f"minecraft:red_bed[facing={facing},occupied=false,part=foot]")
    w.put(hx, foot_y, hz, f"minecraft:red_bed[facing={facing},occupied=false,part=head]")
    for px, pz in ((foot_x, foot_z), (hx, hz)):
        w.clear(px, foot_y + 1, pz, px, foot_y + 2, pz)

    # 4 full-height dark-oak corner posts framing the bed's 2x2 footprint at the diagonals (flush & grounded!)
    for sign in (-1, 1):
        for bx, bz in ((foot_x, foot_z), (hx, hz)):
            px, pz = bx + sx * sign, bz + sz * sign
            # Clear spot first in case floor decor existed, then build solid 3-high dark-oak post
            for py in range(foot_y, foot_y + 3):
                w.put(px, py, pz, "minecraft:dark_oak_fence")
            # Canopy corner cap resting cleanly on post!
            w.put(px, foot_y + 3, pz, "minecraft:red_wool")
            w.put(px, foot_y + 4, pz, "minecraft:yellow_carpet")

    # Canopy center deck bridging across between the 4 corner posts
    for bx, bz in ((foot_x, foot_z), (hx, hz)):
        w.put(bx, foot_y + 3, bz, "minecraft:red_wool")
        w.put(bx, foot_y + 4, bz, "minecraft:yellow_carpet")

    # Student trunk (barrel) neatly at the foot of the bed (one step past foot opposite facing)
    if trunk:
        tx, tz = foot_x - dx, foot_z - dz
        if _in_chamber(tx, tz) and w.get(tx, foot_y, tz) == "minecraft:air":
            w.put(tx, foot_y, tz, "minecraft:barrel[facing=up,open=false]")

    # Bedside dark-oak nightstand + warm crimson lamp placed cleanly beside headboard/post against wall
    opp = {"north": "south", "south": "north", "east": "west", "west": "east"}[facing]
    nx, nz = hx + nightstand_side[0] * 2, hz + nightstand_side[1] * 2
    if not (_in_chamber(nx, nz) and w.get(nx, foot_y, nz) == "minecraft:air"):
        nx, nz = foot_x + nightstand_side[0] * 2, foot_z + nightstand_side[1] * 2
    if _in_chamber(nx, nz) and w.get(nx, foot_y, nz) == "minecraft:air":
        w.put(nx, foot_y, nz, f"another_furniture:dark_oak_drawer[facing={opp},open=false]")
        w.put(nx, foot_y + 1, nz, "another_furniture:red_lamp[base=true,facing=up,lit=true]")


def _place_central_stove(w: WorldBuilder, floor_y: int, ceil_y: int) -> None:
    """Place the canonical Hogwarts dormitory cast-iron stove on a carved stone hearth plinth
    with a straight wrought-iron flue pipe rising cleanly to the ceiling!
    """
    # Note: Hang chandelier slightly offset or flank the stove? No — keep stove at (CX-2, CZ) and chandelier centered,
    # OR place stove right at (CX-3, CZ) so the central chandelier hangs cleanly down the room's axis!
    sx, sz = CX - 3, CZ
    w.put(sx, floor_y, sz, LIME_CARVED)
    w.put(sx, floor_y + 1, sz, "supplementaries:fire_pit[hanging=false,lit=true]")
    # Iron flue chimney rising straight to ceiling (clear of chandelier!)
    for y in range(floor_y + 2, ceil_y):
        w.put(sx, y, sz, "minecraft:deepslate_tile_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]")
    w.put(sx, ceil_y, sz, "minecraft:deepslate_bricks")
    # Small stone fender tiles around stove base
    for ox, oz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if w.get(sx + ox, floor_y, sz + oz) != "minecraft:stone_bricks":
            w.put(sx + ox, floor_y, sz + oz, CUT_LIME)


def _fill_chamber_floor_and_ceiling(w: WorldBuilder, floor_y: int, ceil_y: int, rug_r: float = 7.0) -> None:
    """Fill flat dark-oak floor with concentric scarlet-and-gold rug and flat coffered ceiling."""
    for x in range(CX - 12, CX + 13):
        for z in range(CZ - 12, CZ + 13):
            if not _in_chamber(x, z):
                continue
            w.clear(x, floor_y + 1, z, x, ceil_y - 1, z)
            d = _dist(x, z)
            if d <= rug_r:
                is_gold = (abs(d - rug_r) <= 0.85) or (abs(d - 3.0) <= 0.55)
                w.put(x, floor_y, z, "minecraft:yellow_terracotta" if is_gold else "minecraft:red_wool")
            else:
                w.put(x, floor_y, z, "minecraft:dark_oak_planks")
            # Coffered flat ceiling (carved limestone ribs + dark-oak wainscot fields)
            is_rib = (x == CX - 5) or (x == CX + 5) or (z == -5) or (z == 5) or (abs(x - CX) == 11) or (abs(z) == 11)
            in_medallion = abs(x - CX) <= 1 and abs(z) <= 1
            w.put(x, ceil_y, z, LIME_CARVED if (is_rib or in_medallion) else WAINSCOT)
            # Sub-floor / backing directly above ceiling (solid stone seal!)
            w.put(x, ceil_y + 1, z, "minecraft:stone_bricks" if ceil_y < Y_BOYS_CEIL else "minecraft:deepslate_tiles")
    w.put(CX, ceil_y, CZ, "minecraft:gold_block")


def _build_exterior_shell_and_spire(w: WorldBuilder) -> None:
    """Solid cylindrical Hogwarts tower shell, battered cliff base, 2 East bartizan turrets,
    machicolated parapet, soaring conical slate spire & 4 lit dormers (never touches Object #1!).
    """
    # 1. Battered Scottish cliff & stone plinth (Y=44..64)
    for y in range(44, 65):
        spread = R_OUT + 0.5 + max(0.0, (64 - y) * 0.22)
        ir = int(math.ceil(spread)) + 1
        for x in range(CX - ir, min(-21, CX + ir + 1)):
            for z in range(CZ - ir, CZ + ir + 1):
                if _dist(x, z) <= spread:
                    if y >= 61:
                        mat = LIME_CARVED if y == 64 and _dist(x, z) >= R_OUT - 1.5 else masonry(x, y, z)
                    elif y >= 50:
                        mat = "minecraft:stone" if (x + y + z) % 3 != 0 else "minecraft:andesite"
                    else:
                        mat = "minecraft:deepslate" if (x + y + z) % 4 != 0 else "minecraft:stone"
                    w.put(x, y, z, mat)

    # 2. Tower shaft (Y=64..156): solid walls outside `_in_chamber(x, z)` up to R_OUT + 0.35
    belt_ys = {64, 72, 80, 88, 96, 104, 112, 120, 132, 144, 155, 156}
    for y in range(64, 157):
        is_belt = y in belt_ys
        for x in range(CX - 16, min(-21, CX + 17)):
            for z in range(CZ - 16, CZ + 17):
                d = _dist(x, z)
                if d > R_OUT + 0.35:
                    continue
                if not _in_chamber(x, z):
                    if is_belt and d >= R_OUT - 0.9:
                        w.put(x, y, z, LIME_CARVED)
                    else:
                        w.put(x, y, z, masonry(x, y, z))
                elif y == 119:
                    w.put(x, y, z, "minecraft:stone_bricks")

    # 3. Stepped exterior Gothic buttresses (skip East 0° docking side & West spiral turret sides!)
    for ang_deg in (90, 180, 270):
        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        for y in range(64, 143):
            depth = 2.0 if y < 96 else 1.2
            for dr in (15.0, 16.0, 15.0 + depth):
                bx = int(round(CX + ca * dr))
                bz = int(round(CZ + sa * dr))
                if bx >= -22:
                    continue
                if dr > 15.2 or y < 143:
                    w.put(bx, y, bz, LIME_CARVED if y in (72, 96, 120, 132, 144) else masonry(bx, y, bz))

    # Warm backlit Gothic arrow-slits on lower exterior shaft (Y=76..112)
    for sy in (76, 92, 106):
        for ang_deg in (90, 180, 270):
            rad = math.radians(ang_deg)
            ca, sa = math.cos(rad), math.sin(rad)
            ox = int(round(CX + ca * 14.7))
            oz = int(round(CZ + sa * 14.7))
            ix = int(round(CX + ca * 13.5))
            iz = int(round(CZ + sa * 13.5))
            if ox >= -22:
                continue
            for dy in range(0, 5):
                w.put(ox, sy + dy, oz, "create:ornate_iron_window")
                w.put(ix, sy + dy, iz, "minecraft:glowstone")

    # 4. 2 East Projecting Bartizan Pepper-Pot Turrets (NE/SE at X=-26, Z=±11, Y=136..176)
    #    (The 2 West turrets are REAL climbable 6x6 spiral staircase turrets built separately!)
    for sz in (-1, 1):
        tx = CX + 11
        tz = CZ + sz * 11
        for dy, rad_t in ((0, 1.8), (1, 2.3), (2, 2.8), (3, 3.1)):
            y = 136 + dy
            for ox in range(-4, 5):
                for oz in range(-4, 5):
                    wx, wz = tx + ox, tz + oz
                    if _in_chamber(wx, wz):
                        continue
                    if math.hypot(ox, oz) <= rad_t:
                        w.put(wx, y, wz, LIME_CARVED if dy == 3 else masonry(wx, y, wz))
        for y in range(140, 161):
            for ox in range(-3, 4):
                for oz in range(-3, 4):
                    wx, wz = tx + ox, tz + oz
                    if _in_chamber(wx, wz):
                        continue
                    dt = math.hypot(ox, oz)
                    if 1.6 <= dt <= 3.1:
                        w.put(wx, y, wz, LIME_CARVED if y in (140, 150, 159, 160) else masonry(wx, y, wz))
        out_x = tx + 3
        out_z = tz + sz * 3
        for sy in (146, 153):
            for dy in range(0, 3):
                w.put(out_x, sy + dy, tz, "create:ornate_iron_window")
                w.put(out_x - 1, sy + dy, tz, "minecraft:glowstone")
                w.put(tx, sy + dy, out_z, "create:ornate_iron_window")
                w.put(tx, sy + dy, out_z - sz, "minecraft:glowstone")
        for dy in range(0, 14):
            rad_c = max(0.35, 3.4 * (1.0 - dy / 14.0))
            for ox in range(-4, 5):
                for oz in range(-4, 5):
                    if math.hypot(ox, oz) <= rad_c:
                        w.put(tx + ox, 161 + dy, tz + oz, "minecraft:deepslate_tiles" if dy % 4 != 0 else "minecraft:deepslate_bricks")
        w.put(tx, 175, tz, "minecraft:oxidized_copper")
        w.put(tx, 176, tz, "minecraft:lightning_rod[facing=up]")

    # 5. Machicolated Parapet Crown (Y=156..158)
    for x in range(CX - 16, CX + 17):
        for z in range(CZ - 16, CZ + 17):
            d = _dist(x, z)
            if 14.5 <= d <= 16.0:
                w.put(x, 156, z, LIME_CARVED)
                w.put(x, 157, z, LIME)
                if (x + z) % 2 == 0:
                    w.put(x, 158, z, CUT_LIME_SLAB + "[type=bottom]")

    # 6. Soaring Conical Slate Spire (Y=157..192) + 4 Lit Dormers + Golden Finial (Y=193..195)
    for dy in range(0, 36):
        y = 157 + dy
        rad_s = max(0.45, 15.6 * (1.0 - dy / 36.0))
        ir = int(math.ceil(rad_s)) + 1
        for x in range(CX - ir, CX + ir + 1):
            for z in range(CZ - ir, CZ + ir + 1):
                d = _dist(x, z)
                if rad_s - 1.5 <= d <= rad_s + 0.35:
                    mat = "minecraft:oxidized_copper" if (dy in (0, 12, 24) and (x + z) % 3 == 0) else (
                        "minecraft:deepslate_tiles" if (x + y + z) % 5 != 0 else "minecraft:deepslate_bricks"
                    )
                    w.put(x, y, z, mat)
                elif d < rad_s - 1.5 and dy == 0:
                    w.put(x, y, z, "minecraft:deepslate_tiles")
    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        tx, tz = -sa, ca
        for dy in range(0, 7):
            y = 165 + dy
            hw = 1 if dy <= 4 else 0
            for dt in range(-hw, hw + 1):
                for dr in (9.0, 10.0, 11.0, 12.0):
                    wx = int(round(CX + ca * dr + tx * dt))
                    wz = int(round(CZ + sa * dr + tz * dt))
                    if dy == 5 or dy == 6 or abs(dt) == 1:
                        w.put(wx, y, wz, "minecraft:deepslate_tiles" if dy >= 5 else LIME)
                    elif dr >= 11.5:
                        w.put(wx, y, wz, "minecraft:yellow_stained_glass")
                    elif dy == 4 and dt == 0 and 10.0 <= dr <= 10.8:
                        w.put(wx, y, wz, "minecraft:glowstone")
                    else:
                        w.clear(wx, y, wz, wx, y, wz)
    w.put(CX, 193, CZ, "minecraft:gold_block")
    w.put(CX, 194, CZ, "minecraft:oxidized_copper")
    w.put(CX, 195, CZ, "minecraft:lightning_rod[facing=up]")


def _build_spiral_turret(
    w: WorldBuilder,
    x0: int,
    z0: int,
    y_start: int,
    y_end: int,
    mirror_south: bool,
    top_cap_y: int,
) -> None:
    """Build a REAL 6x6 cylindrical stone spiral staircase turret around a 2x2 carved stone newel!
    - Shaft coordinates relative to newel origin (x0, z0): dx in [-2..+3], dz in [-2..+3].
    - Newel pillar (2x2): dx in [0, 1], dz in [0, 1].
    - Exact 12-step-per-360° cycle (2-wide steps + 2x2 corner landings = 11 blocks vertical headroom!).
    - When `mirror_south=False` (Turret A — Girls'): z0=-11 (shaft Z=-13..-8), opens SE into chamber.
    - When `mirror_south=True`  (Turret B — Boys'):  z0=+10 (shaft Z=+8..+13), opens NE into chamber.
    """
    cx_t = x0 + 0.5
    cz_t = z0 + 0.5
    steps_n = y_end - y_start

    # Exact 12-step clockwise cycle around (x0, z0) for mirror_south=False (starts & ends at SE landing!)
    # (Each entry: list of (dx, dz), block_spec or None for flat landing)
    cycle_nw = [
        ([(2, 2), (3, 2), (2, 3), (3, 3)], None),                 # 0: SE landing (chamber entry!)
        ([(1, 2), (1, 3)], f"{CARPET_STAIR}[facing=west,half=bottom]"),
        ([(0, 2), (0, 3)], f"{CARPET_STAIR}[facing=west,half=bottom]"),
        ([(-1, 2), (-2, 2), (-1, 3), (-2, 3)], None),             # 3: SW landing
        ([(-1, 1), (-2, 1)], f"{CARPET_STAIR}[facing=north,half=bottom]"),
        ([(-1, 0), (-2, 0)], f"{CARPET_STAIR}[facing=north,half=bottom]"),
        ([(-1, -1), (-2, -1), (-1, -2), (-2, -2)], None),         # 6: NW landing
        ([(0, -1), (0, -2)], f"{CARPET_STAIR}[facing=east,half=bottom]"),
        ([(1, -1), (1, -2)], f"{CARPET_STAIR}[facing=east,half=bottom]"),
        ([(2, -1), (3, -1), (2, -2), (3, -2)], None),             # 9: NE landing
        ([(2, 0), (3, 0)], f"{CARPET_STAIR}[facing=south,half=bottom]"),
        ([(2, 1), (3, 1)], f"{CARPET_STAIR}[facing=south,half=bottom]"),
    ]

    def _map_pt(dx: int, dz: int) -> tuple[int, int]:
        if not mirror_south:
            return x0 + dx, z0 + dz
        # Exact Z reflection around turret center (dz' = 1 - dz)
        return x0 + dx, z0 + (1 - dz)

    def _map_spec(spec: str | None) -> str:
        if spec is None:
            return "minecraft:red_wool"
        if not mirror_south:
            return spec
        if "facing=north" in spec:
            return spec.replace("facing=north", "facing=south")
        if "facing=south" in spec:
            return spec.replace("facing=south", "facing=north")
        return spec

    # 1. Solid outer cylindrical turret shell from cliff base (Y=64) up to top_cap_y (never cuts interior!)
    for y in range(64, top_cap_y + 1):
        for dx in range(-4, 6):
            for dz in range(-4, 6):
                wx, wz = x0 + dx, z0 + dz
                dt = math.hypot(wx - cx_t, wz - cz_t)
                in_shaft = (-2 <= dx <= 3) and (-2 <= dz <= 3)
                if not in_shaft and dt <= 5.0:
                    # Leave interior chamber cells untouched EXCEPT solid sub-wall sealing below Y=119
                    if _in_chamber(wx, wz) and y >= Y_CR_FLOOR:
                        continue
                    is_belt = y in (120, 132, 144, top_cap_y - 1, top_cap_y)
                    w.put(wx, y, wz, LIME_CARVED if (is_belt and dt >= 3.8) else masonry(wx, y, wz))
                elif in_shaft and y < y_start - 1:
                    w.put(wx, y, wz, "minecraft:stone_bricks")

    # 2. Clear shaft cleanly from y_start to y_end + 5 and build 2x2 carved stone newel pillar
    for y in range(y_start, top_cap_y):
        for dx in range(-2, 4):
            for dz in range(-2, 4):
                wx, wz = x0 + dx, z0 + dz
                if (0 <= dx <= 1) and (0 <= dz <= 1):
                    w.put(wx, y, wz, LIME_CARVED if (y - y_start) % 4 == 0 else LIME)
                elif y >= y_start + 1:
                    w.clear(wx, y, wz, wx, y, wz)
    # Solid floor beneath step 0 (at y_start - 1)
    for dx in range(-2, 4):
        for dz in range(-2, 4):
            w.put(x0 + dx, y_start - 1, z0 + dz, "minecraft:stone_bricks")

    # 3. Place exact 12-step-per-turn spiral staircase treads & landings (1 block thick -> full headroom!)
    for step in range(steps_n + 1):
        y = y_start + step
        cells, spec = cycle_nw[step % 12]
        blk = _map_spec(spec)
        if spec is None and step in (0, steps_n):
            blk = CUT_LIME
        for dx, dz in cells:
            wx, wz = _map_pt(dx, dz)
            w.put(wx, y, wz, blk)
            # Clear 4 full blocks of headroom directly above tread (only skip if step itself is above)
            for hy in range(1, 5):
                if y + hy < top_cap_y:
                    w.clear(wx, y + hy, wz, wx, y + hy, wz)
        # Warm light above every corner landing (keeps spiral warmly glowing with zero clutter!)
        if spec is None:
            lx, lz = _map_pt(cells[0][0], cells[0][1])
            if y + 2 < top_cap_y and w.get(lx, y + 2, lz) == "minecraft:air":
                w.put(lx, y + 2, lz, "minecraft:light[level=15]")

    # Extra outer narrow arrow-slit windows for authentic Hogwarts staircase turret silhouette
    for wy in range(y_start + 3, y_end + 1, 6):
        wx_w = x0 - 3
        wz_w = z0
        for dy in range(0, 3):
            w.put(wx_w, wy + dy, wz_w, "create:ornate_iron_window")
            w.put(wx_w - 1, wy + dy, wz_w, "create:ornate_iron_window")

    # 4. Carve wide vaulted 2x4 stone archways ONLY at y_start (Common Room) and y_end (target Dormitory!)
    #    (For Turret B, Y=132 stays 100% solid stone so Boys' stair NEVER opens into Girls' Dorm!)
    for arch_y in (y_start, y_end):
        # Step 0 / steps_n landing occupies dx in [2,3], dz in [2,3] (mapped);
        # Chamber directly meets it along X = x0+3 (dx=3) -> chamber cell (x0+3, z_mapped=±8) AND Z = ±7!
        for dx in (2, 3):
            wx, wz = _map_pt(dx, 3)  # z = -8 (A) or +8 (B)
            # Solid threshold tile at arch_y
            w.put(wx, arch_y, wz, CUT_LIME)
            for hy in range(1, 5):
                w.clear(wx, arch_y + hy, wz, wx, arch_y + hy, wz)
            # Also clear 1 cell directly into the chamber side so player walks straight through!
            step_z = 1 if not mirror_south else -1
            w.put(wx, arch_y, wz + step_z, "minecraft:dark_oak_planks")
            for hy in range(1, 5):
                w.clear(wx, arch_y + hy, wz + step_z, wx, arch_y + hy, wz + step_z)
        # Ensure chamfer transition right beside (x0+3, ±8) -> (x0+4, ±8) is open & floored!
        wx_e, wz_e = _map_pt(4, 3)
        w.put(wx_e, arch_y, wz_e, "minecraft:dark_oak_planks")
        for hy in range(1, 5):
            w.clear(wx_e, arch_y + hy, wz_e, wx_e, arch_y + hy, wz_e)
        # Also clear wall cell immediately West of doorway only if needed? No, keep solid!
        # Subtle warm sconce flanking the entry on the interior arch jamb
        jamb_x, jamb_z = _map_pt(3, 3)
        in_z = jamb_z + (1 if not mirror_south else -1)
        face = "south" if not mirror_south else "north"
        if w.get(jamb_x + 1, arch_y + 3, in_z) == "minecraft:air" and w.get(jamb_x + 1, arch_y + 3, jamb_z) != "minecraft:air":
            w.put(jamb_x + 1, arch_y + 3, in_z, f"{SCONCE}[facing={face}]")

    # 5. Turret ceiling seal & conical slate roof cap (Y=top_cap_y..top_cap_y+14)
    for dx in range(-4, 6):
        for dz in range(-4, 6):
            wx, wz = x0 + dx, z0 + dz
            if math.hypot(wx - cx_t, wz - cz_t) <= 4.8:
                w.put(wx, top_cap_y, wz, "minecraft:deepslate_tiles")
    for dy in range(0, 14):
        rad_c = max(0.35, 5.1 * (1.0 - dy / 14.0))
        for dx in range(-5, 7):
            for dz in range(-5, 7):
                wx, wz = x0 + dx, z0 + dz
                if math.hypot(wx - cx_t, wz - cz_t) <= rad_c:
                    w.put(wx, top_cap_y + 1 + dy, wz, "minecraft:deepslate_tiles" if dy % 4 != 0 else "minecraft:deepslate_bricks")
    fx, fz = x0, z0
    w.put(fx, top_cap_y + 15, fz, "minecraft:oxidized_copper")
    w.put(fx, top_cap_y + 16, fz, "minecraft:lightning_rod[facing=up]")


def _build_entry_passage_from_fat_lady(w: WorldBuilder) -> None:
    """Connect Object #1's Fat Lady 3x4 frame (X=-18, untouched!) through a vaulted passage
    into the authentic arched/round Portrait Hole on the flat East wall of Gryffindor Common Room!
    """
    for x in range(-26, -18):
        for z in range(-2, 3):
            w.put(x, Y_CR_FLOOR, z, "minecraft:dark_oak_planks")
            if abs(z) <= 1:
                w.clear(x, Y_CR_FLOOR + 1, z, x, Y_CR_FLOOR + 5, z)
                w.put(x, Y_CR_FLOOR + 6, z, LIME_CARVED if x in (-25, -22, -19) else CUT_LIME)
            else:
                for y in range(Y_CR_FLOOR + 1, Y_CR_FLOOR + 6):
                    w.put(x, y, z, LIME_CARVED if x in (-25, -22, -19) else LIME)
        w.put(x, Y_CR_FLOOR + 1, 0, "minecraft:red_carpet")
    # Clean round/arched portrait hole trim at X=-25 (interior East wall rim!)
    for y in range(Y_CR_FLOOR + 1, Y_CR_FLOOR + 5):
        w.put(-25, y, -2, LIME_CARVED)
        w.put(-25, y, 2, LIME_CARVED)
    for z in (-1, 0, 1):
        w.put(-25, Y_CR_FLOOR + 5, z, LIME_CARVED)
    # Rounded upper spandrel corners shaping the iconic circular portrait hole
    w.put(-25, Y_CR_FLOOR + 4, -1, f"{CUT_LIME_STAIR}[facing=north,half=top]")
    w.put(-25, Y_CR_FLOOR + 4, 1, f"{CUT_LIME_STAIR}[facing=south,half=top]")
    # Warm wall sconces inside passage (flush against solid Z=±2 walls)
    for sx in (-23, -20):
        w.put(sx, Y_CR_FLOOR + 3, -1, f"{SCONCE}[facing=south]")
        w.put(sx, Y_CR_FLOOR + 3, 1, f"{SCONCE}[facing=north]")


def _build_common_room_level0(w: WorldBuilder) -> dict:
    """Level 0 (Y=120 floor, Y=131 ceiling): Cozy Book-Accurate Gryffindor Common Room."""
    _fill_chamber_floor_and_ceiling(w, Y_CR_FLOOR, Y_CR_CEIL, rug_r=7.2)

    # ---- 1. Orthogonal Tall Gothic Stained-Glass Windows on North (Z=-11) & South (Z=+11) + Flush Curtains! ----
    for wx in (-40, -34):
        _carve_ortho_window(w, "north", wx, 122, 128, "minecraft:yellow_stained_glass_pane", half_w=1)
        _carve_ortho_window(w, "south", wx, 122, 128, "minecraft:yellow_stained_glass_pane", half_w=1)
        # Mount curtains strictly flush against solid stone piers at wx±2!
        _place_flush_curtains(w, "north", -11, wx - 2, wx + 2, 128)
        _place_flush_curtains(w, "south", 11, wx - 2, wx + 2, 128)

    # ---- 2. Monumental Roaring Gryffindor Fireplace on Flat West Wall (X=-48..-50, Z=-3..+3, Y=121..130) ----
    for y in range(121, 131):
        for z in range(-3, 4):
            w.put(-50, y, z, "minecraft:deepslate_bricks" if y <= 125 else LIME)
            if y <= 125:
                if abs(z) <= 2:
                    w.clear(-49, y, z, -48, y, z)
                else:
                    w.put(-49, y, z, LIME_CARVED)
                    w.put(-48, y, z, LIME_CARVED if y in (121, 125) else "decorative_blocks:stone_pillar")
            elif y == 126:
                w.put(-49, y, z, LIME_CARVED)
                w.put(-48, y, z, LIME_CARVED)
            else:
                # Flat solid stone chimney breast rising cleanly to ceiling (perfect for Founder portrait!)
                w.put(-49, y, z, LIME_CARVED if abs(z) == 3 or y == 130 else masonry(-49, y, z))
                w.clear(-48, y, z, -48, y, z)
    for z in range(-2, 3):
        w.put(-49, 121, z, "minecraft:campfire[facing=east,lit=true]")
        w.put(-48, 121, z, "minecraft:iron_bars")
        w.put(-48, 125, z, LIME_CARVED)
    # Mantelpiece treasures: Gryffindor House Hourglass + golden candelabras & goblets!
    w.put(-48, 127, 0, "hogwarts_core:gryffindor_hourglass")
    w.put(-48, 127, -2, "supplementaries:candle_holder_yellow[candles=3,face=floor,facing=east,lit=true]")
    w.put(-48, 127, 2, "supplementaries:candle_holder_yellow[candles=3,face=floor,facing=east,lit=true]")
    w.put(-48, 127, -1, "supplementaries:goblet")
    w.put(-48, 127, 1, "supplementaries:goblet")
    # Flanking golden standing candelabras
    w.put(-47, 121, -4, CANDELABRA)
    w.put(-47, 121, 4, CANDELABRA)
    # Flush built-in floor-to-ceiling bookshelves flanking the fireplace (solid X=-49 wall behind!)
    for z in (-5, -4, 4, 5):
        for y in range(121, 127):
            w.put(-48, y, z, "minecraft:bookshelf")

    # ---- 3. Cozy Central Fireside Lounge (100% OPEN, ZERO STAIR BLOCKS!) ----
    # 3-seat scarlet sofa facing WEST (-X) toward the roaring fire (verified left/middle/right!)
    w.put(-42, 121, -1, "another_furniture:red_sofa[facing=west,type=left]")
    w.put(-42, 121, 0, "another_furniture:red_sofa[facing=west,type=middle]")
    w.put(-42, 121, 1, "another_furniture:red_sofa[facing=west,type=right]")
    # Flanking squashy scarlet armchairs facing into the hearth circle
    w.put(-44, 121, -3, "another_furniture:red_sofa[facing=south,type=single]")
    w.put(-44, 121, 3, "another_furniture:red_sofa[facing=north,type=single]")
    w.put(-43, 121, -2, "another_furniture:red_stool[low=true]")
    w.put(-43, 121, 2, "another_furniture:red_stool[low=true]")
    # Long oak coffee table between sofa & fire with EXPLICIT multipart legs!
    w.put(-44, 121, -1, _oak_table("north", l1=True, l2=True, l3=False, l4=False))
    w.put(-44, 121, 0, _oak_table("north", l1=False, l2=False, l3=False, l4=False))
    w.put(-44, 121, 1, _oak_table("north", l1=False, l2=False, l3=True, l4=True))
    w.put(-44, 122, -1, "supplementaries:goblet")
    w.put(-44, 122, 0, "another_furniture:red_lamp[base=true,facing=up,lit=true]")
    w.put(-44, 122, 1, "amendments:double_cake[bites=0,facing=east]")

    # Secondary reading lounge ring in East half (facing inward toward hearth & fireplace)
    w.put(-35, 121, -3, "another_furniture:red_sofa[facing=west,type=single]")
    w.put(-35, 121, 3, "another_furniture:red_sofa[facing=west,type=single]")
    w.put(-35, 121, 0, _oak_table("north"))
    w.put(-35, 122, 0, "beautify:bookstack[bookstack_model=0,facing=west]")

    # ---- 4. Flush Study Bookshelves & Desks Between Windows on North (Z=-11) & South (Z=+11) ----
    for x in (-38, -37, -36):
        for y in range(121, 127):
            w.put(x, y, -11, "minecraft:bookshelf")
            w.put(x, y, 11, "minecraft:bookshelf")
    # Study desks & chairs pulled cleanly in front of bookshelves
    w.put(-37, 121, -10, _oak_table("south"))
    w.put(-37, 122, -10, "supplementaries:globe_sepia[facing=south]")
    w.put(-37, 121, -9, "another_furniture:dark_oak_chair[facing=north,tucked=false,variant=1]")
    w.put(-37, 121, 10, _oak_table("north"))
    w.put(-37, 122, 10, "supplementaries:book_pile")
    w.put(-37, 121, 9, "another_furniture:dark_oak_chair[facing=south,tucked=false,variant=1]")

    # ---- 5. Interactive Gryffindor Notice Board & Console Desk on Flat East Wall (X=-26) ----
    w.put(-25, 122, -3, LIME_CARVED)
    w.put(-26, 122, -3, f"{NOTICE_BOARD}[facing=west]")
    w.put(-26, 121, -4, _oak_table("west"))
    w.put(-26, 122, -4, "supplementaries:candle_holder_yellow[candles=2,face=floor,facing=west,lit=true]")
    w.put(-26, 121, 4, _oak_table("west"))
    w.put(-26, 122, 4, "beautify:bookstack[bookstack_model=1,facing=west]")
    w.put(-26, 121, 3, _oak_table("west"))
    w.put(-26, 122, 3, "another_furniture:red_lamp[base=true,facing=up,lit=true]")
    w.put(-29, 121, -3, CANDELABRA)
    w.put(-29, 121, 3, CANDELABRA)

    # ---- 6. 4 Tall 3-Block Gryffindor Banners Mounted FLUSH Against Solid Stone Piers (Z=±12!) ----
    for bx in (-42, -32):
        for bz, face in ((-11, "south"), (11, "north")):
            w.put(bx, 126, bz, f"{BANNER_GF}[facing={face},part=top]")
            w.put(bx, 125, bz, f"{BANNER_GF}[facing={face},part=middle]")
            w.put(bx, 124, bz, f"{BANNER_GF}[facing={face},part=bottom]")

    # ---- 7. Flush Wall Sconces (EVERY sconce backed directly by solid stone!) ----
    for sx, sy, sz, face in (
        (-26, 126, -2, "west"), (-26, 126, 2, "west"),
        (-37, 128, -11, "south"), (-37, 128, 11, "north"),
        (-48, 127, -5, "east"), (-48, 127, 5, "east"),
        (-42, 123, -11, "south"), (-32, 123, -11, "south"),
        (-42, 123, 11, "north"), (-32, 123, 11, "north"),
    ):
        if w.get(sx, sy, sz) == "minecraft:air":
            w.put(sx, sy, sz, f"{SCONCE}[facing={face}]")

    # ---- 8. Grand 2-tier 3D Hogwarts Chandelier (clean air Y=127..130 up to gold medallion Y=131!) ----
    w.put(CX, 126, CZ, f"{CHANDELIER}[grand=true]")

    # ---- 9. Warm Overhead Light Pools (Y=124 lattice -> min BlockLight >= 10 across full Common Room!) ----
    for lx in range(CX - 10, CX + 11, 2):
        for lz in range(-10, 11, 2):
            if _in_chamber(lx, lz) and ((lx - CX) + lz) % 4 == 0 and w.get(lx, 124, lz) == "minecraft:air":
                w.put(lx, 124, lz, "minecraft:light[level=15]")
    for lx in (-25, -23, -21, -19):
        if w.get(lx, 124, 0) == "minecraft:air":
            w.put(lx, 124, 0, "minecraft:light[level=15]")

    # ---- 10. Curated Living Hogwarts Portraits Flush on Verified Solid Flat Walls! ----
    portraits = 0
    for tx, ty, tz, face, var, wb, hb in (
        (-48, 129, 0, "east", "hogwarts_core:founder_gryffindor", 2, 3),  # Centered above mantelpiece (Y=128..130)!
        (-26, 123, 4, "west", "hogwarts_core:hogwarts_crest", 2, 2),      # East wall South!
        (-26, 124, -4, "west", "hogwarts_core:fawkes_phoenix", 2, 3),     # East wall North (exact 2x3)!
    ):
        if _can_hang_painting(w, tx, ty, tz, face, wb, hb):
            w.add_painting(tx, ty, tz, face, var)
            portraits += 1
    return {"gryffindor_portraits": portraits}


def _build_girls_dormitory_level1(w: WorldBuilder) -> tuple[int, int]:
    """Level 1 (Y=132 floor, Y=142 ceiling) — 1st Dorm Floor: GIRLS' DORMITORY!
    Reached directly from Turret A (12 steps up, 1 full 360° turn).
    """
    _fill_chamber_floor_and_ceiling(w, Y_GIRLS_FLOOR, Y_GIRLS_CEIL, rug_r=6.4)

    # Tall Orthogonal Gothic Windows (W, S, E, N) + valid 2-block scarlet curtains (`up`/`down`) on SOLID piers (±2)!
    _carve_ortho_window(w, "west", 0, 134, 139, "minecraft:yellow_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "west", -48, -2, 2, 139)
    _carve_ortho_window(w, "east", 0, 134, 139, "minecraft:yellow_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "east", -26, -2, 2, 139)
    _carve_ortho_window(w, "south", -37, 134, 139, "minecraft:yellow_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "south", 11, -39, -35, 139)
    _carve_ortho_window(w, "north", -37, 134, 139, "minecraft:yellow_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "north", -11, -39, -35, 139)

    # 5 True Four-Poster Scarlet-and-Gold Canopy Beds (all 4 corner posts grounded, trunks, nightstands!)
    # Carefully spaced around the octagonal perimeter with ZERO overlaps against windows or Turret A arch!
    beds = [
        (-47, 133, -4, "west",  (0, -1)),   # West-North bay
        (-47, 133,  4, "west",  (0,  1)),   # West-South bay
        (-33, 133, -10, "north", (1, 0)),   # North-East bay
        (-41, 133,  10, "south", (-1, 0)),  # South-West bay
        (-27, 133,  4, "east",  (0,  1)),   # East-South bay
    ]
    for fx, fy, fz, face, ns in beds:
        _place_four_poster_bed(w, fx, fy, fz, face, nightstand_side=ns)

    # Canonical central cast-iron stove warming the turret chamber (flue straight to Y=142!)
    _place_central_stove(w, Y_GIRLS_FLOOR, Y_GIRLS_CEIL)

    # Hermione's Study Nook (flush bookshelves + desk + chair + sepia globe + bookstack)
    for z in (-5, -4):
        for y in range(133, 138):
            w.put(-26, y, z, "minecraft:bookshelf")
    w.put(-27, 133, -4, _oak_table("west"))
    w.put(-27, 134, -4, "beautify:bookstack[bookstack_model=0,facing=west]")
    w.put(-28, 133, -4, "another_furniture:dark_oak_chair[facing=east,tucked=false,variant=1]")
    w.put(-37, 133, -10, _oak_table("south"))
    w.put(-37, 134, -10, "supplementaries:globe_sepia[facing=south]")

    # 2 Tall Gryffindor Banners flush on solid North/South piers (clear of all 5 bed canopies!)
    for bx, bz, face in ((-42, -11, "south"), (-32, 11, "north")):
        w.put(bx, 138, bz, f"{BANNER_GF}[facing={face},part=top]")
        w.put(bx, 137, bz, f"{BANNER_GF}[facing={face},part=middle]")
        w.put(bx, 136, bz, f"{BANNER_GF}[facing={face},part=bottom]")

    # Flush wall sconces
    for sx, sy, sz, face in (
        (-48, 136, -2, "east"), (-48, 136, 2, "east"),
        (-26, 136, -2, "west"), (-26, 136, 2, "west"),
        (-35, 136, -11, "south"), (-39, 136, 11, "north"),
    ):
        if w.get(sx, sy, sz) == "minecraft:air":
            w.put(sx, sy, sz, f"{SCONCE}[facing={face}]")

    # Central chandelier (clean air Y=138..141 up to gold medallion Y=142!)
    w.put(CX, 137, CZ, f"{CHANDELIER}[grand=false]")

    # Warm overhead light lattice (Y=136 -> min BlockLight >= 10 across Girls' Dorm!)
    for lx in range(CX - 10, CX + 11, 2):
        for lz in range(-10, 11, 2):
            if _in_chamber(lx, lz) and ((lx - CX) + lz) % 4 == 0 and w.get(lx, 136, lz) == "minecraft:air":
                w.put(lx, 136, lz, "minecraft:light[level=15]")

    portraits = 0
    for tx, ty, tz, face, var, wb, hb in (
        (-26, 136, -3, "west", "hogwarts_core:witch_portrait_1", 1, 2),
        (-35, 136, 11, "north", "hogwarts_core:fawkes_phoenix", 2, 3),
    ):
        if _can_hang_painting(w, tx, ty, tz, face, wb, hb):
            w.add_painting(tx, ty, tz, face, var)
            portraits += 1
    return len(beds), portraits


def _build_boys_dormitory_level2(w: WorldBuilder) -> tuple[int, int]:
    """Level 2 (Y=144 floor, Y=153 ceiling) — 2nd Dorm Floor: BOYS' DORMITORY!
    Harry, Ron, Neville, Seamus & Dean — reached directly from Turret B (24 steps, 2 full turns).
    """
    _fill_chamber_floor_and_ceiling(w, Y_BOYS_FLOOR, Y_BOYS_CEIL, rug_r=6.4)

    # Tall Narrow Gothic Windows (W, E, N, S) overlooking the Black Lake & castle grounds! Curtains on SOLID piers (±2)!
    _carve_ortho_window(w, "west", 0, 146, 150, "minecraft:light_blue_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "west", -48, -2, 2, 150)
    _carve_ortho_window(w, "east", 0, 146, 150, "minecraft:light_blue_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "east", -26, -2, 2, 150)
    _carve_ortho_window(w, "north", -37, 146, 150, "minecraft:light_blue_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "north", -11, -39, -35, 150)
    _carve_ortho_window(w, "south", -37, 146, 150, "minecraft:light_blue_stained_glass_pane", half_w=1)
    _place_flush_curtains(w, "south", 11, -39, -35, 150)

    # 5 True Four-Poster Scarlet-and-Gold Canopy Beds (mirrored clear of Turret B SW archway!)
    beds = [
        (-47, 145, -4, "west",  (0, -1)),   # West-North bay
        (-47, 145,  4, "west",  (0,  1)),   # West-South bay
        (-33, 145,  10, "south", (1, 0)),   # South-East bay
        (-41, 145, -10, "north", (-1, 0)),  # North-West bay
        (-27, 145, -4, "east",  (0, -1)),   # East-North bay
    ]
    for fx, fy, fz, face, ns in beds:
        _place_four_poster_bed(w, fx, fy, fz, face, nightstand_side=ns)

    # Canonical central cast-iron stove warming Harry & Ron's top turret room!
    _place_central_stove(w, Y_BOYS_FLOOR, Y_BOYS_CEIL)

    # Wizard Chess / Homework Table near the East window + flush bookshelves
    for z in (4, 5):
        for y in range(145, 150):
            w.put(-26, y, z, "minecraft:bookshelf")
    w.put(-34, 145, 0, _oak_table("north"))
    w.put(-34, 146, 0, "supplementaries:checker_block")
    w.put(-34, 145, -1, "another_furniture:dark_oak_chair[facing=south,tucked=false,variant=1]")
    w.put(-34, 145, 1, "another_furniture:dark_oak_chair[facing=north,tucked=false,variant=1]")

    # 2 Tall Gryffindor Banners flush on solid North/South piers (clear of all 5 bed canopies!)
    for bx, bz, face in ((-32, -11, "south"), (-42, 11, "north")):
        w.put(bx, 150, bz, f"{BANNER_GF}[facing={face},part=top]")
        w.put(bx, 149, bz, f"{BANNER_GF}[facing={face},part=middle]")
        w.put(bx, 148, bz, f"{BANNER_GF}[facing={face},part=bottom]")

    # Flush wall sconces
    for sx, sy, sz, face in (
        (-48, 147, -2, "east"), (-48, 147, 2, "east"),
        (-26, 147, -2, "west"), (-26, 147, 2, "west"),
        (-35, 147, 11, "north"), (-39, 147, -11, "south"),
    ):
        if w.get(sx, sy, sz) == "minecraft:air":
            w.put(sx, sy, sz, f"{SCONCE}[facing={face}]")

    # Central chandelier (clean air Y=149..152 up to gold medallion Y=153!)
    w.put(CX, 148, CZ, f"{CHANDELIER}[grand=false]")

    # Warm overhead light lattice (Y=148 -> min BlockLight >= 10 across Boys' Dorm!)
    for lx in range(CX - 10, CX + 11, 2):
        for lz in range(-10, 11, 2):
            if _in_chamber(lx, lz) and ((lx - CX) + lz) % 4 == 0 and w.get(lx, 148, lz) == "minecraft:air":
                w.put(lx, 148, lz, "minecraft:light[level=15]")

    portraits = 0
    for tx, ty, tz, face, var, wb, hb in (
        (-26, 148, 3, "west", "hogwarts_core:quidditch_skies", 3, 2),
        (-35, 148, -11, "south", "hogwarts_core:golden_snitch", 2, 2),
        (-33, 148, -11, "south", "hogwarts_core:phoenix_flame", 1, 2),
        (-26, 147, -3, "west", "hogwarts_core:grimoire_spells", 1, 2),
    ):
        if _can_hang_painting(w, tx, ty, tz, face, wb, hb):
            w.add_painting(tx, ty, tz, face, var)
            portraits += 1
    return len(beds), portraits


def build_gryffindor_tower(w: WorldBuilder) -> dict:
    """Master entrypoint for canonical Object #4: Gryffindor Tower."""
    print("\n=== OBJECT #4: Gryffindor Tower (Canonical Books & Films Rebuild) ===")
    print("  [4.1] Building octagonal-interior tower shell, cliff base, 2 East bartizans & conical spire...")
    _build_exterior_shell_and_spire(w)
    print("  [4.2] Building vaulted Fat Lady entry passage & round portrait hole...")
    _build_entry_passage_from_fat_lady(w)
    print("  [4.3] Building Level 0: Gryffindor Common Room (Y=120..131)...")
    cr_stats = _build_common_room_level0(w)
    print("  [4.4] Building Level 1: Girls' Dormitory (Y=132..142) & Level 2: Boys' Dormitory (Y=144..153)...")
    g_beds, g_port = _build_girls_dormitory_level1(w)
    b_beds, b_port = _build_boys_dormitory_level2(w)
    print("  [4.5] Building 2 real 6x6 exterior spiral staircase turrets (Turret A->Girls, Turret B->Boys)...")
    # Build spiral turrets AFTER interior floors/walls so chamber archways stay cleanly open & Turret B stays sealed at Y=132!
    _build_spiral_turret(w, x0=-48, z0=-11, y_start=Y_CR_FLOOR, y_end=Y_GIRLS_FLOOR, mirror_south=False, top_cap_y=142)
    _build_spiral_turret(w, x0=-48, z0=10, y_start=Y_CR_FLOOR, y_end=Y_BOYS_FLOOR, mirror_south=True, top_cap_y=153)
    return {
        "gryffindor_beds": g_beds + b_beds,
        "gryffindor_girls_beds": g_beds,
        "gryffindor_boys_beds": b_beds,
        "gryffindor_portraits": cr_stats["gryffindor_portraits"] + g_port + b_port,
        "gryffindor_height_range": "Y=44..195",
    }
