"""Master 1:1 Hogwarts World Builder (Forge 1.20.1 — Canonical Variant A, Z-mirrored).

Builds Objects #1–3 and reflects them onto the canonical Variant A coordinate frame
(z_new = -z_old: Black Lake South +Z, Forbidden Forest West -X, Hogsmeade NE -Z/+X):
  - Object #1 (APPROVED + AUDIT HARDENED): Grand Staircase Tower (X -22..+22, Z -22..+22, Y 38..186)
  - Object #2 (APPROVED): Entrance Hall & Great Hall (X -20..+20, Z +21..+116, Y 30..126)
  - Object #3 (IN REVIEW): Boathouse (X -14..+14, Z +126..+152), Black Lake (1024x896, Z -64..+832) & Cliffside Ascent

Includes comprehensive POST-MIRROR automated audit verification:
  - 64/64 walking BFS route proof from spawn (28,64,+32) -> Fat Lady (-17,120,0) across ALL 2^6 stair states!
  - Exact walking BFS step count from Boathouse West Quay (-8,37,+140) -> Spawn (28,64,+32)!
  - 1 single connected perimeter gallery ring on EVERY floor 1..7 (0 transverse wall barricades!)
  - 0 moving staircase collisions across all 6 Create bearings (0 deg & 90 deg CCW after Z-mirror!)
  - 100% of paintings pass HangingEntity.survives() check after Z-mirror!
  - 100% of BlockEntity links (18 switches -> 6 controllers -> bearing/gearshift/motor/treads/safety gates)!
  - 0 disconnected glass panes or chandelier iron bars, 0 roof corner gaps!
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from anvil_writer import WorldBuilder, parse_blockstate
from boathouse_and_lake import HAGRID_LANTERN, build_boathouse_and_black_lake
from gryffindor_tower import build_gryffindor_tower
from grand_staircase_tower import (
    PORTRAIT_CATALOG,
    _can_hang_painting,
    build_all_moving_staircases,
    build_ceremonial_ground_stair,
    build_cliff_and_lake,
    build_foyer_and_floor_landmarks,
    build_interior_shell_and_galleries,
    build_tower_exterior,
    hang_gallery_portraits,
    verify_zero_stair_collisions,
)
from great_hall import build_entrance_hall_and_great_hall


def verify_mirrored_stair_envelopes(w: WorldBuilder, stair_envelopes_m: list[tuple[set, set]]) -> None:
    """Verify 0 collisions with fixed blocks AND verify each mirrored pos_b equals CCW 90 deg rotation of pos_a."""
    verify_zero_stair_collisions(w, stair_envelopes_m)
    for i, (pos_a, pos_b) in enumerate(stair_envelopes_m, 1):
        px = -9 if (i - 1) % 2 == 0 else 9
        pz = 9 if (i - 1) % 2 == 0 else -9
        expected_b = {(px + (mz - pz), my, pz - (mx - px)) for (mx, my, mz) in pos_a}
        if expected_b != pos_b:
            diff_a = len(expected_b - pos_b)
            diff_b = len(pos_b - expected_b)
            raise RuntimeError(f"Mirrored staircase #{i} CCW 90 deg mismatch: missing={diff_a}, extra={diff_b}")
    print("  [OK] Post-mirror CCW 90 deg envelope math verified for all 6 staircases!")


def verify_all_64_walking_routes_canonical(w: WorldBuilder, stair_envelopes_m: list[tuple[set, set]]) -> None:
    """Independently prove by BFS on the canonical +Z world that:
    1) Every gallery floor 1..7 is ONE single connected perimeter ring (0 corner barricades!)
    2) A walking player (no flight, no jumping!) can walk from spawn (28,64,+32) to the Fat Lady
       (-17,120,0) across ALL 64 combinations (2^6) of moving staircase positions!
    """
    blocks = dict(w.blocks)
    all_pos_a = set()
    for pos_a, _ in stair_envelopes_m:
        all_pos_a.update(pos_a)

    static = {p: v.split("[", 1)[0] for p, v in blocks.items() if p not in all_pos_a}
    avoid = {
        (math.floor(float(e["Pos"][0])), math.floor(float(e["Pos"][1])) - 1, math.floor(float(e["Pos"][2])))
        for e in w.entities if str(e["id"]) == "minecraft:armor_stand"
    }

    walkable_floors = {
        "minecraft:dark_oak_planks", "minecraft:spruce_planks", "minecraft:red_wool",
        "minecraft:yellow_terracotta", "minecraft:polished_andesite", "minecraft:polished_deepslate",
        "create:cut_limestone_bricks", "hogwarts_core:hogwarts_limestone_carved",
        "minecraft:stone_bricks", "hogwarts_core:hogwarts_limestone",
    }
    passable_feet = {"", "minecraft:red_carpet", "hogwarts_core:stair_safety_gate"}

    def ok(x: int, y: int, z: int) -> bool:
        return (
            (x, y, z) not in avoid
            and static.get((x, y + 1, z), "") in passable_feet
            and static.get((x, y + 2, z), "") == ""
        )

    def walk(x: int, y: int, z: int) -> bool:
        return static.get((x, y, z), "") in walkable_floors and ok(x, y, z)

    def link(adj: dict, a: tuple, b: tuple) -> None:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    adj: dict[tuple[int, int, int], set] = {}
    for f in range(8):
        y = 64 + 8 * f
        loz = -17
        hix = 17 if f else 30
        hiz = 17 if f else 36
        reg = {
            (x, y, z)
            for x in range(-17, hix + 1)
            for z in range(loz, hiz + 1)
            if walk(x, y, z)
        }
        if f >= 1:
            gal = {p for p in reg if max(abs(p[0]), abs(p[2])) >= 14}
            rem = set(gal)
            comps = 0
            while rem:
                comps += 1
                q = [rem.pop()]
                while q:
                    cx, cy, cz = q.pop()
                    for nb in ((cx + 1, cy, cz), (cx - 1, cy, cz), (cx, cy, cz + 1), (cx, cy, cz - 1)):
                        if nb in rem:
                            rem.remove(nb)
                            q.append(nb)
            if comps != 1:
                raise RuntimeError(f"Canonical gallery floor {f} (Y={y}) is split into {comps} disconnected components!")
        for x, _, z in reg:
            adj[(x, y, z)] = reg & {(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1)}

    # Mirrored pivot decks for all 6 stairs: even at (-9, +9), odd at (+9, -9)
    for i in range(6):
        py = 72 + i * 8
        px = -9 if i % 2 == 0 else 9
        pz = 9 if i % 2 == 0 else -9
        for x in range(px - 1, px + 2):
            for z in range(pz - 1, pz + 2):
                adj.setdefault((x, py, z), set())
        for x in range(px - 1, px + 2):
            for z in range(pz - 1, pz + 2):
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nb = (x + dx, py, z + dz)
                    if nb in adj:
                        link(adj, (x, py, z), nb)

    # Mirrored ceremonial ground staircase (Y=64 -> Y=72, rising toward -Z)
    rise = [(0, 64, -5)] + [(0, y, -(y - 59)) for y in range(65, 73)] + [(0, 72, -14)]
    for p, q in zip(rise, rise[1:]):
        link(adj, p, q)

    start = (28, 64, 32)
    goal = (-17, 120, 0)
    passed = 0
    for state in itertools.product((0, 1), repeat=6):
        sim = {k: set(v) for k, v in adj.items()}
        for i, ang in enumerate(state):
            py = 72 + i * 8
            px = -9 if i % 2 == 0 else 9
            pz = 9 if i % 2 == 0 else -9
            # Even (SW pivot): east (1,0) <-> north (0,-1); Odd (NE pivot): west (-1,0) <-> south (0,1)
            dx, dz = ((1, 0), (0, -1))[ang]
            if i % 2 == 1:
                dx, dz = -dx, -dz
            route = (
                [(px + dx, py, pz + dz)]
                + [(px + k * dx, py + k - 1, pz + k * dz) for k in range(2, 10)]
                + [(px + 10 * dx, py + 8, pz + 10 * dz)]
            )
            for p, q in zip(route, route[1:]):
                link(sim, p, q)
        q = deque([start])
        seen = {start}
        found = False
        while q:
            cur = q.popleft()
            if cur == goal:
                found = True
                break
            for nb in sim.get(cur, ()):
                if nb not in seen:
                    seen.add(nb)
                    q.append(nb)
        if found:
            passed += 1

    if passed != 64:
        raise RuntimeError(f"Canonical BFS route check FAILED: only {passed}/64 stair configurations reachable!")
    print("  [OK] Canonical post-mirror BFS audit: 7/7 single-ring galleries, 64/64 routes Spawn (28,64,+32) -> Fat Lady!")


def verify_boathouse_and_ascent_canonical(w: WorldBuilder) -> int:
    """Verify canonical post-mirror landmarks, walkways, Fat Lady orientation, and Boathouse->Spawn BFS."""
    assert w.get(8, 39, 136) == HAGRID_LANTERN, f"Missing mirrored Hagrid's Lantern at (8, 39, 136): {w.get(8, 39, 136)}"
    assert "sorting_hat" in w.get(0, 68, 99), f"Missing mirrored Sorting Hat at (0, 68, 99): {w.get(0, 68, 99)}"
    assert "owl_lectern" in w.get(0, 67, 102) and "owl_lectern" in w.get(0, 68, 102), "Missing mirrored 2-block Owl Lectern at (0, 67..68, 102)"

    # Great Hall processional aisle X=0, Z=+20..+95
    for z in range(20, 96):
        for y in (65, 66, 67):
            b = w.get(0, y, z)
            if b != "minecraft:air":
                raise RuntimeError(f"Mirrored processional aisle obstructed at {(0, y, z)}: {b}")

    # Front Entrance arrival path X=+1..+32, Z=+32
    for x in range(1, 33):
        for y in (65, 66, 67):
            b = w.get(x, y, 32)
            if b != "minecraft:air":
                raise RuntimeError(f"Mirrored Front Entrance obstructed at {(x, y, 32)}: {b}")

    # Fat Lady 3x4 orientation check: viewer looking West at facing=east sees Z=+1 on LEFT (part_u=0) and Z=-1 on RIGHT (part_u=2)
    fl_left = parse_blockstate(w.get(-18, 121, 1))[1]
    fl_mid = parse_blockstate(w.get(-18, 121, 0))[1]
    fl_right = parse_blockstate(w.get(-18, 121, -1))[1]
    assert fl_left.get("part_u") == "0" and fl_mid.get("part_u") == "1" and fl_right.get("part_u") == "2", (
        f"Fat Lady part_u flipped incorrectly: Z+1={fl_left}, Z0={fl_mid}, Z-1={fl_right}"
    )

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

    start = (-8, 37, 140)
    goal = (28, 64, 32)
    assert is_walkable(*start), f"Mirrored Boathouse West Quay blocked: {start}"
    assert is_walkable(*goal), f"Mirrored Courtyard Spawn blocked: {goal}"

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
            if nx < -14 or nx > 34 or nz < 24 or nz > 152:
                continue
            for dy in (-1, 0, 1):
                ny = cy + dy
                if ny < 36 or ny > 66:
                    continue
                np_ = (nx, ny, nz)
                if np_ not in seen and is_walkable(nx, ny, nz):
                    hi_y = max(cy, ny)
                    if w.get(cx, hi_y + 2, cz) == "minecraft:air" or dy == 0:
                        seen.add(np_)
                        q.append((np_, dist + 1))

    if steps_taken is None:
        raise RuntimeError("Canonical BFS FAILED: Boathouse (-8,37,+140) -> Spawn (28,64,+32) unreachable!")
    print(f"  [OK] Canonical Boathouse -> Cliff Stairs -> Spawn walkable on foot ({steps_taken} steps), landmarks & Fat Lady OK!")
    return steps_taken


def verify_paintings_and_be_links(w: WorldBuilder, painting_sizes: dict[str, tuple[int, int]]) -> int:
    """Verify 100% of mirrored paintings survive and all BE links/directions/safety gates are exact."""
    fcode_to_name = {0: "south", 1: "west", 2: "north", 3: "east"}
    paintings = [e for e in w.entities if str(e["id"]) == "minecraft:painting"]
    bad_paintings = []
    for p in paintings:
        var = str(p["variant"])
        tx, ty, tz = int(p["TileX"]), int(p["TileY"]), int(p["TileZ"])
        facing = fcode_to_name[int(p["facing"])]
        wb, hb = painting_sizes.get(var, (1, 1))
        if not _can_hang_painting(w, tx, ty, tz, facing, wb, hb):
            bad_paintings.append((var, tx, ty, tz, facing, wb, hb))
    if bad_paintings:
        raise RuntimeError(f"Mirrored painting survival check FAILED ({len(bad_paintings)}): {bad_paintings[:5]}")

    # Check BE coordinates match dict keys
    controllers = {}
    switches = 0
    for (bx, by, bz), be in w.block_entities.items():
        if int(be["x"]) != bx or int(be["y"]) != by or int(be["z"]) != bz:
            raise RuntimeError(f"BE key/coord mismatch at {(bx, by, bz)}: {(int(be['x']), int(be['y']), int(be['z']))}")
        if str(be["id"]) == "hogwarts_core:stair_controller":
            controllers[(bx, by, bz)] = be
    if len(controllers) != 6:
        raise RuntimeError(f"Expected 6 stair_controllers, got {len(controllers)}")

    # Check all brass_stair_switches point to valid stair_controllers
    for (bx, by, bz), be in w.block_entities.items():
        if str(be["id"]) == "hogwarts_core:brass_stair_switch":
            switches += 1
            tgt = (int(be["TargetX"]), int(be["TargetY"]), int(be["TargetZ"]))
            if tgt not in controllers:
                raise RuntimeError(f"Switch at {(bx, by, bz)} points to missing controller {tgt}")

    # Check each controller -> bearing / gearshift (FORWARD first!) / motor / docked treads / safety gates
    dir_step = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}
    dir_side = {"east": (0, 1), "west": (0, -1), "south": (-1, 0), "north": (1, 0)}
    for (cx, cy, cz), ctrl in controllers.items():
        px = cx + int(ctrl["PivotDx"])
        py = cy + int(ctrl["PivotDy"])
        pz = cz + int(ctrl["PivotDz"])
        dir_a = str(ctrl["DirA"])
        dir_b = str(ctrl["DirB"])
        brg = w.block_entities.get((px, py - 1, pz))
        gs = w.block_entities.get((px, py - 2, pz))
        mot = w.block_entities.get((px, py - 3, pz))
        if not brg or str(brg["id"]) != "create:mechanical_bearing":
            raise RuntimeError(f"Missing bearing at {(px, py - 1, pz)}")
        if not gs or str(gs["id"]) != "create:sequenced_gearshift":
            raise RuntimeError(f"Missing gearshift at {(px, py - 2, pz)}")
        if not mot or str(mot["id"]) != "create:motor":
            raise RuntimeError(f"Missing motor at {(px, py - 3, pz)}")
        turn_mods = [str(ins["Modifier"]) for ins in gs["Instructions"] if str(ins.get("Type", "")) == "TURN_ANGLE"]
        if turn_mods != ["FORWARD", "BACK"]:
            raise RuntimeError(f"Gearshift at {(px, py - 2, pz)} expected TURN_ANGLE ['FORWARD', 'BACK'], got {turn_mods}")

        # Verify 3 docked treads at DirA (dx=9, y=py+8)
        adx, adz = dir_step[dir_a]
        asx, asz = dir_side[dir_a]
        for k in (-1, 0, 1):
            tx, ty, tz = px + adx * 9 + asx * k, py + 8, pz + adz * 9 + asz * k
            if "carpeted_limestone_stair" not in w.get(tx, ty, tz):
                raise RuntimeError(f"Missing docked tread for DirA={dir_a} at {(tx, ty, tz)}: {w.get(tx, ty, tz)}")
        # Verify safety gates: open=true at DirA, open=false at DirB (dx=10, y=py+9)
        for dname, want_open in ((dir_a, "true"), (dir_b, "false")):
            ddx, ddz = dir_step[dname]
            dsx, dsz = dir_side[dname]
            for k in (-1, 0, 1):
                gx, gy, gz = px + ddx * 10 + dsx * k, py + 9, pz + ddz * 10 + dsz * k
                bname, props = parse_blockstate(w.get(gx, gy, gz))
                if bname != "hogwarts_core:stair_safety_gate" or props.get("open") != want_open:
                    raise RuntimeError(f"Safety gate mismatch at {(gx, gy, gz)} ({dname}): got {bname}[{props}], want open={want_open}")

    print(f"  [OK] Post-mirror entity & BE audit: {len(paintings)}/{len(paintings)} paintings valid, {switches} switches -> 6 controllers -> Create bearing/gearshift/gates OK!")
    # Verify single canonical set of 4 House Point Hourglasses in Entrance Hall (0 duplicates in Tower foyer!)
    # (Plus 1 decorative Gryffindor hourglass inside the Floor 7 passage behind Fat Lady at (-24, 122, +2))
    hg_ground = [p for p, v in w.blocks.items() if v.endswith("_hourglass") and p[1] < 80]
    hg_tower_foyer = [p for p in hg_ground if -22 <= p[2] <= 22]
    assert len(hg_ground) == 4 and len(hg_tower_foyer) == 0, f"Expected 4 Entrance Hall hourglasses & 0 in Tower foyer, got ground={hg_ground}"
    print(f"  [OK] Canonical House Point Hourglasses check: 4/4 in Entrance Hall, 0 duplicates in Tower foyer!")
    return len(paintings)


def verify_connections_and_roof(w: WorldBuilder) -> None:
    """Verify 0 disconnected stained-glass panes/iron bars and 0 corner roof gaps above vault!"""
    bad_panes = 0
    bad_bars = 0
    for (x, y, z), spec in w.blocks.items():
        if "_stained_glass_pane" in spec and "east=false,north=false,south=false,west=false" in spec:
            bad_panes += 1
        if spec.startswith("minecraft:iron_bars") and "east=false,north=false,south=false,west=false" in spec:
            bad_bars += 1
    if bad_panes > 0 or bad_bars > 0:
        raise RuntimeError(f"Disconnected blocks remain: panes={bad_panes}, iron_bars={bad_bars}")
    for x in range(-20, 21):
        for z in range(-20, 21):
            if w.get(x, 143, z) == "minecraft:air":
                raise RuntimeError(f"Missing tower roof corner deck at {(x, 143, z)}")
    # Verify 0 window-shaft floor holes at depth=18 across all 8 Tower floors!
    win_holes = []
    for fy in (64, 72, 80, 88, 96, 104, 112, 120):
        for u in range(-17, 18):
            for x, z in ((u, -18), (u, 18), (-18, u), (18, u)):
                if w.get(x, fy, z) == "minecraft:air" and w.get(x, fy + 1, z) == "minecraft:air":
                    win_holes.append((x, fy, z))
    if win_holes:
        raise RuntimeError(f"Window-shaft floor holes detected ({len(win_holes)}): {win_holes[:10]}")
    # Verify 0 staircase 3x3 outer-corner floor holes & ROTATE_NEVER_PLACE (ScrollValue=2) on all 6 bearings!
    corner_holes = []
    bad_bearings = []
    for px, y0, pz in ((-9, 72, 9), (9, 80, -9), (-9, 88, 9), (9, 96, -9), (-9, 104, 9), (9, 112, -9)):
        xs = range(-13, -10) if px < 0 else range(11, 14)
        zs = range(11, 14) if pz > 0 else range(-13, -10)
        for x in xs:
            for z in zs:
                if w.get(x, y0, z) == "minecraft:air":
                    corner_holes.append((x, y0, z))
        brg = w.block_entities.get((px, y0 - 1, pz))
        if not brg or int(brg.get("ScrollValue", -1)) != 2:
            bad_bearings.append(((px, y0 - 1, pz), brg.get("ScrollValue") if brg else None))
    if corner_holes:
        raise RuntimeError(f"Staircase outer-corner floor holes detected ({len(corner_holes)}): {corner_holes[:10]}")
    if bad_bearings:
        raise RuntimeError(f"Bearings not set to ROTATE_NEVER_PLACE (ScrollValue=2): {bad_bearings}")
    print("  [OK] Connections & roof audit: 0 disconnected glass panes, 0 disconnected iron bars, 0 roof corner gaps, 0 window floor holes, 0 stair corner holes, 6/6 bearings ROTATE_NEVER_PLACE!")


def verify_aquatic_mobs_safe(w: WorldBuilder) -> int:
    """Assert ZERO aquatic mobs spawn outside pure minecraft:water[level=0] 3x3x3 envelopes."""
    aq_ids = {"minecraft:salmon", "minecraft:cod", "minecraft:squid", "minecraft:glow_squid", "minecraft:axolotl", "minecraft:turtle"}
    bad = []
    total = 0
    for e in w.entities:
        eid = str(e["id"])
        if eid not in aq_ids:
            continue
        total += 1
        ix, iy, iz = math.floor(float(e["Pos"][0])), math.floor(float(e["Pos"][1])), math.floor(float(e["Pos"][2]))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nb = w.get(ix + dx, iy + dy, iz + dz)
                    if nb != "minecraft:water[level=0]":
                        bad.append((eid, (ix, iy, iz), (ix + dx, iy + dy, iz + dz), nb))
                        break
                else:
                    continue
                break
            else:
                continue
            break
    if bad:
        raise RuntimeError(f"Unsafe aquatic mobs detected ({len(bad)}/{total}): {bad[:8]}")
    print(f"  [OK] Aquatic safety audit: {total}/{total} aquatic mobs strictly inside 3x3x3 pure water!")
    return total


def verify_lighting_and_chandeliers(w: WorldBuilder) -> dict:
    """Verify ZERO clunky slab chandeliers or broken decorative_blocks:chain remain,
    flat enchanted_ceiling at Y=93 with exact 1 master BE, ALL 4 custom lighting blocks have BEs,
    and 3D Minecraft BlockLight BFS meets minimum thresholds across all 7 zones!
    """
    # 0. Assert 0 broken decorative_blocks:chain blocks remain anywhere
    bad_chains = [p for p, v in w.blocks.items() if v.startswith("decorative_blocks:chain")]
    if bad_chains:
        raise RuntimeError(f"Broken decorative_blocks:chain remnants remain ({len(bad_chains)}): {bad_chains[:8]}")

    # 0b. Assert flat enchanted_ceiling at Y=93 + exact 1 master BE at (0, 93, 78)
    sky_blocks = [(p, v) for p, v in w.blocks.items() if v.startswith("hogwarts_core:enchanted_ceiling")]
    non_flat_sky = [p for p, _ in sky_blocks if p[1] != 93]
    if non_flat_sky:
        raise RuntimeError(f"Non-flat enchanted_ceiling blocks detected ({len(non_flat_sky)}): {non_flat_sky[:8]}")
    sky_bes = [p for p, be in w.block_entities.items() if str(be.get("id", "")) == "hogwarts_core:enchanted_ceiling"]
    if sky_bes != [(0, 93, 78)]:
        raise RuntimeError(f"Expected exact 1 enchanted_ceiling master BE at (0, 93, 78), got {sky_bes}")
    # 0c. Assert ZERO beams/planks/supports/obstructions beneath the Great Hall Enchanted Sky (X=-14..14, Y=82..92, Z=45..111)
    sky_allowed = {"minecraft:air", "hogwarts_core:floating_candle", "minecraft:light"}
    sky_obstructions = []
    for x in range(-14, 15):
        for y in range(82, 93):
            for z in range(45, 112):
                spec = w.get(x, y, z)
                if spec.split("[", 1)[0] not in sky_allowed:
                    sky_obstructions.append(((x, y, z), spec))
    if sky_obstructions:
        raise RuntimeError(f"Great Hall sky obstructed by {len(sky_obstructions)} blocks below Y=93: {sky_obstructions[:10]}")
    # 0d. Assert Grand Staircase Tower flat bright limestone ceiling at Y=136 (-17..+17) + clear chandelier mount!
    tower_ceil_allowed = {"create:cut_limestone_bricks", "hogwarts_core:hogwarts_limestone_carved", "minecraft:gold_block"}
    tower_ceil_bad = []
    for x in range(-17, 18):
        for z in range(-17, 18):
            spec = w.get(x, 136, z)
            if spec.split("[", 1)[0] not in tower_ceil_allowed:
                tower_ceil_bad.append(((x, 136, z), spec))
    if tower_ceil_bad:
        raise RuntimeError(f"Grand Staircase Tower Y=136 ceiling invalid ({len(tower_ceil_bad)}): {tower_ceil_bad[:10]}")
    if w.get(0, 130, 0) != "hogwarts_core:hogwarts_chandelier[grand=true]":
        raise RuntimeError(f"Grand Staircase Tower chandelier missing at (0,130,0): {w.get(0, 130, 0)}")
    for cy in range(131, 136):
        if w.get(0, cy, 0) != "minecraft:air":
            raise RuntimeError(f"Grand Staircase Tower chandelier chain path obstructed at (0,{cy},0): {w.get(0, cy, 0)}")
    print(f"  [OK] Flat Enchanted Sky audit: {len(sky_blocks)} blocks all at Y=93, 1 master BE at (0, 93, 78), 0 beams underneath, 0 broken chains!")
    print("  [OK] Grand Staircase Tower flat limestone ceiling audit: 35x35 solid at Y=136, gold rosette (0,136,0), clear chandelier chain Y=131..135!")
    # 1. No dark_oak_slab chandelier remnants
    slab_remnants = []
    for x in range(-4, 5):
        for z in range(24, 41):
            if w.get(x, 77, z).startswith("minecraft:dark_oak_slab"):
                slab_remnants.append((x, 77, z))
    for x in range(-4, 5):
        for z in range(-4, 5):
            if w.get(x, 134, z).startswith("minecraft:dark_oak_slab"):
                slab_remnants.append((x, 134, z))
    if slab_remnants:
        raise RuntimeError(f"Clunky dark_oak_slab chandelier remnants remain: {slab_remnants[:8]}")

    # 2. Verify all 4 custom lighting blocks present & 100% BE-backed
    custom_lights = {
        "hogwarts_core:hogwarts_chandelier": 0,
        "hogwarts_core:gothic_candelabra": 0,
        "hogwarts_core:courtyard_brazier": 0,
        "hogwarts_core:hogwarts_wall_sconce": 0,
    }
    missing_be = []
    for pos, spec in w.blocks.items():
        bn = spec.split("[", 1)[0]
        if bn in custom_lights:
            custom_lights[bn] += 1
            be = w.block_entities.get(pos)
            if be is None or str(be.get("id", "")) != bn:
                missing_be.append((pos, bn))
    if missing_be:
        raise RuntimeError(f"Custom lighting blocks missing BE: {missing_be[:8]}")
    for bn, cnt in custom_lights.items():
        if cnt == 0:
            raise RuntimeError(f"Expected >0 instances of {bn}, got 0!")

    # 3. 3D Minecraft BlockLight BFS over castle + boathouse region
    LIGHT_EMIT = {
        "hogwarts_core:hogwarts_chandelier": 15,
        "hogwarts_core:gothic_candelabra": 15,
        "hogwarts_core:courtyard_brazier": 15,
        "hogwarts_core:hogwarts_wall_sconce": 15,
        "hogwarts_core:floating_candle": 15,
        "hogwarts_core:hagrid_lantern": 15,
        "hogwarts_core:enchanted_ceiling": 9,
        "hogwarts_core:owl_lectern": 6,
        "hogwarts_core:brass_stair_switch": 6,
        "decorative_blocks:brazier": 15,
        "decorative_blocks:chandelier": 15,
        "supplementaries:sconce_wall": 14,
        "supplementaries:sconce_wall_nether_brass": 14,
        "supplementaries:candle_holder": 9,
        "supplementaries:candle_holder_yellow": 9,
        "supplementaries:candle_holder_red": 9,
        "supplementaries:candle_holder_blue": 9,
        "supplementaries:candle_holder_green": 9,
        "amendments:wall_lantern": 15,
        "minecraft:lantern": 15,
        "minecraft:glowstone": 15,
        "minecraft:torch": 14,
        "minecraft:wall_torch": 14,
        "minecraft:sea_lantern": 15,
        "minecraft:shroomlight": 15,
        "minecraft:campfire": 15,
    }
    opaque_kw = (
        "limestone", "bricks", "planks", "stone", "deepslate", "wood", "log",
        "wool", "terracotta", "andesite", "granite", "diorite", "cobblestone",
        "wainscot", "gold_block", "iron_block", "bookshelf", "dirt", "grass_block",
        "gravel", "sand", "obsidian", "copper", "quartz", "clay",
    )
    def is_transparent(spec: str) -> bool:
        if spec == "minecraft:air":
            return True
        bn = spec.split("[", 1)[0]
        if bn in ("minecraft:light", "minecraft:water", "minecraft:iron_bars", "minecraft:stone_brick_wall", "minecraft:dark_oak_fence", "create:ornate_iron_window"):
            return True
        if any(k in bn for k in ("_slab", "_stair", "_carpet", "candle", "lantern", "sconce", "brazier", "chandelier", "chain", "glass", "banner", "flag", "bench", "chair", "table", "sofa", "platter", "lectern", "hat", "goblet", "cake", "pancake", "switch", "bar_panel", "hourglass", "safety_gate", "campfire", "support", "beam")):
            return True
        return not any(k in bn for k in opaque_kw)

    def in_box(x: int, y: int, z: int) -> bool:
        return -20 <= x <= 40 and 35 <= y <= 82 and -20 <= z <= 160

    light: dict[tuple[int, int, int], int] = {}
    q = deque()
    for (x, y, z), spec in w.blocks.items():
        if not in_box(x, y, z):
            continue
        bn, props = parse_blockstate(spec)
        if bn == "minecraft:light":
            lv = int(props.get("level", "15"))
        else:
            lv = LIGHT_EMIT.get(bn, 0)
        if lv > 0 and light.get((x, y, z), 0) < lv:
            light[(x, y, z)] = lv
            q.append(((x, y, z), lv))

    while q:
        (x, y, z), lv = q.popleft()
        if lv <= 1:
            continue
        nlv = lv - 1
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            nx, ny, nz = x + dx, y + dy, z + dz
            if not in_box(nx, ny, nz):
                continue
            if not is_transparent(w.get(nx, ny, nz)):
                continue
            if light.get((nx, ny, nz), 0) < nlv:
                light[(nx, ny, nz)] = nlv
                q.append(((nx, ny, nz), nlv))

    light_failures = []
    def check_zone(name: str, xr, zr, y_feet: int, min_req: int) -> dict:
        vals = []
        dark = []
        for x in xr:
            for z in zr:
                floor = w.get(x, y_feet - 1, z)
                feet = w.get(x, y_feet, z)
                if floor != "minecraft:air" and "water" not in floor and feet == "minecraft:air":
                    lv = light.get((x, y_feet, z), 0)
                    vals.append(lv)
                    if lv < min_req:
                        dark.append((x, z, lv))
        mn = min(vals) if vals else 0
        avg = round(sum(vals) / len(vals), 2) if vals else 0.0
        mx = max(vals) if vals else 0
        print(f"    [LIGHT] {name}: walkable={len(vals)}, min={mn}, avg={avg}, max={mx}, below_{min_req}={len(dark)}")
        if dark:
            print(f"      -> dark sample: {dark[:16]}")
            light_failures.append(f"{name}: {len(dark)} dark tiles (<{min_req}), sample={dark[:8]}")
        return {"walkable": len(vals), "min": mn, "avg": avg, "max": mx}

    spawn_lv = light.get((28, 65, 32), 0)
    print(f"    [LIGHT] Spawn (28,65,32): BlockLight={spawn_lv}")
    if spawn_lv < 11:
        light_failures.append(f"Spawn BlockLight too low: {spawn_lv} < 11")

    zones = {
        "spawn": spawn_lv,
        "east_courtyard": check_zone("East Arrival Courtyard", range(19, 36), range(25, 42), 65, 9),
        "main_doors": check_zone("Main Castle Doors", range(15, 20), range(29, 36), 65, 9),
        "entrance_hall": check_zone("Entrance Hall", range(-15, 16), range(22, 42), 65, 9),
        "tower_foyer": check_zone("Tower Foyer", range(-13, 14), range(-13, 14), 65, 9),
        "great_hall": check_zone("Great Hall", range(-15, 16), range(45, 112), 65, 9),
        "boathouse_quays": check_zone("Boathouse Walkways", range(-13, 14), range(128, 151), 38, 8),
    }
    if light_failures:
        raise RuntimeError("Lighting audit FAILED:\n  - " + "\n  - ".join(light_failures))
    print(f"  [OK] Lighting & chandelier audit PASSED! Custom blocks: {custom_lights}")
    return {"custom_lights": custom_lights, "lighting_zones": zones}


def verify_gryffindor_tower_canonical(w: WorldBuilder) -> dict:
    """Post-mirror strict canonical audit for Object #4 (Gryffindor Tower):
    1) 10/10 paired scarlet four-poster canopy beds: 5 on 1st Dorm Floor (Girls', Y=133) +
       5 on 2nd Dorm Floor (Boys', Y=145), each with 4 grounded dark_oak_fence posts supporting red_wool canopy!
    2) ZERO floating wall sconces, banners, notice board, or curtains (solid backing verified behind facing!),
       ZERO invalid `vertical=middle` curtains, and ALL dark_oak_tables explicitly declare leg_1..leg_4!
    3) Zero-jump walking BFS: Fat Lady (-19,120,0) -> Common Room (Y=120) -> Spiral Turret A ->
       Girls' Dorm (Y=132) AND Spiral Turret B -> Boys' Dorm (Y=144)!
    4) Interactive Notice Board, Gryffindor Hourglass, >=4 valid portraits & 3 chandeliers with clear chain air!
    5) 3D BlockLight >= 9 across Common Room (Y=121), Girls' Dorm (Y=133), and Boys' Dorm (Y=145)!
    """
    # 1. Bed pairing & 4-poster canopy structure check
    beds = {p: v for p, v in w.blocks.items() if v.startswith("minecraft:red_bed")}
    fdir = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
    foots = 0
    heads = 0
    girls_beds = 0
    boys_beds = 0
    bad_beds = []
    for (x, y, z), spec in beds.items():
        _, props = parse_blockstate(spec)
        part = props.get("part")
        facing = props.get("facing")
        if part == "foot":
            foots += 1
            if y == 133:
                girls_beds += 1
            elif y == 145:
                boys_beds += 1
            dx, dz = fdir[facing]
            sx, sz = (-dz, dx)
            hx, hz = x + dx, z + dz
            mate = beds.get((hx, y, hz), "")
            _, mprops = parse_blockstate(mate)
            if mprops.get("part") != "head" or mprops.get("facing") != facing:
                bad_beds.append(((x, y, z), "missing_head", mate))
                continue
            # Check all 4 grounded corner posts & red_wool canopy
            for sign in (-1, 1):
                for bx, bz in ((x, z), (hx, hz)):
                    px, pz = bx + sx * sign, bz + sz * sign
                    for py in (y, y + 1, y + 2):
                        if not w.get(px, py, pz).startswith("minecraft:dark_oak_fence"):
                            bad_beds.append(((x, y, z), f"missing_post_{(px, py, pz)}", w.get(px, py, pz)))
                    if not w.get(px, y + 3, pz).startswith("minecraft:red_wool"):
                        bad_beds.append(((x, y, z), f"missing_canopy_{(px, y+3, pz)}", w.get(px, y + 3, pz)))
            for bx, bz in ((x, z), (hx, hz)):
                if not w.get(bx, y + 3, bz).startswith("minecraft:red_wool"):
                    bad_beds.append(((x, y, z), f"missing_center_canopy_{(bx, y+3, bz)}", w.get(bx, y + 3, bz)))
        elif part == "head":
            heads += 1
    if bad_beds or foots != 10 or heads != 10 or girls_beds != 5 or boys_beds != 5:
        raise RuntimeError(
            f"Gryffindor bed/canopy audit FAILED: foots={foots}, heads={heads}, "
            f"girls={girls_beds}, boys={boys_beds}, bad={bad_beds[:6]}"
        )

    # 2. Zero floating wall-attached decor & valid furniture blockstates inside Gryffindor Tower
    def is_solid_back(spec: str) -> bool:
        if spec == "minecraft:air":
            return False
        bn = spec.split("[", 1)[0]
        return not any(k in bn for k in ("_glass", "curtain", "sconce", "banner", "light", "candle", "chandelier", "bars", "fence", "carpet"))

    floating = []
    bad_curtains = []
    bad_tables = []
    for (x, y, z), spec in w.blocks.items():
        if not (-54 <= x <= -20 and 119 <= y <= 156 and -18 <= z <= 18):
            continue
        bn, props = parse_blockstate(spec)
        if bn in ("hogwarts_core:hogwarts_wall_sconce", "hogwarts_core:house_banner_gryffindor", "hogwarts_core:gryffindor_notice_board", "another_furniture:red_curtain"):
            fc = props.get("facing")
            if fc in fdir:
                dx, dz = fdir[fc]
                back = w.get(x - dx, y, z - dz)
                if not is_solid_back(back):
                    floating.append(((x, y, z), bn, fc, back))
        if bn == "another_furniture:red_curtain" and props.get("vertical") not in ("up", "down"):
            bad_curtains.append(((x, y, z), spec))
        if bn == "another_furniture:dark_oak_table":
            for lk in ("leg_1", "leg_2", "leg_3", "leg_4"):
                if lk not in props:
                    bad_tables.append(((x, y, z), spec))
                    break
    if floating or bad_curtains or bad_tables:
        raise RuntimeError(
            f"Gryffindor decor audit FAILED: floating={floating[:8]}, "
            f"bad_curtains={bad_curtains[:6]}, bad_tables={bad_tables[:6]}"
        )

    # 3. Check Notice Board, Hourglass, chandeliers & >=4 living portraits
    assert any(v.startswith("hogwarts_core:gryffindor_notice_board") for p, v in w.blocks.items() if p[0] <= -25 and p[1] >= 120), \
        "Missing Gryffindor Notice Board in Common Room!"
    assert w.get(-48, 127, 0) == "hogwarts_core:gryffindor_hourglass", \
        f"Missing Gryffindor Hourglass on mantelpiece: {w.get(-48, 127, 0)}"
    for cy, top_y in ((126, 131), (137, 142), (148, 153)):
        if not w.get(-37, cy, 0).startswith("hogwarts_core:hogwarts_chandelier"):
            raise RuntimeError(f"Missing Gryffindor chandelier at (-37,{cy},0): {w.get(-37, cy, 0)}")
        for ay in range(cy + 1, top_y):
            if w.get(-37, ay, 0) != "minecraft:air":
                raise RuntimeError(f"Gryffindor chandelier chain blocked at (-37,{ay},0): {w.get(-37, ay, 0)}")
    gf_portraits = [
        e for e in w.entities
        if str(e["id"]) == "minecraft:painting" and -50 <= int(e["TileX"]) <= -24 and 120 <= int(e["TileY"]) <= 155
    ]
    if len(gf_portraits) < 4:
        raise RuntimeError(f"Too few living portraits in Gryffindor Tower: {len(gf_portraits)}")

    # 4. Walking BFS from Fat Lady threshold (-19,120,0) -> Common Room -> Turret A (Girls' Y=132) -> Turret B (Boys' Y=144)
    walk_mats = {
        "minecraft:dark_oak_planks", "minecraft:red_wool", "minecraft:yellow_terracotta",
        "create:cut_limestone_bricks", "hogwarts_core:hogwarts_limestone",
        "hogwarts_core:hogwarts_limestone_carved", "hogwarts_core:carpeted_limestone_stair",
        "minecraft:stone_bricks",
    }
    pass_feet = {"minecraft:air", "minecraft:red_carpet", "minecraft:yellow_carpet", "minecraft:light"}

    def walkable(x: int, y: int, z: int) -> bool:
        b0 = w.get(x, y, z).split("[", 1)[0]
        if b0 not in walk_mats:
            return False
        b1 = w.get(x, y + 1, z).split("[", 1)[0]
        b2 = w.get(x, y + 2, z).split("[", 1)[0]
        return b1 in pass_feet and b2 in pass_feet

    start = (-19, 120, 0)
    if not walkable(*start):
        raise RuntimeError(f"Gryffindor BFS start blocked: {start}")
    q = deque([start])
    seen = {start}
    while q:
        cx, cy, cz = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = cx + dx, cz + dz
            if not (-55 <= nx <= -18 and -18 <= nz <= 18):
                continue
            for dy in (-1, 0, 1):
                ny = cy + dy
                if not (119 <= ny <= 146):
                    continue
                np_ = (nx, ny, nz)
                if np_ not in seen and walkable(nx, ny, nz):
                    hi_y = max(cy, ny)
                    if w.get(cx, hi_y + 2, cz).split("[", 1)[0] in pass_feet or dy == 0:
                        seen.add(np_)
                        q.append(np_)

    reached_cr = any(p[1] == 120 and p[0] <= -45 and abs(p[2]) <= 3 for p in seen)
    reached_girls = any(p[1] == 132 and -42 <= p[0] <= -30 and -7 <= p[2] <= 7 for p in seen)
    reached_boys = any(p[1] == 144 and -42 <= p[0] <= -30 and -7 <= p[2] <= 7 for p in seen)
    if not (reached_cr and reached_girls and reached_boys):
        raise RuntimeError(
            f"Gryffindor BFS FAILED: common_room={reached_cr}, girls_dorm={reached_girls}, "
            f"boys_dorm={reached_boys} (visited={len(seen)})"
        )

    # 5. 3D BlockLight BFS across Gryffindor Tower interior (X=-53..-18, Y=119..155, Z=-17..17)
    LIGHT_EMIT = {
        "hogwarts_core:hogwarts_chandelier": 15, "hogwarts_core:gothic_candelabra": 15,
        "hogwarts_core:courtyard_brazier": 15, "hogwarts_core:hogwarts_wall_sconce": 15,
        "hogwarts_core:gryffindor_notice_board": 5, "another_furniture:red_lamp": 15,
        "minecraft:campfire": 15, "supplementaries:fire_pit": 15, "supplementaries:candle_holder_yellow": 9,
        "minecraft:glowstone": 15, "minecraft:lantern": 15,
    }
    opaque_kw = ("limestone", "bricks", "planks", "stone", "deepslate", "wool", "terracotta", "wainscot", "gold_block", "bookshelf", "barrel")

    def is_trans(spec: str) -> bool:
        if spec == "minecraft:air":
            return True
        bn = spec.split("[", 1)[0]
        if bn in ("minecraft:light", "minecraft:iron_bars", "minecraft:stone_brick_wall", "minecraft:deepslate_tile_wall", "minecraft:dark_oak_fence", "create:ornate_iron_window"):
            return True
        if any(k in bn for k in ("_slab", "_stair", "_carpet", "candle", "lantern", "sconce", "brazier", "chandelier", "glass", "banner", "curtain", "lamp", "sofa", "stool", "chair", "table", "drawer", "bed", "globe", "book", "goblet", "cake", "hourglass", "campfire", "fire_pit", "notice_board", "checker")):
            return True
        return not any(k in bn for k in opaque_kw)

    light: dict[tuple[int, int, int], int] = {}
    lq = deque()
    for (x, y, z), spec in w.blocks.items():
        if not (-53 <= x <= -18 and 119 <= y <= 155 and -17 <= z <= 17):
            continue
        bn, props = parse_blockstate(spec)
        lv = int(props.get("level", "15")) if bn == "minecraft:light" else LIGHT_EMIT.get(bn, 0)
        if lv > 0 and light.get((x, y, z), 0) < lv:
            light[(x, y, z)] = lv
            lq.append(((x, y, z), lv))
    while lq:
        (x, y, z), lv = lq.popleft()
        if lv <= 1:
            continue
        nlv = lv - 1
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            nx, ny, nz = x + dx, y + dy, z + dz
            if not (-53 <= nx <= -18 and 119 <= ny <= 155 and -17 <= nz <= 17):
                continue
            if not is_trans(w.get(nx, ny, nz)):
                continue
            if light.get((nx, ny, nz), 0) < nlv:
                light[(nx, ny, nz)] = nlv
                lq.append(((nx, ny, nz), nlv))

    gf_lights = {}
    gf_fails = []
    for zname, yf, min_req in (("common_room", 121, 9), ("girls_dorm", 133, 9), ("boys_dorm", 145, 9)):
        vals = []
        dark = []
        for x in range(-48, -25):
            for z in range(-11, 12):
                if abs(x + 37) + abs(z) > 16:
                    continue
                if w.get(x, yf - 1, z) != "minecraft:air" and w.get(x, yf, z) == "minecraft:air":
                    lv = light.get((x, yf, z), 0)
                    vals.append(lv)
                    if lv < min_req:
                        dark.append((x, z, lv))
        mn = min(vals) if vals else 0
        avg = round(sum(vals) / len(vals), 2) if vals else 0.0
        mx = max(vals) if vals else 0
        print(f"    [LIGHT] Gryffindor {zname}: walkable={len(vals)}, min={mn}, avg={avg}, max={mx}, below_{min_req}={len(dark)}")
        if dark:
            gf_fails.append(f"{zname}: {len(dark)} dark (<{min_req}), sample={dark[:8]}")
        gf_lights[zname] = {"walkable": len(vals), "min": mn, "avg": avg, "max": mx}
    if gf_fails:
        raise RuntimeError("Gryffindor lighting FAILED:\n  - " + "\n  - ".join(gf_fails))

    print(
        f"  [OK] Object #4 Gryffindor Tower canonical audit PASSED! BFS={len(seen)} tiles "
        f"(Common Room + Spiral A->Girls' Dorm + Spiral B->Boys' Dorm), 5+5 four-poster canopy beds, "
        f"{len(gf_portraits)} portraits, 0 floating decor, Notice Board & Hourglass OK!"
    )
    return {
        "gryffindor_bfs_tiles": len(seen),
        "gryffindor_beds_verified": 10,
        "gryffindor_girls_beds": 5,
        "gryffindor_boys_beds": 5,
        "gryffindor_portraits_verified": len(gf_portraits),
        "gryffindor_lights": gf_lights,
    }


def build_hogwarts() -> dict:
    w = WorldBuilder(default_biome="minecraft:taiga")

    # ---- OBJECT #1: GRAND STAIRCASE TOWER (APPROVED + AUDIT HARDENED) ----
    print("=== OBJECT #1: Grand Staircase Tower ===")
    print("1/6 Building Scottish Highlands cliff & Black Lake...")
    build_cliff_and_lake(w)
    print("2/6 Building 7-story Gothic Grand Staircase Tower & turrets...")
    build_tower_exterior(w, standalone_forecourt=False)
    print("3/6 Building interior atrium, 7 arched galleries & ribbed vault...")
    build_interior_shell_and_galleries(w)
    print("4/6 Building Grand Ceremonial Marble Staircase + Book-1 Trick Step...")
    build_ceremonial_ground_stair(w)
    print("5/6 Installing 6 Create Mechanical Bearing moving staircases + safety gates + upper switches...")
    sweep_boxes, stair_envelopes = build_all_moving_staircases(w)
    print("6/6 Furnishing foyer, landmarks, Fat Lady door, floating candles & curated portraits...")
    build_foyer_and_floor_landmarks(w, sweep_boxes)
    tower_portraits = hang_gallery_portraits(w)

    # ---- OBJECT #2: ENTRANCE HALL & GREAT HALL (APPROVED) ----
    print("\n=== OBJECT #2: Entrance Hall & Great Hall (APPROVED) ===")
    gh_stats = build_entrance_hall_and_great_hall(w)

    # ---- OBJECT #3: BOATHOUSE, VAST BLACK LAKE & CLIFFSIDE ASCENT (APPROVED) ----
    print("\n=== OBJECT #3: Boathouse, Vast Black Lake & Cliffside Staircase Ascent ===")
    bh_stats = build_boathouse_and_black_lake(w)

    # ---- OBJECT #4: GRYFFINDOR TOWER, COMMON ROOM, DORMS & OBSERVATORY (IN REVIEW) ----
    gf_stats = build_gryffindor_tower(w)

    # ---- CANONICAL VARIANT A Z-MIRROR (z_new = -z_old: Black Lake South +Z!) ----
    print("\n=== Z-MIRROR -> CANONICAL VARIANT A (z_new = -z_old) ===")
    painting_sizes = {var: (wb, hb) for var, wb, hb in PORTRAIT_CATALOG}
    w.mirror_z(painting_sizes=painting_sizes)

    all_moving_pre = set()
    for pos_a, _ in stair_envelopes:
        all_moving_pre.update(pos_a)
    all_moving = {(x, y, -z) for (x, y, z) in all_moving_pre}
    stair_envelopes_m = [
        ({(x, y, -z) for (x, y, z) in a}, {(x, y, -z) for (x, y, z) in b})
        for a, b in stair_envelopes
    ]

    # Compute neighbor connections AFTER mirror_z() so pane/bar/wall N/S flags are exact!
    conn_stats = w.compute_neighbor_connections(moving_coords=all_moving)

    # Strict POST-MIRROR end-to-end automated audit assertions!
    verify_mirrored_stair_envelopes(w, stair_envelopes_m)
    verify_all_64_walking_routes_canonical(w, stair_envelopes_m)
    bh_steps = verify_boathouse_and_ascent_canonical(w)
    verified_paintings = verify_paintings_and_be_links(w, painting_sizes)
    verify_connections_and_roof(w)
    light_stats = verify_lighting_and_chandeliers(w)
    aq_safe = verify_aquatic_mobs_safe(w)
    gf_audit = verify_gryffindor_tower_canonical(w)

    out_world = ROOT / "game_instance" / "saves" / "Hogwarts_1to1"
    print(f"\nWriting canonical Minecraft 1.20.1 world to {out_world}...")
    stats = w.write_world(
        out_world,
        level_name="Hogwarts 1:1 — Канон (Вариант A): Башня, Большой зал и Лодочный сарай",
        spawn=(28, 65, 32),
        spawn_angle=90.0,
        day_time=13000,
        margin_chunks=2,
    )
    stats["canonical_z_mirrored"] = True
    stats["spawn"] = [28, 65, 32]
    stats["tower_portraits"] = tower_portraits + 1
    stats["verified_paintings"] = verified_paintings
    stats["moving_staircases"] = 6
    stats["boathouse_bfs_steps"] = bh_steps
    stats["bfs_routes_passed"] = f"64/64 + Boathouse->Spawn ({bh_steps} steps)"
    stats.update(gh_stats)
    stats.update(bh_stats)
    stats.update(gf_stats)
    stats.update(gf_audit)
    stats.update(conn_stats)
    stats.update(light_stats)
    stats["aquatic_mobs_safe"] = aq_safe

    art = ROOT / "artifacts" / "03_boathouse_and_black_lake"
    art.mkdir(parents=True, exist_ok=True)
    (art / "build_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    art4 = ROOT / "artifacts" / "04_gryffindor_tower"
    art4.mkdir(parents=True, exist_ok=True)
    (art4 / "build_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("HOGWARTS 1:1 CANONICAL BUILT:", json.dumps(stats, ensure_ascii=False))
    return stats


if __name__ == "__main__":
    build_hogwarts()
