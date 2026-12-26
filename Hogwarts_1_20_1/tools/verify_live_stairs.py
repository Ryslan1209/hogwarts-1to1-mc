import io
import struct
import zlib
from collections import Counter
from pathlib import Path
import nbtlib

w = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1\game_instance\saves\Hogwarts_1to1")
blocks = {}
for mca in sorted((w / "region").glob("r.*.*.mca")):
    raw = mca.read_bytes()
    for i in range(1024):
        loc = struct.unpack_from(">I", raw, i * 4)[0]
        if not loc:
            continue
        off = (loc >> 8) * 4096
        length, comp = struct.unpack_from(">IB", raw, off)
        data = zlib.decompress(raw[off + 5 : off + 4 + length]) if comp == 2 else raw[off + 5 : off + 4 + length]
        c = nbtlib.File.parse(io.BytesIO(data))
        cx, cz = int(c["xPos"]), int(c["zPos"])
        for sec in c.get("sections", []):
            sy = int(sec["Y"])
            if sy < 4 or sy > 8:
                continue
            bs = sec["block_states"]
            pal = [
                str(p["Name"]) + ("[" + ",".join(f"{k}={v}" for k, v in p["Properties"].items()) + "]" if "Properties" in p else "")
                for p in bs["palette"]
            ]
            if len(pal) == 1:
                continue
            longs = bs["data"]
            bits = max(4, (len(pal) - 1).bit_length())
            per = 64 // bits
            mask = (1 << bits) - 1
            for k in range(4096):
                val = (int(longs[k // per]) & 0xFFFFFFFFFFFFFFFF) >> ((k % per) * bits)
                nm = pal[val & mask]
                if "carpeted_limestone_stair" in nm:
                    ly, lz, lx = k >> 8, (k >> 4) & 15, k & 15
                    blocks[(cx * 16 + lx, sy * 16 + ly, cz * 16 + lz)] = nm

specs = [
    (73, 80, "S1 SW (EAST <-> NORTH)"),
    (81, 88, "S2 NE (WEST <-> SOUTH)"),
    (89, 96, "S3 SW (EAST <-> NORTH)"),
    (97, 104, "S4 NE (WEST <-> SOUTH)"),
    (105, 112, "S5 SW (EAST <-> NORTH)"),
    (113, 120, "S6 NE (WEST <-> SOUTH)"),
]
for y0, y1, label in specs:
    st = [(x, y, z, v) for (x, y, z), v in blocks.items() if y0 <= y <= y1]
    print(f"{label}: treads={len(st)}", end="")
    if st:
        xs = [t[0] for t in st]
        zs = [t[2] for t in st]
        print(f" | X={min(xs)}..{max(xs)} Z={min(zs)}..{max(zs)} | {st[0][3]}")
    else:
        print(" | CURRENTLY ROTATING AS LIVE CONTRAPTION!")

print("\n=== Live Entities & Dropped Items Check ===")
ents = Counter()
dropped = Counter()
for mca in sorted((w / "entities").glob("r.*.*.mca")):
    raw = mca.read_bytes()
    for i in range(1024):
        loc = struct.unpack_from(">I", raw, i * 4)[0]
        if not loc:
            continue
        off = (loc >> 8) * 4096
        length, comp = struct.unpack_from(">IB", raw, off)
        data = zlib.decompress(raw[off + 5 : off + 4 + length]) if comp == 2 else raw[off + 5 : off + 4 + length]
        ec = nbtlib.File.parse(io.BytesIO(data))
        for e in ec.get("Entities", []):
            eid = str(e["id"])
            ents[eid] += 1
            if eid == "minecraft:item":
                dropped[str(e["Item"]["id"])] += int(e["Item"]["Count"])
            elif "contraption" in eid.lower():
                print("  LIVE CONTRAPTION:", eid, "Pos=", e.get("Pos"), "Angle=", e.get("Angle"),
                      "Blocks=", len(e.get("Contraption", {}).get("Blocks", {}).get("BlockList", [])))
print("Entity counts:", dict(ents))
print("Dropped items (MUST BE EMPTY):", dict(dropped))
