"""Minecraft Java Edition 1.20.1 (DataVersion 3465) Anvil World & Entity Writer.

Supports arbitrary vanilla + modded blockstates, BlockEntities (Create bearings,
sequenced gearshifts, motors, hogwarts_core controllers, Supplementaries, etc.),
and Entities (create:super_glue AABBs, animated hogwarts_core paintings, armored
Hogwarts knight armor_stands).
"""
from __future__ import annotations

import io
import math
import shutil
import struct
import uuid
import zlib
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import nbtlib
import numpy as np
from nbtlib import Byte, Compound, Double, Float, Int, IntArray, List, Long, LongArray, Short, String

DATA_VERSION_1201 = 3465
MIN_Y = -64
MAX_Y = 319  # 24 sections: -4..19


def parse_blockstate(spec: str) -> tuple[str, dict[str, str]]:
    """Parse 'modid:block[k=v,k2=v2]' into (name, props)."""
    if "[" in spec:
        name, rest = spec.split("[", 1)
        rest = rest.rstrip("]")
        props = {}
        for part in rest.split(","):
            part = part.strip()
            if "=" in part:
                k, v = part.split("=", 1)
                props[k.strip()] = v.strip()
    else:
        name, props = spec, {}
    if ":" not in name:
        name = "minecraft:" + name
    return name, props


def make_uuid_int_array(seed_str: str) -> IntArray:
    u = uuid.uuid5(uuid.NAMESPACE_DNS, seed_str)
    vals = struct.unpack(">iiii", u.bytes)
    return IntArray([Int(v) for v in vals])


def pack_padded_longs(indices: list[int], bits: int) -> LongArray:
    """Minecraft 1.16+ padded SimpleBitStorage packing (entries do not span longs)."""
    per_long = 64 // bits
    mask = (1 << bits) - 1
    n_longs = (len(indices) + per_long - 1) // per_long
    out = []
    for li in range(n_longs):
        v = 0
        base = li * per_long
        for j in range(per_long):
            idx = base + j
            if idx >= len(indices):
                break
            v |= (indices[idx] & mask) << (j * bits)
        if v >= (1 << 63):
            v -= (1 << 64)
        out.append(Long(v))
    return LongArray(out)


@lru_cache(maxsize=512)
def _blockstate_nbt_cached(spec: str) -> Compound:
    bname, props = parse_blockstate(spec)
    entry = {"Name": String(bname)}
    if props:
        entry["Properties"] = Compound({k: String(v) for k, v in props.items()})
    return Compound(entry)


def mirror_blockstate_z(spec: str) -> str:
    """Reflect a Minecraft 1.20.1 blockstate across the Z axis (z_new = -z_old)."""
    bname, props = parse_blockstate(spec)
    if not props:
        return spec
    new_props = dict(props)
    if "facing" in new_props:
        if new_props["facing"] == "north":
            new_props["facing"] = "south"
        elif new_props["facing"] == "south":
            new_props["facing"] = "north"
    if "north" in new_props or "south" in new_props:
        old_n = new_props.get("north")
        old_s = new_props.get("south")
        if old_s is not None:
            new_props["north"] = old_s
        if old_n is not None:
            new_props["south"] = old_n
    if new_props.get("type") == "left":
        new_props["type"] = "right"
    elif new_props.get("type") == "right":
        new_props["type"] = "left"
    if new_props.get("horizontal") == "left":
        new_props["horizontal"] = "right"
    elif new_props.get("horizontal") == "right":
        new_props["horizontal"] = "left"
    if "shape" in new_props:
        shape_swap = {
            "inner_left": "inner_right",
            "inner_right": "inner_left",
            "outer_left": "outer_right",
            "outer_right": "outer_left",
        }
        new_props["shape"] = shape_swap.get(new_props["shape"], new_props["shape"])
    if new_props.get("hinge") == "left":
        new_props["hinge"] = "right"
    elif new_props.get("hinge") == "right":
        new_props["hinge"] = "left"
    if bname == "hogwarts_core:fat_lady_frame" and new_props.get("facing") in ("east", "west") and "part_u" in new_props:
        new_props["part_u"] = str(2 - int(new_props["part_u"]))
    return f"{bname}[" + ",".join(f"{k}={v}" for k, v in sorted(new_props.items())) + "]"


def pack_padded_longs_np(arr: np.ndarray, bits: int) -> LongArray:
    """Vectorized Minecraft 1.16+ padded SimpleBitStorage packing (50x faster than pure Python!)."""
    n = arr.shape[0]
    per_long = 64 // bits
    n_longs = (n + per_long - 1) // per_long
    if n_longs * per_long == n:
        mat = arr.astype(np.uint64, copy=False).reshape(n_longs, per_long)
    else:
        pad = np.zeros(n_longs * per_long, dtype=np.uint64)
        pad[:n] = arr
        mat = pad.reshape(n_longs, per_long)
    out = np.zeros(n_longs, dtype=np.uint64)
    for j in range(per_long):
        out |= mat[:, j] << np.uint64(j * bits)
    return LongArray(out.view(np.int64))


class TerrainVolume:
    """Compact NumPy-backed terrain, abyssal lake water & underwater flora layer.

    Represents 1,000,000+ columns (~25M blocks) in ~12 MB of RAM while supporting O(1)
    single-block lookup and vectorized 16x16x16 section synthesis directly into Anvil .mca!
    """

    def __init__(
        self,
        x0: int,
        z0: int,
        top_y: np.ndarray,
        crust_lo: np.ndarray,
        top_mat: np.ndarray,
        sub_mat: np.ndarray,
        water_top: np.ndarray,
        kelp_top: np.ndarray,
        flora_id: np.ndarray,
        valid: np.ndarray,
        palette: list[str],
        bedrock_y: int = 4,
    ):
        self.x0 = x0
        self.z0 = z0
        self.nx, self.nz = top_y.shape
        self.x1 = x0 + self.nx - 1
        self.z1 = z0 + self.nz - 1
        self.top_y = top_y.astype(np.int16, copy=False)
        self.crust_lo = crust_lo.astype(np.int16, copy=False)
        self.top_mat = top_mat.astype(np.uint8, copy=False)
        self.sub_mat = sub_mat.astype(np.uint8, copy=False)
        self.water_top = water_top.astype(np.int16, copy=False)
        self.kelp_top = kelp_top.astype(np.int16, copy=False)
        self.flora_id = flora_id.astype(np.uint8, copy=False)
        self.valid = valid.astype(np.bool_, copy=False)
        self.palette = list(palette)  # index 0 = minecraft:air
        self.bedrock_y = bedrock_y
        # Ensure special flora/water block indices exist in palette
        self._pidx = {s: i for i, s in enumerate(self.palette)}
        self.id_bedrock = self._ensure("minecraft:bedrock")
        self.id_water = self._ensure("minecraft:water[level=0]")
        self.id_kelp_plant = self._ensure("minecraft:kelp_plant")
        self.id_kelp_tip = self._ensure("minecraft:kelp[age=25]")
        self.id_seagrass = self._ensure("minecraft:seagrass")
        self.id_tall_sg_lo = self._ensure("minecraft:tall_seagrass[half=lower]")
        self.id_tall_sg_hi = self._ensure("minecraft:tall_seagrass[half=upper]")
        self.id_pickle_2 = self._ensure("minecraft:sea_pickle[pickles=2,waterlogged=true]")
        self.id_pickle_3 = self._ensure("minecraft:sea_pickle[pickles=3,waterlogged=true]")
        self.id_pickle_4 = self._ensure("minecraft:sea_pickle[pickles=4,waterlogged=true]")
        self.id_fern = self._ensure("minecraft:fern")
        self.id_grass = self._ensure("minecraft:grass")
        self.id_lfern_lo = self._ensure("minecraft:large_fern[half=lower]")
        self.id_lfern_hi = self._ensure("minecraft:large_fern[half=upper]")
        self.id_cane = self._ensure("minecraft:sugar_cane")
        self.id_lily = self._ensure("minecraft:lily_pad")

    def _ensure(self, spec: str) -> int:
        idx = self._pidx.get(spec)
        if idx is None:
            idx = len(self.palette)
            self.palette.append(spec)
            self._pidx[spec] = idx
        return idx

    def in_bounds(self, x: int, z: int) -> bool:
        return self.x0 <= x <= self.x1 and self.z0 <= z <= self.z1

    def mirror_z(self) -> None:
        """Reflect the entire terrain volume across the Z axis (z_new = -z_old)."""
        new_z0, new_z1 = -self.z1, -self.z0
        self.z0, self.z1 = new_z0, new_z1
        self.top_y = self.top_y[:, ::-1].copy()
        self.crust_lo = self.crust_lo[:, ::-1].copy()
        self.top_mat = self.top_mat[:, ::-1].copy()
        self.sub_mat = self.sub_mat[:, ::-1].copy()
        self.water_top = self.water_top[:, ::-1].copy()
        self.kelp_top = self.kelp_top[:, ::-1].copy()
        self.flora_id = self.flora_id[:, ::-1].copy()
        self.valid = self.valid[:, ::-1].copy()

    def get(self, x: int, y: int, z: int) -> str:
        if not (self.x0 <= x <= self.x1 and self.z0 <= z <= self.z1):
            return "minecraft:air"
        ix = x - self.x0
        iz = z - self.z0
        if not self.valid[ix, iz]:
            return "minecraft:air"
        if y == self.bedrock_y:
            return "minecraft:bedrock"
        ty = int(self.top_y[ix, iz])
        if y == ty:
            return self.palette[int(self.top_mat[ix, iz])]
        clo = int(self.crust_lo[ix, iz])
        if clo <= y < ty:
            return self.palette[int(self.sub_mat[ix, iz])]
        wt = int(self.water_top[ix, iz])
        kt = int(self.kelp_top[ix, iz])
        fl = int(self.flora_id[ix, iz])
        if kt > 0 and ty < y <= kt:
            return "minecraft:kelp[age=25]" if y == kt else "minecraft:kelp_plant"
        if fl == 1 and y == ty + 1:
            return "minecraft:seagrass"
        if fl == 2:
            if y == ty + 1:
                return "minecraft:tall_seagrass[half=lower]"
            if y == ty + 2:
                return "minecraft:tall_seagrass[half=upper]"
        if fl == 3 and y == ty + 1:
            return "minecraft:sea_pickle[pickles=2,waterlogged=true]"
        if fl == 4 and y == ty + 1:
            return "minecraft:sea_pickle[pickles=3,waterlogged=true]"
        if fl == 5 and y == ty + 1:
            return "minecraft:sea_pickle[pickles=4,waterlogged=true]"
        if fl == 6 and y == ty + 1:
            return "minecraft:fern"
        if fl == 7 and y == ty + 1:
            return "minecraft:grass"
        if fl == 8:
            if y == ty + 1:
                return "minecraft:large_fern[half=lower]"
            if y == ty + 2:
                return "minecraft:large_fern[half=upper]"
        if fl == 9 and (y == ty + 1 or y == ty + 2):
            return "minecraft:sugar_cane"
        if fl == 10 and (ty + 1 <= y <= ty + 3):
            return "minecraft:sugar_cane"
        if fl == 11 and wt > ty and y == wt + 1:
            return "minecraft:lily_pad"
        if ty < y <= wt:
            return "minecraft:water[level=0]"
        return "minecraft:air"


class WorldBuilder:
    """Sparse-to-chunked Minecraft 1.20.1 world builder with optional NumPy TerrainVolume."""

    def __init__(self, default_biome: str = "minecraft:taiga"):
        self.default_biome = default_biome
        self.blocks: dict[tuple[int, int, int], str] = {}
        self.air_overrides: set[tuple[int, int, int]] = set()
        self.terrain_volume: TerrainVolume | None = None
        self.block_entities: dict[tuple[int, int, int], Compound] = {}
        self.entities: list[Compound] = []
        self._entity_seq = 0

    def set_terrain_volume(self, vol: TerrainVolume) -> None:
        self.terrain_volume = vol

    def put(self, x: int, y: int, z: int, spec: str) -> None:
        if y < MIN_Y or y > MAX_Y:
            return
        if spec in ("air", "minecraft:air"):
            self.blocks.pop((x, y, z), None)
            self.block_entities.pop((x, y, z), None)
            if self.terrain_volume is not None and self.terrain_volume.get(x, y, z) != "minecraft:air":
                self.air_overrides.add((x, y, z))
            return

        if self.air_overrides:
            self.air_overrides.discard((x, y, z))

        # Ensure Amendments WallLantern always carries lit=true,light_level=15 & Lantern mimic BE!
        if spec.startswith("amendments:wall_lantern"):
            bname, props = parse_blockstate(spec)
            props.setdefault("lit", "true")
            props.setdefault("light_level", "15")
            props.setdefault("attachment", "block")
            spec = f"{bname}[" + ",".join(f"{k}={v}" for k, v in sorted(props.items())) + "]"
            self.blocks[(x, y, z)] = spec
            self.block_entities[(x, y, z)] = Compound({
                "id": String("amendments:wall_lantern"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
                "Lantern": Compound({"Name": String("minecraft:lantern")}),
                "IsRedstone": Byte(0),
            })
            return

        self.blocks[(x, y, z)] = spec
        # Auto-attach BlockEntity NBT for hogwarts_core & mod decor blocks so ZERO empty/invisible tiles occur!
        if spec == "hogwarts_core:floating_candle":
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:floating_candle"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("hogwarts_core:sorting_hat"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:sorting_hat"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
                "SpeakUntil": Long(0),
            })
        elif spec.startswith("hogwarts_core:owl_lectern") and "half=upper" not in spec:
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:owl_lectern"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
                "ShimmerUntil": Long(0),
                "SpeechIndex": Int(0),
            })
        elif spec.startswith("hogwarts_core:hagrid_lantern"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:hagrid_lantern"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
                "LineIndex": Int(0),
            })
        elif spec.startswith("hogwarts_core:hogwarts_chandelier"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:hogwarts_chandelier"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("hogwarts_core:gothic_candelabra"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:gothic_candelabra"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("hogwarts_core:courtyard_brazier"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:courtyard_brazier"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("hogwarts_core:hogwarts_wall_sconce"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:hogwarts_wall_sconce"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("hogwarts_core:enchanted_ceiling") and "master=true" in spec:
            self.block_entities[(x, y, z)] = Compound({
                "id": String("hogwarts_core:enchanted_ceiling"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("supplementaries:flag_"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("supplementaries:flag"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("supplementaries:statue"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("supplementaries:statue"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("supplementaries:cage"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("supplementaries:cage"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("supplementaries:pedestal"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("supplementaries:pedestal"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("supplementaries:goblet"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("supplementaries:goblet"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("supplementaries:clock_block"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("supplementaries:clock_block"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("minecraft:campfire"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("minecraft:campfire"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        elif spec.startswith("minecraft:barrel"):
            self.block_entities[(x, y, z)] = Compound({
                "id": String("minecraft:barrel"),
                "x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0),
            })
        else:
            self.block_entities.pop((x, y, z), None)

    def get(self, x: int, y: int, z: int) -> str:
        b = self.blocks.get((x, y, z))
        if b is not None:
            return b
        if (x, y, z) in self.air_overrides:
            return "minecraft:air"
        if self.terrain_volume is not None:
            return self.terrain_volume.get(x, y, z)
        return "minecraft:air"

    def clear(self, x0: int, y0: int, z0: int, x1: int, y1: int, z1: int) -> None:
        xa, xb = min(x0, x1), max(x0, x1)
        ya, yb = min(y0, y1), max(y0, y1)
        za, zb = min(z0, z1), max(z0, z1)
        tv = self.terrain_volume
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                in_tv = tv is not None and tv.in_bounds(x, z) and bool(tv.valid[x - tv.x0, z - tv.z0])
                for y in range(ya, yb + 1):
                    self.blocks.pop((x, y, z), None)
                    self.block_entities.pop((x, y, z), None)
                    if in_tv and tv.get(x, y, z) != "minecraft:air":
                        self.air_overrides.add((x, y, z))

    def fill(self, x0: int, y0: int, z0: int, x1: int, y1: int, z1: int, spec: str) -> None:
        xa, xb = min(x0, x1), max(x0, x1)
        ya, yb = min(y0, y1), max(y0, y1)
        za, zb = min(z0, z1), max(z0, z1)
        if spec in ("air", "minecraft:air"):
            self.clear(xa, ya, za, xb, yb, zb)
            return
        for x in range(xa, xb + 1):
            for y in range(ya, yb + 1):
                for z in range(za, zb + 1):
                    self.put(x, y, z, spec)

    def put_be(self, x: int, y: int, z: int, spec: str, be_id: str, extra: dict | None = None) -> None:
        self.put(x, y, z, spec)
        data = {
            "id": String(be_id),
            "x": Int(x),
            "y": Int(y),
            "z": Int(z),
            "keepPacked": Byte(0),
        }
        if extra:
            data.update(extra)
        self.block_entities[(x, y, z)] = Compound(data)

    def add_entity(self, entity: Compound) -> None:
        self._entity_seq += 1
        if "UUID" not in entity:
            entity["UUID"] = make_uuid_int_array(f"hogwarts.entity.{self._entity_seq}")
        self.entities.append(entity)

    def add_super_glue(self, x0: int, y0: int, z0: int, x1: int, y1: int, z1: int) -> None:
        """Add a Create 0.5+/6.0.x SuperGlueEntity covering inclusive block box (x0..x1, y0..y1, z0..z1).

        Create stores From/To RELATIVE to entity Pos (see SuperGlueEntity.readAdditionalSaveData).
        """
        xa, xb = float(min(x0, x1)), float(max(x0, x1) + 1)
        ya, yb = float(min(y0, y1)), float(max(y0, y1) + 1)
        za, zb = float(min(z0, z1)), float(max(z0, z1) + 1)
        cx, cy, cz = (xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0
        self.add_entity(Compound({
            "id": String("create:super_glue"),
            "From": List[Double]([Double(xa - cx), Double(ya - cy), Double(za - cz)]),
            "To": List[Double]([Double(xb - cx), Double(yb - cy), Double(zb - cz)]),
            "Pos": List[Double]([Double(cx), Double(cy), Double(cz)]),
            "Motion": List[Double]([Double(0.0), Double(0.0), Double(0.0)]),
            "Rotation": List[Float]([Float(0.0), Float(0.0)]),
            "Invulnerable": Byte(1),
        }))

    def add_painting(self, tile_x: int, tile_y: int, tile_z: int, facing_name: str, variant: str) -> None:
        """Add a Minecraft 1.20.1 painting entity facing 'north'|'south'|'east'|'west'."""
        fmap = {"south": 0, "west": 1, "north": 2, "east": 3}
        fcode = fmap[facing_name]
        yaw = {0: 0.0, 1: 90.0, 2: 180.0, 3: 270.0}[fcode]
        self.add_entity(Compound({
            "id": String("minecraft:painting"),
            "variant": String(variant),
            "facing": Byte(fcode),
            "TileX": Int(tile_x),
            "TileY": Int(tile_y),
            "TileZ": Int(tile_z),
            "Pos": List[Double]([Double(tile_x + 0.5), Double(tile_y + 0.5), Double(tile_z + 0.5)]),
            "Motion": List[Double]([Double(0.0), Double(0.0), Double(0.0)]),
            "Rotation": List[Float]([Float(yaw), Float(0.0)]),
            "Invulnerable": Byte(1),
        }))

    def add_boat(self, x: float, y: float, z: float, yaw: float = 180.0, boat_type: str = "dark_oak") -> None:
        """Add a real drivable Minecraft 1.20.1 wooden boat entity (Hogwarts First-Year boat!)."""
        self.add_entity(Compound({
            "id": String("minecraft:boat"),
            "Type": String(boat_type),
            "Pos": List[Double]([Double(x), Double(y), Double(z)]),
            "Motion": List[Double]([Double(0.0), Double(0.0), Double(0.0)]),
            "Rotation": List[Float]([Float(yaw), Float(0.0)]),
            "OnGround": Byte(0),
        }))

    def add_aquatic_mob(
        self,
        mob_id: str,
        x: float,
        y: float,
        z: float,
        yaw: float = 0.0,
        extra: dict | None = None,
    ) -> None:
        """Add a persistent living aquatic mob (salmon, cod, squid, glow_squid, axolotl, turtle)."""
        data = {
            "id": String(mob_id),
            "Pos": List[Double]([Double(x), Double(y), Double(z)]),
            "Motion": List[Double]([Double(0.0), Double(0.0), Double(0.0)]),
            "Rotation": List[Float]([Float(yaw), Float(0.0)]),
            "PersistenceRequired": Byte(1),
            "OnGround": Byte(0),
        }
        if mob_id in ("minecraft:salmon", "minecraft:cod", "minecraft:tropical_fish", "minecraft:axolotl"):
            data["FromBucket"] = Byte(1)
        if extra:
            data.update(extra)
        self.add_entity(Compound(data))

    def add_knight_armor_stand(
        self,
        x: float,
        y: float,
        z: float,
        yaw: float,
        material: str = "iron",
        weapon: str = "minecraft:iron_sword",
        shield: bool = True,
    ) -> None:
        """Add an ornate Hogwarts medieval suit of armor on a pedestal."""
        armor_items = List[Compound]([
            Compound({"id": String(f"minecraft:{material}_boots"), "Count": Byte(1)}),
            Compound({"id": String(f"minecraft:{material}_leggings"), "Count": Byte(1)}),
            Compound({"id": String(f"minecraft:{material}_chestplate"), "Count": Byte(1)}),
            Compound({"id": String(f"minecraft:{material}_helmet"), "Count": Byte(1)}),
        ])
        offhand = Compound({"id": String("minecraft:shield"), "Count": Byte(1)}) if shield else Compound({})
        hand_items = List[Compound]([
            Compound({"id": String(weapon), "Count": Byte(1)}),
            offhand,
        ])
        self.add_entity(Compound({
            "id": String("minecraft:armor_stand"),
            "Pos": List[Double]([Double(x), Double(y), Double(z)]),
            "Motion": List[Double]([Double(0.0), Double(0.0), Double(0.0)]),
            "Rotation": List[Float]([Float(yaw), Float(0.0)]),
            "ShowArms": Byte(1),
            "NoBasePlate": Byte(0),
            "Invulnerable": Byte(1),
            "PersistenceRequired": Byte(1),
            "DisabledSlots": Int(4144959),
            "ArmorItems": armor_items,
            "HandItems": hand_items,
            "Pose": Compound({
                "Head": List[Float]([Float(0.0), Float(0.0), Float(0.0)]),
                "Body": List[Float]([Float(0.0), Float(0.0), Float(0.0)]),
                "RightArm": List[Float]([Float(-36.0), Float(-18.0), Float(0.0)]),
                "LeftArm": List[Float]([Float(-28.0), Float(26.0), Float(0.0)]),
                "RightLeg": List[Float]([Float(0.0), Float(0.0), Float(2.0)]),
                "LeftLeg": List[Float]([Float(0.0), Float(0.0), Float(-2.0)]),
            }),
        }))

    def _build_chunk_nbt(
        self,
        cx: int,
        cz: int,
        chunk_blocks: dict[tuple[int, int, int], str],
        chunk_bes: list[Compound],
        chunk_air: set[tuple[int, int, int]] | None = None,
    ) -> tuple[Compound, int]:
        # Group sparse override blocks by section y (-4..19)
        sec_blocks: dict[int, list[tuple[int, int, int, str]]] = defaultdict(list)
        sec_air: dict[int, list[tuple[int, int, int]]] = defaultdict(list)
        height_top = np.zeros(256, dtype=np.int32)
        ocean_floor_top = np.zeros(256, dtype=np.int32)
        non_floor_tokens = ("minecraft:water", "minecraft:kelp", "minecraft:seagrass", "minecraft:tall_seagrass", "minecraft:sea_pickle", "minecraft:lily_pad")

        for (x, y, z), spec in chunk_blocks.items():
            sy = y >> 4
            lx, ly, lz = x & 15, y & 15, z & 15
            sec_blocks[sy].append((lx, ly, lz, spec))
            col = (lz << 4) | lx
            h_val = (y - MIN_Y) + 1
            if h_val > height_top[col]:
                height_top[col] = h_val
            if not spec.startswith(non_floor_tokens) and h_val > ocean_floor_top[col]:
                ocean_floor_top[col] = h_val

        if chunk_air:
            for (x, y, z) in chunk_air:
                sec_air[y >> 4].append((x & 15, y & 15, z & 15))

        # Check overlap with compact NumPy TerrainVolume (if present!)
        tv = self.terrain_volume
        has_tv = False
        tv_lx0 = tv_lx1 = tv_lz0 = tv_lz1 = 0
        if tv is not None:
            wx0, wz0 = cx << 4, cz << 4
            wx1, wz1 = wx0 + 15, wz0 + 15
            ox0, ox1 = max(wx0, tv.x0), min(wx1, tv.x1)
            oz0, oz1 = max(wz0, tv.z0), min(wz1, tv.z1)
            if ox0 <= ox1 and oz0 <= oz1:
                sx0, sx1 = ox0 - tv.x0, ox1 - tv.x0 + 1
                sz0, sz1 = oz0 - tv.z0, oz1 - tv.z0 + 1
                sub_valid = tv.valid[sx0:sx1, sz0:sz1]
                if np.any(sub_valid):
                    has_tv = True
                    tv_lx0, tv_lx1 = ox0 - wx0, ox1 - wx0 + 1
                    tv_lz0, tv_lz1 = oz0 - wz0, oz1 - wz0 + 1
                    sub_ty = tv.top_y[sx0:sx1, sz0:sz1]
                    sub_clo = tv.crust_lo[sx0:sx1, sz0:sz1]
                    sub_tmat = tv.top_mat[sx0:sx1, sz0:sz1]
                    sub_smat = tv.sub_mat[sx0:sx1, sz0:sz1]
                    sub_wt = tv.water_top[sx0:sx1, sz0:sz1]
                    sub_kt = tv.kelp_top[sx0:sx1, sz0:sz1]
                    sub_fl = tv.flora_id[sx0:sx1, sz0:sz1]

                    # Compute max Y across valid columns for fast section skipping & heightmaps
                    col_max = np.maximum(sub_ty, sub_wt)
                    col_max = np.where((sub_fl == 1) | (sub_fl == 3) | (sub_fl == 4) | (sub_fl == 5) | (sub_fl == 6) | (sub_fl == 7), np.maximum(col_max, sub_ty + 1), col_max)
                    col_max = np.where((sub_fl == 2) | (sub_fl == 8) | (sub_fl == 9), np.maximum(col_max, sub_ty + 2), col_max)
                    col_max = np.where(sub_fl == 10, np.maximum(col_max, sub_ty + 3), col_max)
                    col_max = np.where((sub_fl == 11) & (sub_wt > sub_ty), np.maximum(col_max, sub_wt + 1), col_max)
                    tv_min_y = min(tv.bedrock_y, int(sub_clo[sub_valid].min()))
                    tv_max_y = int(col_max[sub_valid].max())

                    # Update chunk heightmap from terrain volume (OCEAN_FLOOR excludes water & aquatic flora!)
                    hm_grid = height_top.reshape(16, 16)  # [lz, lx]
                    tv_hm = (col_max.T - MIN_Y + 1).astype(np.int32)
                    v_t = sub_valid.T
                    sub_hm = hm_grid[tv_lz0:tv_lz1, tv_lx0:tv_lx1]
                    hm_grid[tv_lz0:tv_lz1, tv_lx0:tv_lx1] = np.where(v_t, np.maximum(sub_hm, tv_hm), sub_hm)

                    of_grid = ocean_floor_top.reshape(16, 16)  # [lz, lx]
                    tv_of = (sub_ty.T - MIN_Y + 1).astype(np.int32)
                    sub_of = of_grid[tv_lz0:tv_lz1, tv_lx0:tv_lx1]
                    of_grid[tv_lz0:tv_lz1, tv_lx0:tv_lx1] = np.where(v_t, np.maximum(sub_of, tv_of), sub_of)

        sections = List[Compound]()
        non_air_total = 0
        biome_tag = Compound({"palette": List[String]([String(self.default_biome)])})
        air_bs = Compound({"palette": List[Compound]([_blockstate_nbt_cached("minecraft:air")])})

        for sy in range(-4, 20):
            y_lo = sy << 4
            y_hi = y_lo + 15
            s_ov = sec_blocks.get(sy)
            tv_hits = has_tv and (tv_min_y <= y_hi and tv_max_y >= y_lo)

            if not s_ov and not tv_hits:
                sections.append(Compound({"Y": Byte(sy), "biomes": biome_tag, "block_states": air_bs}))
                continue

            if not tv_hits:
                # Pure sparse section (fast path for castle roofs, towers, sky)
                pal_list = ["minecraft:air"]
                pal_idx = {"minecraft:air": 0}
                arr = np.zeros(4096, dtype=np.uint16)
                for lx, ly, lz, spec in s_ov:
                    idx = pal_idx.get(spec)
                    if idx is None:
                        idx = len(pal_list)
                        pal_idx[spec] = idx
                        pal_list.append(spec)
                    arr[(ly << 8) | (lz << 4) | lx] = idx
                non_air_total += int(np.count_nonzero(arr))
                bs_tag = Compound({"palette": List[Compound]([_blockstate_nbt_cached(s) for s in pal_list])})
                if len(pal_list) > 1:
                    bits = max(4, (len(pal_list) - 1).bit_length())
                    bs_tag["data"] = pack_padded_longs_np(arr, bits)
                sections.append(Compound({"Y": Byte(sy), "biomes": biome_tag, "block_states": bs_tag}))
                continue

            # Vectorized NumPy synthesis for TerrainVolume section (16x16x16 in Y,Z,X order!)
            grid = np.zeros((16, 16, 16), dtype=np.uint16)  # [ly, lz, lx] using tv.palette IDs!
            ys = np.arange(y_lo, y_hi + 1, dtype=np.int16)[:, None, None]  # (16, 1, 1)
            v = sub_valid.T[None, :, :]          # (1, dz, dx)
            ty = sub_ty.T[None, :, :]
            clo = sub_clo.T[None, :, :]
            wt = sub_wt.T[None, :, :]
            kt = sub_kt.T[None, :, :]
            fl = sub_fl.T[None, :, :]
            tmat = sub_tmat.T[None, :, :]
            smat = sub_smat.T[None, :, :]

            sub_g = grid[:, tv_lz0:tv_lz1, tv_lx0:tv_lx1]

            # 1) Water column (ty < y <= wt)
            m_water = v & (ys > ty) & (ys <= wt)
            if np.any(m_water):
                sub_g[m_water] = tv.id_water

            # 2) Subsurface crust (clo <= y < ty) & bedrock
            m_sub = v & (ys >= clo) & (ys < ty)
            if np.any(m_sub):
                sub_g[m_sub] = np.broadcast_to(smat, sub_g.shape)[m_sub]
            if y_lo <= tv.bedrock_y <= y_hi:
                sub_g[tv.bedrock_y - y_lo, sub_valid.T] = tv.id_bedrock

            # 3) Surface top block (y == ty)
            m_top = v & (ys == ty)
            if np.any(m_top):
                sub_g[m_top] = np.broadcast_to(tmat, sub_g.shape)[m_top]

            # 4) Underwater Kelp forests (ty < y <= kt)
            m_kp = v & (kt > 0) & (ys > ty) & (ys < kt)
            if np.any(m_kp):
                sub_g[m_kp] = tv.id_kelp_plant
            m_kt = v & (kt > 0) & (ys == kt)
            if np.any(m_kt):
                sub_g[m_kt] = tv.id_kelp_tip

            # 5) Flora (seagrass, tall seagrass, glowing sea pickles, ferns, reeds, lily pads)
            if np.any(sub_fl):
                m1 = v & (ys == ty + 1)
                if np.any(m1):
                    sub_g[m1 & (fl == 1)] = tv.id_seagrass
                    sub_g[m1 & (fl == 2)] = tv.id_tall_sg_lo
                    sub_g[m1 & (fl == 3)] = tv.id_pickle_2
                    sub_g[m1 & (fl == 4)] = tv.id_pickle_3
                    sub_g[m1 & (fl == 5)] = tv.id_pickle_4
                    sub_g[m1 & (fl == 6)] = tv.id_fern
                    sub_g[m1 & (fl == 7)] = tv.id_grass
                    sub_g[m1 & (fl == 8)] = tv.id_lfern_lo
                    sub_g[m1 & ((fl == 9) | (fl == 10))] = tv.id_cane
                m2 = v & (ys == ty + 2)
                if np.any(m2):
                    sub_g[m2 & (fl == 2)] = tv.id_tall_sg_hi
                    sub_g[m2 & (fl == 8)] = tv.id_lfern_hi
                    sub_g[m2 & ((fl == 9) | (fl == 10))] = tv.id_cane
                m3 = v & (ys == ty + 3)
                if np.any(m3):
                    sub_g[m3 & (fl == 10)] = tv.id_cane
                ml = v & (fl == 11) & (wt > ty) & (ys == wt + 1)
                if np.any(ml):
                    sub_g[ml] = tv.id_lily

            # 6) Apply explicit air overrides (carved harbors, waterfalls, stairs)
            s_air_list = sec_air.get(sy)
            if s_air_list:
                for lx, ly, lz in s_air_list:
                    grid[ly, lz, lx] = 0

            # 7) Apply sparse overlay blocks (castle, boathouse, trees, ruins, waterfalls, boulders)
            extra_specs: list[str] = []
            extra_idx: dict[str, int] = {}
            base_n = len(tv.palette)
            if s_ov:
                for lx, ly, lz, spec in s_ov:
                    tid = tv._pidx.get(spec)
                    if tid is None:
                        tid = extra_idx.get(spec)
                        if tid is None:
                            tid = base_n + len(extra_specs)
                            extra_idx[spec] = tid
                            extra_specs.append(spec)
                    grid[ly, lz, lx] = tid

            flat = grid.reshape(4096)
            nz = int(np.count_nonzero(flat))
            non_air_total += nz
            if nz == 0:
                sections.append(Compound({"Y": Byte(sy), "biomes": biome_tag, "block_states": air_bs}))
                continue

            # Compact section palette to ONLY actually used block IDs (minimal bit-width & tiny .mca!)
            uniq, inv = np.unique(flat, return_inverse=True)
            if len(uniq) == 1:
                uid = int(uniq[0])
                spec = tv.palette[uid] if uid < base_n else extra_specs[uid - base_n]
                bs_tag = Compound({"palette": List[Compound]([_blockstate_nbt_cached(spec)])})
            else:
                pal_nbt = List[Compound]([
                    _blockstate_nbt_cached(tv.palette[int(u)] if int(u) < base_n else extra_specs[int(u) - base_n])
                    for u in uniq
                ])
                bits = max(4, (len(uniq) - 1).bit_length())
                bs_tag = Compound({
                    "palette": pal_nbt,
                    "data": pack_padded_longs_np(inv, bits),
                })

            sections.append(Compound({"Y": Byte(sy), "biomes": biome_tag, "block_states": bs_tag}))

        hm_packed = pack_padded_longs_np(height_top, 9)
        of_packed = pack_padded_longs_np(ocean_floor_top, 9)
        return Compound({
            "DataVersion": Int(DATA_VERSION_1201),
            "xPos": Int(cx),
            "zPos": Int(cz),
            "yPos": Int(-4),
            "Status": String("minecraft:full"),
            "LastUpdate": Long(0),
            "InhabitedTime": Long(0),
            "isLightOn": Byte(0),
            "sections": sections,
            "block_entities": List[Compound](chunk_bes),
            "block_ticks": List[Compound]([]),
            "fluid_ticks": List[Compound]([]),
            "Heightmaps": Compound({
                "WORLD_SURFACE": hm_packed,
                "MOTION_BLOCKING": hm_packed,
                "MOTION_BLOCKING_NO_LEAVES": hm_packed,
                "OCEAN_FLOOR": of_packed,
            }),
            "structures": Compound({"References": Compound({}), "starts": Compound({})}),
        }), non_air_total

    def _write_mca(self, path: Path, chunks_nbt: dict[tuple[int, int], Compound]) -> None:
        locations = bytearray(4096)
        timestamps = bytearray(4096)
        body = bytearray()
        cur_sector = 2

        for (lx, lz), nbt_obj in sorted(chunks_nbt.items()):
            f = nbtlib.File(nbt_obj)
            buf = io.BytesIO()
            f.write(buf)
            compressed = zlib.compress(buf.getvalue(), level=3)
            payload = struct.pack(">IB", len(compressed) + 1, 2) + compressed
            sectors = (len(payload) + 4095) // 4096
            padded = payload + b"\x00" * (sectors * 4096 - len(payload))

            idx = ((lx & 31) + (lz & 31) * 32) * 4
            loc_val = ((cur_sector & 0xFFFFFF) << 8) | (sectors & 0xFF)
            struct.pack_into(">I", locations, idx, loc_val)
            body.extend(padded)
            cur_sector += sectors

        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as fp:
            fp.write(locations)
            fp.write(timestamps)
            fp.write(body)

    def compute_neighbor_connections(self, moving_coords: set[tuple[int, int, int]] | None = None) -> dict:
        """Post-build neighbor connectivity pass for Minecraft 1.20.1 blockstates:
        - Glass panes (*_stained_glass_pane) & iron_bars: sets north/south/east/west=true|false
        - Walls (stone_brick_wall, deepslate_tile_wall): sets north/south/east/west=none|low|tall & up=true|false
        Strictly respects moving_coords so Create rotating stairs only connect within themselves!
        """
        moving = moving_coords or set()
        non_solid_tokens = (
            "air", "carpet", "candle", "sconce", "lantern", "brazier", "flag_",
            "banner", "goblet", "pancake", "cake", "platter", "switch", "chain",
            "chandelier", "statue", "cage", "globe", "book", "chair", "bench",
            "table", "sofa", "stool", "hourglass", "sorting_hat", "owl_lectern",
            "safety_gate", "lightning_rod", "water", "campfire", "slab", "stair",
            "trapdoor", "bar_panel",
        )

        def _is_full_solid(spec: str) -> bool:
            if not spec or spec == "minecraft:air":
                return False
            bname = spec.split("[", 1)[0]
            if bname.endswith("_pane") or bname == "minecraft:iron_bars" or bname.endswith("_wall"):
                return False
            if bname == "create:ornate_iron_window":
                return True
            return not any(tok in bname for tok in non_solid_tokens)

        def _pane_connects(spec: str) -> bool:
            if not spec or spec == "minecraft:air":
                return False
            bname = spec.split("[", 1)[0]
            if bname.endswith("_pane") or bname == "minecraft:iron_bars" or bname == "create:ornate_iron_window":
                return True
            return _is_full_solid(spec)

        def _wall_connects(spec: str) -> bool:
            if not spec or spec == "minecraft:air":
                return False
            bname = spec.split("[", 1)[0]
            if bname.endswith("_wall") or bname == "minecraft:iron_bars" or bname.endswith("_pane"):
                return True
            if bname == "decorative_blocks:stone_pillar":
                return True
            return _is_full_solid(spec)

        dirs = (("north", 0, -1), ("south", 0, 1), ("east", 1, 0), ("west", -1, 0))
        panes_updated = 0
        bars_updated = 0
        walls_updated = 0

        updates: dict[tuple[int, int, int], str] = {}
        for (x, y, z), spec in self.blocks.items():
            bname, props = parse_blockstate(spec)
            in_moving = (x, y, z) in moving

            if bname.endswith("_stained_glass_pane") or bname == "minecraft:iron_bars":
                new_props = dict(props)
                for dname, dx, dz in dirs:
                    np = (x + dx, y, z + dz)
                    if in_moving and np not in moving:
                        new_props[dname] = "false"
                        continue
                    if not in_moving and np in moving:
                        new_props[dname] = "false"
                        continue
                    nb = self.get(*np)
                    new_props[dname] = "true" if _pane_connects(nb) else "false"
                new_props.setdefault("waterlogged", "false")
                updates[(x, y, z)] = f"{bname}[" + ",".join(f"{k}={v}" for k, v in sorted(new_props.items())) + "]"
                if bname == "minecraft:iron_bars":
                    bars_updated += 1
                else:
                    panes_updated += 1

            elif bname in ("minecraft:stone_brick_wall", "minecraft:deepslate_tile_wall"):
                above = self.get(x, y + 1, z)
                above_bname = above.split("[", 1)[0] if above else ""
                above_is_wall = above_bname in ("minecraft:stone_brick_wall", "minecraft:deepslate_tile_wall")
                above_is_solid = _is_full_solid(above) or above_bname in ("minecraft:lantern", "decorative_blocks:brazier")

                new_props = dict(props)
                conn = {}
                for dname, dx, dz in dirs:
                    np = (x + dx, y, z + dz)
                    if in_moving != (np in moving):
                        conn[dname] = "none"
                        continue
                    nb = self.get(*np)
                    if _wall_connects(nb):
                        # Tall if directly below a solid full block or wall continuing upward
                        nb_above = self.get(x + dx, y + 1, z + dz)
                        is_tall = above_is_solid or (above_is_wall and _wall_connects(nb_above))
                        conn[dname] = "tall" if is_tall else "low"
                    else:
                        conn[dname] = "none"
                    new_props[dname] = conn[dname]

                # Straight continuous wall segments have up=false unless capped/corner/end/pillar!
                straight_ns = (conn["north"] != "none" and conn["south"] != "none" and conn["east"] == "none" and conn["west"] == "none")
                straight_ew = (conn["east"] != "none" and conn["west"] != "none" and conn["north"] == "none" and conn["south"] == "none")
                up_flag = (not (straight_ns or straight_ew)) or above_is_solid or (above != "" and not above_is_wall)
                new_props["up"] = "true" if up_flag else "false"
                new_props.setdefault("waterlogged", "false")
                updates[(x, y, z)] = f"{bname}[" + ",".join(f"{k}={v}" for k, v in sorted(new_props.items())) + "]"
                walls_updated += 1

        self.blocks.update(updates)
        print(f"  [OK] Neighbor connections computed: panes={panes_updated}, iron_bars={bars_updated}, walls={walls_updated}")
        return {"panes": panes_updated, "iron_bars": bars_updated, "walls": walls_updated}

    def mirror_z(self, painting_sizes: dict[str, tuple[int, int]] | None = None) -> None:
        """Reflect the entire world (blocks, terrain, air overrides, BEs, entities) across Z (z_new = -z_old)."""
        self.blocks = {(x, y, -z): mirror_blockstate_z(spec) for (x, y, z), spec in self.blocks.items()}
        self.air_overrides = {(x, y, -z) for (x, y, z) in self.air_overrides}
        if self.terrain_volume is not None:
            self.terrain_volume.mirror_z()

        def _flip_dir_str(d: str) -> str:
            if d == "north":
                return "south"
            if d == "south":
                return "north"
            return d

        new_bes: dict[tuple[int, int, int], Compound] = {}
        for (x, y, z), be in self.block_entities.items():
            nz = -z
            be["z"] = Int(nz)
            be_id = str(be["id"])
            if be_id == "hogwarts_core:brass_stair_switch":
                be["TargetZ"] = Int(-int(be["TargetZ"]))
            elif be_id == "hogwarts_core:stair_controller":
                be["PivotDz"] = Int(-int(be["PivotDz"]))
                if "DirA" in be:
                    be["DirA"] = String(_flip_dir_str(str(be["DirA"])))
                if "DirB" in be:
                    be["DirB"] = String(_flip_dir_str(str(be["DirB"])))
            elif be_id == "create:sequenced_gearshift":
                if "Instructions" in be:
                    for inst in be["Instructions"]:
                        if str(inst.get("Type", "")) == "TURN_ANGLE":
                            mod = str(inst.get("Modifier", ""))
                            if mod == "BACK":
                                inst["Modifier"] = String("FORWARD")
                            elif mod == "FORWARD":
                                inst["Modifier"] = String("BACK")
            new_bes[(x, y, nz)] = be
        self.block_entities = new_bes

        psizes = painting_sizes or {}
        ccw_old_map = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}
        facing_yaw_map = {0: 0.0, 1: 90.0, 2: 180.0, 3: 270.0}
        for ent in self.entities:
            eid = str(ent["id"])
            if eid == "create:super_glue":
                pos = ent["Pos"]
                pos[2] = Double(1.0 - float(pos[2]))
                old_fz = float(ent["From"][2])
                old_tz = float(ent["To"][2])
                ent["From"][2] = Double(-old_tz)
                ent["To"][2] = Double(-old_fz)
            elif eid == "minecraft:painting":
                wb, _hb = psizes.get(str(ent["variant"]), (1, 1))
                old_f = int(ent["facing"])
                ccw_old = ccw_old_map[old_f]
                new_f = {0: 2, 2: 0, 1: 1, 3: 3}[old_f]
                tx, ty, tz = int(ent["TileX"]), int(ent["TileY"]), int(ent["TileZ"])
                if old_f in (0, 2):
                    tx_new = tx + (ccw_old[0] if wb % 2 == 0 else 0)
                    tz_new = -tz
                else:
                    tx_new = tx
                    tz_new = -tz - (ccw_old[1] if wb % 2 == 0 else 0)
                ent["facing"] = Byte(new_f)
                ent["TileX"] = Int(tx_new)
                ent["TileZ"] = Int(tz_new)
                ent["Pos"] = List[Double]([Double(tx_new + 0.5), Double(ty + 0.5), Double(tz_new + 0.5)])
                ent["Rotation"] = List[Float]([Float(facing_yaw_map[new_f]), Float(0.0)])
            else:
                pos = ent["Pos"]
                pos[2] = Double(1.0 - float(pos[2]))
                rot = ent["Rotation"]
                rot[0] = Float((180.0 - float(rot[0])) % 360.0)
        print(f"  [OK] Z-mirror applied (z_new = -z_old): blocks={len(self.blocks)}, BEs={len(self.block_entities)}, entities={len(self.entities)}")

    def write_world(
        self,
        out_dir: Path,
        level_name: str = "Hogwarts 1:1",
        spawn: tuple[int, int, int] = (0, 65, -15),
        spawn_angle: float = 0.0,
        day_time: int = 13200,
        margin_chunks: int = 2,
    ) -> dict:
        out_dir = Path(out_dir)
        if out_dir.exists():
            # Safety snapshot of previous save before regenerating (prevents accidental loss!)
            backup_dir = out_dir.parent.parent.parent / "artifacts" / "backups" / f"{out_dir.name}_prev"
            if backup_dir.exists():
                shutil.rmtree(backup_dir, ignore_errors=True)
            backup_dir.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(out_dir, backup_dir, ignore=shutil.ignore_patterns("session.lock"))
            shutil.rmtree(out_dir)
        (out_dir / "region").mkdir(parents=True, exist_ok=True)
        (out_dir / "entities").mkdir(parents=True, exist_ok=True)

        # Bucket blocks, air overrides & block entities by chunk
        chunk_blocks: dict[tuple[int, int], dict[tuple[int, int, int], str]] = defaultdict(dict)
        chunk_air: dict[tuple[int, int], set[tuple[int, int, int]]] = defaultdict(set)
        chunk_bes: dict[tuple[int, int], list[Compound]] = defaultdict(list)

        for (x, y, z), spec in self.blocks.items():
            chunk_blocks[(x >> 4, z >> 4)][(x, y, z)] = spec
        for (x, y, z) in self.air_overrides:
            chunk_air[(x >> 4, z >> 4)].add((x, y, z))
        for (x, y, z), be in self.block_entities.items():
            chunk_bes[(x >> 4, z >> 4)].append(be)

        all_cxs = [cx for cx, _ in chunk_blocks]
        all_czs = [cz for _, cz in chunk_blocks]
        if self.terrain_volume is not None:
            all_cxs.extend([self.terrain_volume.x0 >> 4, self.terrain_volume.x1 >> 4])
            all_czs.extend([self.terrain_volume.z0 >> 4, self.terrain_volume.z1 >> 4])
        cxmin, cxmax = min(all_cxs) - margin_chunks, max(all_cxs) + margin_chunks
        czmin, czmax = min(all_czs) - margin_chunks, max(all_czs) + margin_chunks

        # Stream chunks region-by-region so huge 2560x2048+ worlds use minimal RAM!
        rxmin, rxmax = cxmin >> 5, cxmax >> 5
        rzmin, rzmax = czmin >> 5, czmax >> 5
        chunk_count = 0
        total_blocks = 0
        region_count = 0
        for rx in range(rxmin, rxmax + 1):
            for rz in range(rzmin, rzmax + 1):
                cmap: dict[tuple[int, int], Compound] = {}
                cx0 = max(cxmin, rx << 5)
                cx1 = min(cxmax, (rx << 5) + 31)
                cz0 = max(czmin, rz << 5)
                cz1 = min(czmax, (rz << 5) + 31)
                for cx in range(cx0, cx1 + 1):
                    for cz in range(cz0, cz1 + 1):
                        nbt_chunk, nb_chunk = self._build_chunk_nbt(
                            cx, cz,
                            chunk_blocks.get((cx, cz), {}),
                            chunk_bes.get((cx, cz), []),
                            chunk_air.get((cx, cz)),
                        )
                        cmap[(cx & 31, cz & 31)] = nbt_chunk
                        chunk_count += 1
                        total_blocks += nb_chunk
                if cmap:
                    self._write_mca(out_dir / "region" / f"r.{rx}.{rz}.mca", cmap)
                    region_count += 1
                del cmap

        # Bucket entities into entities/r.rx.rz.mca
        ent_chunks: dict[tuple[int, int], list[Compound]] = defaultdict(list)
        for ent in self.entities:
            pos = ent["Pos"]
            ex, ez = math.floor(float(pos[0])), math.floor(float(pos[2]))
            ent_chunks[(ex >> 4, ez >> 4)].append(ent)

        ent_regions: dict[tuple[int, int], dict[tuple[int, int], Compound]] = defaultdict(dict)
        for (cx, cz), elist in ent_chunks.items():
            rx, rz = cx >> 5, cz >> 5
            ent_regions[(rx, rz)][(cx & 31, cz & 31)] = Compound({
                "DataVersion": Int(DATA_VERSION_1201),
                "Position": IntArray([Int(cx), Int(cz)]),
                "Entities": List[Compound](elist),
            })

        for (rx, rz), emap in ent_regions.items():
            self._write_mca(out_dir / "entities" / f"r.{rx}.{rz}.mca", emap)

        # Write level.dat (1.20.1 DataVersion 3465)
        sx, sy, sz = spawn
        level = nbtlib.File(Compound({
            "Data": Compound({
                "DataVersion": Int(DATA_VERSION_1201),
                "version": Int(19133),
                "Version": Compound({
                    "Id": Int(DATA_VERSION_1201),
                    "Name": String("1.20.1"),
                    "Series": String("main"),
                    "Snapshot": Byte(0),
                }),
                "LevelName": String(level_name),
                "GameType": Int(1),
                "Difficulty": Byte(2),
                "DifficultyLocked": Byte(0),
                "allowCommands": Byte(1),
                "hardcore": Byte(0),
                "initialized": Byte(1),
                "Time": Long(1000),
                "DayTime": Long(day_time),
                "LastPlayed": Long(1798295000000),
                "SpawnX": Int(sx),
                "SpawnY": Int(sy),
                "SpawnZ": Int(sz),
                "SpawnAngle": Float(spawn_angle),
                "raining": Byte(0),
                "rainTime": Int(120000),
                "thundering": Byte(0),
                "thunderTime": Int(120000),
                "clearWeatherTime": Int(120000),
                "GameRules": Compound({
                    "doDaylightCycle": String("false"),
                    "doWeatherCycle": String("false"),
                    "doMobSpawning": String("false"),
                    "doFireTick": String("false"),
                    "keepInventory": String("true"),
                    "randomTickSpeed": String("0"),
                    "mobGriefing": String("false"),
                    "spawnRadius": String("0"),
                }),
                "WorldGenSettings": Compound({
                    "bonus_chest": Byte(0),
                    "generate_features": Byte(0),
                    "seed": Long(76129),
                    "dimensions": Compound({
                        "minecraft:overworld": Compound({
                            "type": String("minecraft:overworld"),
                            "generator": Compound({
                                "type": String("minecraft:flat"),
                                "settings": Compound({
                                    "biome": String(self.default_biome),
                                    "features": Byte(0),
                                    "lakes": Byte(0),
                                    "layers": List[Compound]([
                                        Compound({"block": String("minecraft:air"), "height": Int(1)})
                                    ]),
                                    "structure_overrides": List[String]([]),
                                }),
                            }),
                        })
                    }),
                }),
                "DataPacks": Compound({
                    "Disabled": List[String]([]),
                    "Enabled": List[String]([String("vanilla")]),
                }),
            })
        }), gzipped=True)
        level.save(out_dir / "level.dat")

        return {
            "blocks": total_blocks,
            "sparse_blocks": len(self.blocks),
            "block_entities": len(self.block_entities),
            "entities": len(self.entities),
            "chunks": chunk_count,
            "region_files": region_count,
            "entity_region_files": len(ent_regions),
            "chunk_bounds": [cxmin, cxmax, czmin, czmax],
        }
