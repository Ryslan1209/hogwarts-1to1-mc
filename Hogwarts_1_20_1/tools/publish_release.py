"""Package & publish a Hogwarts 1:1 update release to GitHub Releases.

Builds:
  - hogwarts-core-update.zip       (custom mods, configs, shaderpacks, launcher scripts)
  - hogwarts-world-Hogwarts_1to1.zip (the Hogwarts_1to1 world save)
  - hogwarts-thirdparty-mods.zip   (20 third-party Forge 1.20.1 mod JARs; skipped with --skip-thirdparty)
  - Hogwarts-Mini-Launcher.zip     (~25 KB standalone starter for a fresh PC)
  - manifest.json                  (sizes, SHA-256 hashes, optional reused URLs)

Usage:
  python Hogwarts_1_20_1/tools/publish_release.py --version v1.0.0 --notes "..."
  python Hogwarts_1_20_1/tools/publish_release.py --version v1.0.1 --notes "..." --skip-thirdparty
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAME_DIR = ROOT / "game_instance"
STAGING_ROOT = ROOT / "artifacts" / "release_staging"
REPO = "Ryslan1209/hogwarts-1to1-mc"

README_INSTALL = """HOGWARTS 1:1 — МИНИ-ЛАУНЧЕР (Minecraft Forge 1.20.1)
========================================================

ЧТО НУЖНО НА ДРУГОМ ПК:
1. Windows 10/11 (Python НЕ нужен!)
2. Установленный один раз Minecraft Forge 1.20.1 (через любой лаунчер)

КАК УСТАНОВИТЬ И ИГРАТЬ:
1. ОБЯЗАТЕЛЬНО распакуйте этот ZIP-архив в обычную папку (ПКМ -> Извлечь все),
   например D:\\Hogwarts_1_20_1. Не запускайте .bat прямо из архива!
2. Запустите двойным кликом HOGWARTS_LAUNCHER.bat.
3. Нажмите «Установить / Обновить с GitHub» — лаунчер сам скачает моды и мир.
4. Нажмите «ИГРАТЬ В ХОГВАРТС 1:1».

ВАШИ ЛИЧНЫЕ СОХРАНЕНИЯ И МОДЫ В %APPDATA%\\.minecraft НЕ ЗАТРАГИВАЮТСЯ!
Все обновления подтягиваются напрямую с GitHub:
https://github.com/Ryslan1209/hogwarts-1to1-mc/releases
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(262144), b""):
            h.update(chunk)
    return h.hexdigest()


def add_tree(zf: zipfile.ZipFile, src_dir: Path, arc_prefix: str, exclude_names: set[str] | None = None) -> int:
    count = 0
    excl = exclude_names or set()
    for p in sorted(src_dir.rglob("*")):
        if not p.is_file():
            continue
        if p.name in excl:
            continue
        rel = p.relative_to(src_dir).as_posix()
        zf.write(p, f"{arc_prefix}/{rel}")
        count += 1
    return count


def fetch_prev_thirdparty_entry() -> dict | None:
    try:
        out = subprocess.check_output(
            ["gh", "release", "view", "--repo", REPO, "--json", "assets"],
            text=True,
            encoding="utf-8",
        )
        assets = json.loads(out).get("assets", [])
        m_asset = next((a for a in assets if a["name"] == "manifest.json"), None)
        if not m_asset:
            return None
        import urllib.request
        with urllib.request.urlopen(m_asset["url"], timeout=15) as r:
            prev_manifest = json.loads(r.read().decode("utf-8"))
        tp = prev_manifest.get("bundles", {}).get("thirdparty_mods")
        if tp:
            if tp.get("url"):
                return dict(tp)
            tp_asset = next((a for a in assets if a["name"] == tp["file"]), None)
            if tp_asset:
                tp = dict(tp)
                tp["url"] = tp_asset["url"]
                return tp
    except Exception:
        return None
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, help="Release tag, e.g. v1.0.0")
    ap.add_argument("--notes", default="Обновление Hogwarts 1:1", help="Release notes")
    ap.add_argument("--skip-thirdparty", action="store_true", help="Reuse previous release's thirdparty mods ZIP")
    ap.add_argument("--keep-staging", action="store_true", help="Keep staging ZIPs after upload")
    args = ap.parse_args()

    ver = args.version.strip()
    if not ver.startswith("v"):
        ver = "v" + ver

    out_dir = STAGING_ROOT / ver
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    bundles: dict[str, dict] = {}
    upload_files: list[Path] = []

    # 1. hogwarts-core-update.zip
    core_zip = out_dir / "hogwarts-core-update.zip"
    print("Building hogwarts-core-update.zip ...")
    with zipfile.ZipFile(core_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        n = 0
        for jar_pat in ("hogwarts_core-*.jar", "hogwarts_tooltip-*.jar"):
            for jar in sorted((GAME_DIR / "mods").glob(jar_pat)):
                zf.write(jar, f"game_instance/mods/{jar.name}")
                n += 1
        n += add_tree(zf, GAME_DIR / "config", "game_instance/config", exclude_names={"username-cache.json"})
        if (GAME_DIR / "shaderpacks").exists():
            n += add_tree(zf, GAME_DIR / "shaderpacks", "game_instance/shaderpacks")
        for rel in (
            "tools/hogwarts_launcher.ps1",
            "tools/launch_hogwarts_1201.py",
            "tools/hogwarts_launcher_gui.py",
            "PLAY_HOGWARTS.bat",
            "HOGWARTS_LAUNCHER.bat",
        ):
            p = ROOT / rel
            if p.exists():
                zf.write(p, rel)
                n += 1
    bundles["core_update"] = {
        "file": core_zip.name,
        "size": core_zip.stat().st_size,
        "sha256": sha256_file(core_zip),
    }
    upload_files.append(core_zip)
    print(f"  OK ({n} files, {core_zip.stat().st_size / 1048576:.2f} MB)")

    # 2. hogwarts-world-Hogwarts_1to1.zip
    world_src = GAME_DIR / "saves" / "Hogwarts_1to1"
    if not (world_src / "level.dat").exists():
        raise RuntimeError(f"World not found at {world_src}")
    world_zip = out_dir / "hogwarts-world-Hogwarts_1to1.zip"
    print("Building hogwarts-world-Hogwarts_1to1.zip ...")
    with zipfile.ZipFile(world_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        n = add_tree(zf, world_src, "game_instance/saves/Hogwarts_1to1")
    bundles["world"] = {
        "file": world_zip.name,
        "size": world_zip.stat().st_size,
        "sha256": sha256_file(world_zip),
    }
    upload_files.append(world_zip)
    print(f"  OK ({n} files, {world_zip.stat().st_size / 1048576:.2f} MB)")

    # 3. hogwarts-thirdparty-mods.zip (or reuse previous release URL)
    if args.skip_thirdparty:
        prev_tp = fetch_prev_thirdparty_entry()
        if not prev_tp:
            raise RuntimeError("--skip-thirdparty requested, but no previous thirdparty_mods release found!")
        bundles["thirdparty_mods"] = prev_tp
        print(f"Reusing thirdparty_mods from previous release: {prev_tp['url']}")
    else:
        tp_zip = out_dir / "hogwarts-thirdparty-mods.zip"
        print("Building hogwarts-thirdparty-mods.zip (ZIP_STORED) ...")
        with zipfile.ZipFile(tp_zip, "w", compression=zipfile.ZIP_STORED) as zf:
            n = 0
            for jar in sorted((GAME_DIR / "mods").glob("*.jar")):
                if jar.name.startswith("hogwarts_core") or jar.name.startswith("hogwarts_tooltip"):
                    continue
                zf.write(jar, f"game_instance/mods/{jar.name}")
                n += 1
        bundles["thirdparty_mods"] = {
            "file": tp_zip.name,
            "size": tp_zip.stat().st_size,
            "sha256": sha256_file(tp_zip),
        }
        upload_files.append(tp_zip)
        print(f"  OK ({n} JARs, {tp_zip.stat().st_size / 1048576:.2f} MB)")

    # 4. Hogwarts-Mini-Launcher.zip (tiny standalone starter)
    mini_zip = out_dir / "Hogwarts-Mini-Launcher.zip"
    print("Building Hogwarts-Mini-Launcher.zip ...")
    with zipfile.ZipFile(mini_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in (
            "HOGWARTS_LAUNCHER.bat",
            "PLAY_HOGWARTS.bat",
            "tools/hogwarts_launcher.ps1",
            "tools/hogwarts_launcher_gui.py",
            "tools/launch_hogwarts_1201.py",
        ):
            p = ROOT / rel
            if p.exists():
                zf.write(p, rel)
        zf.writestr("README_INSTALL.txt", README_INSTALL.encode("utf-8"))
    upload_files.append(mini_zip)
    print(f"  OK ({mini_zip.stat().st_size / 1024:.1f} KB)")

    # 5. manifest.json
    manifest = {
        "repo": REPO,
        "version": ver,
        "published_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "notes": args.notes,
        "min_forge": "1.20.1-47.2+",
        "bundles": bundles,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    upload_files.append(manifest_path)

    # 6. Publish to GitHub Releases via gh CLI
    exists = subprocess.run(
        ["gh", "release", "view", ver, "--repo", REPO],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ).returncode == 0

    if exists:
        print(f"Release {ver} exists — uploading updated assets (--clobber) ...")
        cmd = ["gh", "release", "upload", ver, "--repo", REPO, "--clobber"] + [str(p) for p in upload_files]
    else:
        print(f"Creating GitHub Release {ver} on {REPO} ...")
        cmd = [
            "gh", "release", "create", ver,
            "--repo", REPO,
            "--title", f"Hogwarts 1:1 {ver}",
            "--notes", args.notes,
            "--latest",
        ] + [str(p) for p in upload_files]

    rc = subprocess.run(cmd).returncode
    if rc != 0:
        raise RuntimeError(f"gh release command failed with exit code {rc}")

    if not args.keep_staging:
        shutil.rmtree(out_dir, ignore_errors=True)
        print(f"Cleaned up staging folder {out_dir}")

    print(f"PUBLISHED OK: https://github.com/{REPO}/releases/tag/{ver}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
