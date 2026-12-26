import re
import zipfile
from pathlib import Path

mods = Path(r"C:\Users\rysla\Desktop\Проекты\Harry Potter\Hogwarts_1_20_1\game_instance\mods")
ids = set()
reqs = []

for jar in sorted(mods.glob("*.jar")):
    with zipfile.ZipFile(jar) as z:
        # check jar-in-jar too
        if "META-INF/mods.toml" in z.namelist():
            txt = z.read("META-INF/mods.toml").decode("utf-8", errors="replace")
            blocks = txt.split("[[dependencies.")
            for o in re.findall(r'modId\s*=\s*"([^"]+)"', blocks[0]):
                ids.add(o)
            for b in blocks[1:]:
                dep_id = re.search(r'modId\s*=\s*"([^"]+)"', b)
                mand = re.search(r"mandatory\s*=\s*(true|false)", b)
                if dep_id and mand and mand.group(1) == "true":
                    reqs.append((jar.name, dep_id.group(1)))
        for name in z.namelist():
            if name.startswith("META-INF/jarjar/") and name.endswith(".jar"):
                ids.add("jarjar:" + Path(name).name)
        if jar.name.startswith(("decorative_blocks", "beautify")):
            bs = sorted(
                n.split("/blockstates/")[-1][:-5]
                for n in z.namelist()
                if "/blockstates/" in n and n.endswith(".json")
            )
            print(f"{jar.name} ({len(bs)} blocks): {bs}")

print("\nInstalled modIds:", sorted(ids))
missing = [(j, d) for j, d in reqs if d not in ids and d not in ("forge", "minecraft", "flywheel", "ponder")]
print("MISSING REQUIRED DEPS:", missing)
