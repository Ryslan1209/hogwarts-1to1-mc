r"""Isolated Forge 1.20.1 launcher for Hogwarts 1:1 (multi-PC compatible).

Uses any installed Forge 1.20.1 version & Java 17+ read-only from
%APPDATA%\.minecraft (or a user-selected directory), while running in our
completely isolated Hogwarts_1_20_1/game_instance/ directory (never touches
user saves or mods!).

Supports official Forge installer profiles with `inheritsFrom` JSON merging
as well as standalone launcher profiles like "Forge 1.20.1".
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MC = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))) / ".minecraft"
GAME_DIR = ROOT / "game_instance"
LOG_DIR = ROOT / "artifacts" / "launch"
SETTINGS_FILE = GAME_DIR / "launcher_settings.json"


def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _parse_forge_ver(name: str) -> tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", name)]
    return tuple(nums) if nums else (0,)


def find_forge_version(mc_dir: Path) -> tuple[str | None, Path | None]:
    versions_dir = mc_dir / "versions"
    if not versions_dir.exists():
        return None, None
    preferred = versions_dir / "Forge 1.20.1"
    if (preferred / "Forge 1.20.1.json").exists():
        return "Forge 1.20.1", preferred
    candidates: list[tuple[tuple[int, ...], str, Path]] = []
    for sub in versions_dir.iterdir():
        if not sub.is_dir():
            continue
        nm = sub.name
        low = nm.lower()
        if "1.20.1" in low and "forge" in low and (sub / f"{nm}.json").exists():
            candidates.append((_parse_forge_ver(nm), nm, sub))
    if not candidates:
        return None, None
    candidates.sort(key=lambda t: t[0], reverse=True)
    _, best_name, best_dir = candidates[0]
    return best_name, best_dir


def find_java(mc_dir: Path, java_override: str | None = None) -> Path | None:
    checks: list[Path] = []
    if java_override:
        checks.append(Path(java_override))
    checks.extend([
        mc_dir / "runtime" / "java-runtime-gamma" / "windows" / "java-runtime-gamma" / "bin" / "java.exe",
        mc_dir / "runtime" / "java-runtime-gamma" / "windows-x64" / "java-runtime-gamma" / "bin" / "java.exe",
        mc_dir / "runtime" / "java-runtime-delta" / "windows" / "java-runtime-delta" / "bin" / "java.exe",
        mc_dir / "runtime" / "java-runtime-delta" / "windows-x64" / "java-runtime-delta" / "bin" / "java.exe",
    ])
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        checks.append(Path(java_home) / "bin" / "java.exe")
    for pattern in (
        r"C:\Program Files\Java\jdk-17*\bin\java.exe",
        r"C:\Program Files\Eclipse Adoptium\jdk-17*\bin\java.exe",
        r"C:\Program Files\Microsoft\jdk-17*\bin\java.exe",
        r"C:\Program Files\BellSoft\*17*\bin\java.exe",
        r"C:\Program Files\Zulu\*17*\bin\java.exe",
    ):
        base = Path(pattern.split("*")[0]).parent
        glob_pat = pattern[len(str(base)) + 1:]
        if base.exists():
            for match in sorted(base.glob(glob_pat), reverse=True):
                checks.append(match)
    for c in checks:
        if c and c.is_file():
            return c
    which_java = shutil.which("java")
    return Path(which_java) if which_java else None


def detect_environment(mc_dir: str | Path | None = None, java_override: str | None = None) -> dict:
    settings = load_settings()
    mc_path = Path(mc_dir or settings.get("mc_dir") or DEFAULT_MC)
    java_ovr = java_override or settings.get("java_path") or None
    ver_name, ver_dir = find_forge_version(mc_path)
    java_path = find_java(mc_path, java_ovr)
    errors = []
    if not mc_path.exists():
        errors.append(f"Папка .minecraft не найдена: {mc_path}")
    if not ver_name or not ver_dir:
        errors.append("Forge 1.20.1 не найден в versions/. Установите Minecraft Forge 1.20.1 один раз.")
    if not java_path:
        errors.append("Java 17 не найдена. Установите Eclipse Temurin 17 или запустите ванильный MC 1.20.1 один раз.")
    return {
        "mc_dir": mc_path,
        "version": ver_name,
        "ver_dir": ver_dir,
        "java": java_path,
        "ok": len(errors) == 0,
        "errors": errors,
    }


def _load_merged_meta(mc_dir: Path, ver_name: str, ver_dir: Path) -> tuple[dict, Path]:
    """Load version JSON and merge parent JSON when `inheritsFrom` is set."""
    meta = json.loads((ver_dir / f"{ver_name}.json").read_text(encoding="utf-8"))
    client_jar = ver_dir / f"{ver_name}.jar"
    parent_name = meta.get("inheritsFrom")
    if parent_name:
        parent_dir = mc_dir / "versions" / parent_name
        parent_json = parent_dir / f"{parent_name}.json"
        if not parent_json.exists():
            raise FileNotFoundError(
                f"Версия '{ver_name}' ссылается на '{parent_name}', но файл не найден: {parent_json}"
            )
        parent = json.loads(parent_json.read_text(encoding="utf-8"))
        merged = dict(parent)
        merged["id"] = meta.get("id", ver_name)
        merged["mainClass"] = meta.get("mainClass", parent.get("mainClass"))
        merged["assetIndex"] = meta.get("assetIndex") or parent.get("assetIndex")
        merged["libraries"] = list(meta.get("libraries", [])) + list(parent.get("libraries", []))
        p_args = parent.get("arguments", {})
        c_args = meta.get("arguments", {})
        merged["arguments"] = {
            "jvm": list(p_args.get("jvm", [])) + list(c_args.get("jvm", [])),
            "game": list(p_args.get("game", [])) + list(c_args.get("game", [])),
        }
        if not client_jar.exists():
            parent_jar = parent_dir / f"{parent_name}.jar"
            if parent_jar.exists():
                client_jar = parent_jar
        meta = merged
    if not client_jar.exists():
        raise FileNotFoundError(f"Client JAR не найден: {client_jar}")
    return meta, client_jar


def _rule_matches(rule: dict) -> bool:
    os_rule = rule.get("os", {})
    name = os_rule.get("name")
    arch = os_rule.get("arch")
    if name and name != "windows":
        return False
    if arch and arch not in ("x86_64", "amd64"):
        return False
    if rule.get("features"):
        return False
    return True


def _allowed(item: dict) -> bool:
    rules = item.get("rules")
    if not rules:
        return True
    allow = False
    for r in rules:
        if _rule_matches(r):
            allow = r.get("action") == "allow"
    return allow


def _maven_to_path(mc_dir: Path, coord: str) -> Path:
    parts = coord.split(":")
    group, artifact, version = parts[0], parts[1], parts[2]
    classifier = None
    ext = "jar"
    if "@" in version:
        version, ext = version.split("@", 1)
    if len(parts) >= 4:
        classifier = parts[3]
        if "@" in classifier:
            classifier, ext = classifier.split("@", 1)
    fname = f"{artifact}-{version}-{classifier}.{ext}" if classifier else f"{artifact}-{version}.{ext}"
    return mc_dir / "libraries" / Path(*group.split(".")) / artifact / version / fname


def _select_libraries(mc_dir: Path, meta: dict) -> list[Path]:
    out = []
    seen = set()
    for lib in meta.get("libraries", []):
        name = lib.get("name", "")
        if name.endswith(":natives-windows-arm64") or name.endswith(":natives-windows-x86"):
            continue
        if not _allowed(lib):
            continue
        art = lib.get("downloads", {}).get("artifact")
        if art and art.get("path"):
            p = mc_dir / "libraries" / art["path"]
        else:
            p = _maven_to_path(mc_dir, name)
        if p.exists() and str(p) not in seen:
            seen.add(str(p))
            out.append(p)
    return out


def prepare_options(
    enable_shaders: bool = False,
    shader_pack: str = "ComplementaryReimagined_r5.5.1.zip",
) -> None:
    GAME_DIR.mkdir(parents=True, exist_ok=True)
    opts = GAME_DIR / "options.txt"
    if not opts.exists():
        lines = [
            "lang:ru_ru",
            "pauseOnLostFocus:false",
            "renderDistance:12",
            "simulationDistance:10",
            "fov:0.0",
            "gamma:0.65",
            "guiScale:3",
            "soundCategory_master:0.8",
            "soundCategory_music:0.25",
            "soundCategory_block:1.0",
            "tutorialStep:none",
            "joinedFirstServer:true",
            "onboardAccessibility:false",
        ]
        opts.write_text("\n".join(lines) + "\n", encoding="utf-8")
    oculus_cfg = GAME_DIR / "config" / "oculus.properties"
    oculus_cfg.parent.mkdir(parents=True, exist_ok=True)
    oculus_cfg.write_text(
        f"enableShaders={'true' if enable_shaders else 'false'}\n"
        f"shaderPack={shader_pack}\n",
        encoding="utf-8",
    )


def build_command(
    world_folder: str | None = "Hogwarts_1to1",
    width: int = 1440,
    height: int = 900,
    ram_gb: int = 6,
    player_name: str = "HarryPlayer",
    mc_dir: str | Path | None = None,
    java_path: str | Path | None = None,
) -> list[str]:
    env = detect_environment(mc_dir=mc_dir, java_override=str(java_path) if java_path else None)
    if not env["ok"]:
        raise RuntimeError("\n".join(env["errors"]))

    mc_path: Path = env["mc_dir"]
    ver_name: str = env["version"]
    ver_dir: Path = env["ver_dir"]
    java_exe: Path = env["java"]

    meta, client = _load_merged_meta(mc_path, ver_name, ver_dir)
    libs = _select_libraries(mc_path, meta)
    cp = ";".join(str(p) for p in libs + [client])
    natives = ver_dir / "natives"
    if not natives.exists():
        natives = GAME_DIR / "natives"
        natives.mkdir(parents=True, exist_ok=True)
    assets = mc_path / "assets"
    user = (player_name or "HarryPlayer").strip()[:16] or "HarryPlayer"
    offline_uuid = uuid.uuid5(uuid.NAMESPACE_DNS, f"hogwarts.1to1.{user.lower()}").hex

    vals = {
        "natives_directory": str(natives),
        "launcher_name": "hogwarts-1to1-launcher",
        "launcher_version": "1.0",
        "classpath": cp,
        "classpath_separator": ";",
        "library_directory": str(mc_path / "libraries"),
        "auth_player_name": user,
        "version_name": ver_name,
        "game_directory": str(GAME_DIR),
        "assets_root": str(assets),
        "assets_index_name": meta["assetIndex"]["id"],
        "auth_uuid": offline_uuid,
        "auth_access_token": "0",
        "clientid": "0",
        "auth_xuid": "0",
        "user_type": "legacy",
        "version_type": "release",
        "resolution_width": str(width),
        "resolution_height": str(height),
    }

    def expand(s: str) -> str:
        return re.sub(r"\$\{(\w+)\}", lambda m: str(vals.get(m.group(1), m.group(0))), s)

    ram_gb = max(2, min(16, int(ram_gb)))
    jvm_args = [f"-Xms1G", f"-Xmx{ram_gb}G", "-XX:+UseG1GC"]
    seen_jvm = set()
    for item in meta.get("arguments", {}).get("jvm", []):
        if isinstance(item, str):
            val = expand(item)
            if val not in seen_jvm:
                jvm_args.append(val)
                seen_jvm.add(val)
        elif _allowed(item):
            vs = item.get("values", item.get("value", []))
            if isinstance(vs, str):
                vs = [vs]
            for v in vs:
                val = expand(v)
                if val not in seen_jvm:
                    jvm_args.append(val)
                    seen_jvm.add(val)

    game_args = []
    for item in meta.get("arguments", {}).get("game", []):
        if isinstance(item, str):
            game_args.append(expand(item))
        elif _allowed(item):
            vs = item.get("values", item.get("value", []))
            if isinstance(vs, str):
                vs = [vs]
            for v in vs:
                game_args.append(expand(v))

    game_args += ["--width", str(width), "--height", str(height)]
    if world_folder and (GAME_DIR / "saves" / world_folder / "level.dat").exists():
        game_args += ["--quickPlaySingleplayer", world_folder]

    return [str(java_exe)] + jvm_args + [meta["mainClass"]] + game_args


def main() -> int:
    settings = load_settings()
    dry = "--dry-run" in sys.argv
    shaders = "--shaders" in sys.argv or bool(settings.get("shaders", False))
    fg = "--foreground" in sys.argv
    world: str | None = "Hogwarts_1to1"
    ram_gb = int(settings.get("ram_gb", 6))
    player = str(settings.get("player_name", "HarryPlayer"))
    shader_pack = str(settings.get("shader_pack", "ComplementaryReimagined_r5.5.1.zip"))
    mc_dir = settings.get("mc_dir") or None
    java_path = settings.get("java_path") or None

    for arg in sys.argv[1:]:
        if arg.startswith("--world="):
            world = arg.split("=", 1)[1] or None
        elif arg.startswith("--ram="):
            ram_gb = int(arg.split("=", 1)[1])
        elif arg.startswith("--player="):
            player = arg.split("=", 1)[1]
        elif arg.startswith("--shader-pack="):
            shader_pack = arg.split("=", 1)[1]
        elif arg.startswith("--mc-dir="):
            mc_dir = arg.split("=", 1)[1]
        elif arg.startswith("--java="):
            java_path = arg.split("=", 1)[1]

    env = detect_environment(mc_dir=mc_dir, java_override=java_path)
    if dry:
        print(
            f"ENV mc_dir={env['mc_dir']} version={env['version']} "
            f"java={env['java']} ok={env['ok']}"
        )
        if not env["ok"]:
            for err in env["errors"]:
                print("ERROR:", err)
            return 1
        cmd = build_command(
            world_folder=world,
            ram_gb=ram_gb,
            player_name=player,
            mc_dir=mc_dir,
            java_path=java_path,
        )
        print(f"DRY RUN OK, cmd args: {len(cmd)}, ram={ram_gb}G, player={player}, shaders={shaders}")
        return 0

    prepare_options(enable_shaders=shaders, shader_pack=shader_pack)
    cmd = build_command(
        world_folder=world,
        ram_gb=ram_gb,
        player_name=player,
        mc_dir=mc_dir,
        java_path=java_path,
    )
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / "client_stdout.log"
    if fg:
        with open(log_path, "wb") as lf:
            p = subprocess.Popen(cmd, cwd=str(GAME_DIR), stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            (LOG_DIR / "pid.txt").write_text(str(p.pid), encoding="utf-8")
            print(f"RUNNING Forge 1.20.1 ({env['version']}) pid={p.pid} log={log_path}", flush=True)
            return p.wait()
    flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    lf = open(log_path, "wb")
    p = subprocess.Popen(
        cmd,
        cwd=str(GAME_DIR),
        stdout=lf,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        creationflags=flags,
    )
    (LOG_DIR / "pid.txt").write_text(str(p.pid), encoding="utf-8")
    print(f"LAUNCHED Forge 1.20.1 ({env['version']}) pid={p.pid} log={log_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
