import json
import subprocess
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
import os

mods_dir = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1\game_instance\mods")

# 1. Verify Create AllBlockEntityTypes IDs
create_jar = mods_dir / "create-1.20.1-6.0.8.jar"
javap = Path(os.environ["APPDATA"]) / r".minecraft\runtime\java-runtime-delta\windows\java-runtime-delta\bin\javap.exe"
with zipfile.ZipFile(create_jar) as z, tempfile.TemporaryDirectory() as td:
    cls = "com/simibubi/create/AllBlockEntityTypes.class"
    z.extract(cls, td)
    out = subprocess.check_output([str(javap), "-c", "-p", str(Path(td) / cls)], text=True, errors="replace")
    print("=== Create BlockEntity IDs ===")
    for line in out.splitlines():
        if "String " in line and any(k in line.lower() for k in ["motor", "bearing", "sequenc", "gearshift", "pulse", "diode"]):
            print(" ", line.strip())

# 2. Verify every modded block ID & property used in grand_staircase_tower.py
check_blocks = [
    ("create", "cut_limestone_bricks"),
    ("create", "cut_limestone"),
    ("create", "cut_limestone_brick_stairs"),
    ("create", "cut_limestone_brick_slab"),
    ("create", "ornate_iron_window"),
    ("create", "mechanical_bearing"),
    ("create", "sequenced_gearshift"),
    ("create", "creative_motor"),
    ("supplementaries", "candle_holder"),
    ("supplementaries", "sconce"),
    ("supplementaries", "clock_block"),
    ("supplementaries", "cage"),
    ("supplementaries", "globe"),
    ("supplementaries", "globe_sepia"),
    ("supplementaries", "book_pile"),
    ("supplementaries", "goblet"),
    ("supplementaries", "pedestal"),
    ("supplementaries", "statue"),
    ("supplementaries", "flag_red"),
    ("supplementaries", "flag_green"),
    ("supplementaries", "flag_blue"),
    ("supplementaries", "flag_yellow"),
    ("supplementaries", "flag_purple"),
    ("amendments", "wall_lantern"),
    ("another_furniture", "dark_oak_table"),
    ("another_furniture", "dark_oak_chair"),
    ("another_furniture", "dark_oak_bench"),
    ("another_furniture", "red_sofa"),
    ("decorative_blocks", "stone_pillar"),
    ("decorative_blocks", "brazier"),
    ("decorative_blocks", "chandelier"),
    ("decorative_blocks", "chain"),
    ("decorative_blocks", "bar_panel"),
    ("beautify", "lamp_candelabra"),
    ("beautify", "bookstack"),
]

# Index all blockstates across all mod jars
bs_map = {}
for jar in mods_dir.glob("*.jar"):
    with zipfile.ZipFile(jar) as z:
        for n in z.namelist():
            if "/blockstates/" in n and n.endswith(".json"):
                parts = n.split("/")
                if len(parts) >= 4 and parts[0] == "assets":
                    modid = parts[1]
                    bname = parts[-1][:-5]
                    bs_map[(modid, bname)] = json.loads(z.read(n).decode("utf-8"))

print("\n=== Mod Block Verification ===")
for modid, bname in check_blocks:
    data = bs_map.get((modid, bname))
    if data is None:
        print(f"  MISSING: {modid}:{bname}")
    else:
        vs = list(data.get("variants", {}).keys())
        sample = vs[:3] if vs else ["<multipart>"]
        print(f"  OK: {modid}:{bname} -> {sample}")
