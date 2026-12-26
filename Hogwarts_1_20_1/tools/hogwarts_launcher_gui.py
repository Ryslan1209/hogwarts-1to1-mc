"""Hogwarts 1:1 GUI Mini-Launcher & GitHub Releases Auto-Updater.

Zero external dependencies (Python stdlib + Tkinter only).
Connects directly over HTTPS to public repo `Ryslan1209/hogwarts-1to1-mc`
GitHub Releases, verifies SHA-256 hashes from `manifest.json`, downloads only
changed bundles with live progress, backs up the existing world safely before
updating, and launches isolated Minecraft Forge 1.20.1.

CLI:
  python hogwarts_launcher_gui.py              # Open GUI
  python hogwarts_launcher_gui.py --check-only # Verify GitHub latest release & manifest
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GAME_DIR = ROOT / "game_instance"
STATE_FILE = GAME_DIR / ".launcher_state.json"
SETTINGS_FILE = GAME_DIR / "launcher_settings.json"
BACKUPS_DIR = ROOT / "artifacts" / "backups"
DOWNLOAD_DIR = ROOT / "artifacts" / "downloads"

GITHUB_REPO = "Ryslan1209/hogwarts-1to1-mc"
RELEASES_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
RELEASES_URL = f"https://github.com/{GITHUB_REPO}/releases"
REPO_URL = f"https://github.com/{GITHUB_REPO}"
USER_AGENT = "Hogwarts-1to1-MiniLauncher/1.0"

sys.path.insert(0, str(HERE))
import launch_hogwarts_1201 as core_launcher  # noqa: E402


# ============================================================================
# Shared JSON / Network / SHA-256 helpers
# ============================================================================

def load_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fetch_json_url(url: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_latest_release() -> tuple[dict, dict, dict[str, str]]:
    """Returns (release_json, manifest_json, asset_url_by_name)."""
    rel = fetch_json_url(RELEASES_API)
    assets = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}
    if "manifest.json" not in assets:
        raise RuntimeError(f"В релизе {rel.get('tag_name')} отсутствует manifest.json!")
    manifest = fetch_json_url(assets["manifest.json"])
    return rel, manifest, assets


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(262144), b""):
            h.update(chunk)
    return h.hexdigest()


def bundle_present_locally(key: str) -> bool:
    if key == "core_update":
        return (GAME_DIR / "mods" / "hogwarts_core-1.0.0.jar").exists() and (
            GAME_DIR / "mods" / "hogwarts_tooltip-1.0.0.jar"
        ).exists()
    if key == "world":
        return (GAME_DIR / "saves" / "Hogwarts_1to1" / "level.dat").exists()
    if key == "thirdparty_mods":
        mods_dir = GAME_DIR / "mods"
        if not mods_dir.exists():
            return False
        thirdparty = [
            p for p in mods_dir.glob("*.jar")
            if not p.name.startswith("hogwarts_core") and not p.name.startswith("hogwarts_tooltip")
        ]
        return len(thirdparty) >= 15
    return False


def compute_pending_bundles(manifest: dict, state: dict, include_world: bool = True) -> list[tuple[str, dict]]:
    installed_hashes = state.get("bundles", {})
    pending: list[tuple[str, dict]] = []
    for key in ("thirdparty_mods", "core_update", "world"):
        info = manifest.get("bundles", {}).get(key)
        if not info:
            continue
        if key == "world" and not include_world:
            continue
        local_ok = bundle_present_locally(key)
        same_hash = installed_hashes.get(key) == info.get("sha256")
        if not (local_ok and same_hash):
            pending.append((key, info))
    return pending


def fmt_mb(n_bytes: float) -> str:
    return f"{n_bytes / (1024 * 1024):.1f} MB"


# ============================================================================
# CLI Check-Only Mode (for automated testing)
# ============================================================================

def run_check_only() -> int:
    print(f"Checking latest release from https://github.com/{GITHUB_REPO} ...")
    rel, manifest, assets = fetch_latest_release()
    tag = rel.get("tag_name")
    bundles = manifest.get("bundles", {})
    print(f"LATEST RELEASE: {tag} (manifest version: {manifest.get('version')})")
    for key, info in bundles.items():
        fname = info["file"]
        url = info.get("url") or assets.get(fname, "")
        print(f"  - {key}: {fname} | {fmt_mb(info['size'])} | sha256={info['sha256'][:12]}... | url_ok={bool(url)}")
        if not url:
            print(f"ERROR: missing download URL for {key} ({fname})")
            return 1
    env = core_launcher.detect_environment()
    print(f"LOCAL ENV: mc_dir={env['mc_dir']} forge={env['version']} java={env['java']} ok={env['ok']}")
    print("CHECK-ONLY OK!")
    return 0


# ============================================================================
# Dark Hogwarts-Themed Tkinter GUI
# ============================================================================

BG = "#12151E"
PANEL = "#1A1F2C"
PANEL_ALT = "#212838"
GOLD = "#D8B25C"
GOLD_DIM = "#9C8144"
TEXT = "#EFE7D6"
MUTED = "#9AA4B8"
GREEN = "#3FA86F"
RED = "#D95B5B"
BLUE = "#5D8FE0"


def launch_gui() -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext, ttk

    app = tk.Tk()
    app.title("Hogwarts 1:1 — Mini-Launcher")
    app.geometry("760x640")
    app.minsize(700, 580)
    app.configure(bg=BG)

    style = ttk.Style(app)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure(
        "Gold.Horizontal.TProgressbar",
        troughcolor=PANEL_ALT,
        background=GOLD,
        bordercolor=PANEL,
        lightcolor=GOLD,
        darkcolor=GOLD_DIM,
    )
    style.configure(
        "Hog.TCombobox",
        fieldbackground=PANEL_ALT,
        background=PANEL_ALT,
        foreground=TEXT,
        arrowcolor=GOLD,
    )

    settings = load_json(SETTINGS_FILE)
    state = load_json(STATE_FILE)

    var_player = tk.StringVar(value=settings.get("player_name", "HarryPlayer"))
    var_ram = tk.StringVar(value=f"{settings.get('ram_gb', 6)} GB")
    var_shaders = tk.BooleanVar(value=bool(settings.get("shaders", False)))
    var_shader_pack = tk.StringVar(value=settings.get("shader_pack", "ComplementaryReimagined_r5.5.1.zip"))
    var_quickplay = tk.BooleanVar(value=bool(settings.get("quickplay", True)))
    var_update_world = tk.BooleanVar(value=True)
    var_mc_dir = tk.StringVar(value=settings.get("mc_dir", str(core_launcher.DEFAULT_MC)))
    var_java_path = tk.StringVar(value=settings.get("java_path", ""))

    latest_data: dict = {"rel": None, "manifest": None, "assets": {}}
    busy = {"flag": False}

    def persist_settings() -> None:
        ram_num = int(var_ram.get().split()[0])
        save_json(SETTINGS_FILE, {
            "player_name": var_player.get().strip() or "HarryPlayer",
            "ram_gb": ram_num,
            "shaders": bool(var_shaders.get()),
            "shader_pack": var_shader_pack.get(),
            "quickplay": bool(var_quickplay.get()),
            "mc_dir": var_mc_dir.get().strip(),
            "java_path": var_java_path.get().strip(),
        })

    # ---- HEADER ----
    hdr = tk.Frame(app, bg=PANEL, padx=20, pady=14, highlightthickness=1, highlightbackground=GOLD_DIM)
    hdr.pack(fill="x", padx=14, pady=(12, 8))
    left_h = tk.Frame(hdr, bg=PANEL)
    left_h.pack(side="left", fill="x", expand=True)
    tk.Label(
        left_h, text="⚡  HOGWARTS 1:1 — MINI-LAUNCHER",
        bg=PANEL, fg=GOLD, font=("Segoe UI", 16, "bold"),
    ).pack(anchor="w")
    tk.Label(
        left_h, text=f"Minecraft Forge 1.20.1  •  GitHub: {GITHUB_REPO}",
        bg=PANEL, fg=MUTED, font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(2, 0))

    right_h = tk.Frame(hdr, bg=PANEL)
    right_h.pack(side="right")
    lbl_local_ver = tk.Label(
        right_h, text=f"Установлено: {state.get('version', 'нет')}",
        bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold"),
    )
    lbl_local_ver.pack(anchor="e")
    lbl_remote_ver = tk.Label(
        right_h, text="GitHub: проверка...",
        bg=PANEL, fg=MUTED, font=("Segoe UI", 9),
    )
    lbl_remote_ver.pack(anchor="e", pady=(2, 0))

    # ---- ENVIRONMENT STATUS ----
    env_frame = tk.Frame(app, bg=PANEL, padx=16, pady=10, highlightthickness=1, highlightbackground="#2B3245")
    env_frame.pack(fill="x", padx=14, pady=(0, 8))
    tk.Label(env_frame, text="ОКРУЖЕНИЕ", bg=PANEL, fg=GOLD, font=("Segoe UI", 9, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 4))

    lbl_forge = tk.Label(env_frame, text="Forge 1.20.1: ...", bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
    lbl_forge.grid(row=1, column=0, sticky="w", padx=(0, 14))
    lbl_java = tk.Label(env_frame, text="Java 17: ...", bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
    lbl_java.grid(row=1, column=1, sticky="w", padx=(0, 14))
    lbl_pack = tk.Label(env_frame, text="Сборка: ...", bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
    lbl_pack.grid(row=1, column=2, sticky="w")

    path_row = tk.Frame(env_frame, bg=PANEL)
    path_row.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(8, 0))
    tk.Label(path_row, text=".minecraft:", bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(side="left")
    tk.Entry(path_row, textvariable=var_mc_dir, bg=PANEL_ALT, fg=TEXT, insertbackground=TEXT, relief="flat", width=44, font=("Segoe UI", 8)).pack(side="left", padx=(6, 4))

    def browse_mc() -> None:
        d = filedialog.askdirectory(title="Выберите папку .minecraft", initialdir=var_mc_dir.get() or str(core_launcher.DEFAULT_MC))
        if d:
            var_mc_dir.set(d)
            persist_settings()
            refresh_env()

    tk.Button(path_row, text="Обзор", command=browse_mc, bg=PANEL_ALT, fg=TEXT, relief="flat", padx=8, font=("Segoe UI", 8), cursor="hand2").pack(side="left", padx=(0, 10))
    env_frame.columnconfigure(2, weight=1)

    # ---- LAUNCH OPTIONS ----
    opt_frame = tk.Frame(app, bg=PANEL, padx=16, pady=10, highlightthickness=1, highlightbackground="#2B3245")
    opt_frame.pack(fill="x", padx=14, pady=(0, 8))
    tk.Label(opt_frame, text="ПАРАМЕТРЫ ЗАПУСКА И ОБНОВЛЕНИЯ", bg=PANEL, fg=GOLD, font=("Segoe UI", 9, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))

    tk.Label(opt_frame, text="Ник игрока:", bg=PANEL, fg=TEXT, font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w")
    tk.Entry(opt_frame, textvariable=var_player, bg=PANEL_ALT, fg=TEXT, insertbackground=TEXT, relief="flat", width=18, font=("Segoe UI", 9)).grid(row=1, column=1, sticky="w", padx=(6, 18))

    tk.Label(opt_frame, text="Память RAM:", bg=PANEL, fg=TEXT, font=("Segoe UI", 9)).grid(row=1, column=2, sticky="w")
    ram_cb = ttk.Combobox(opt_frame, textvariable=var_ram, values=["4 GB", "6 GB", "8 GB", "10 GB", "12 GB"], state="readonly", width=10, style="Hog.TCombobox")
    ram_cb.grid(row=1, column=3, sticky="w", padx=(6, 0))

    tk.Checkbutton(
        opt_frame, text="Включить шейдеры", variable=var_shaders,
        bg=PANEL, fg=TEXT, selectcolor=PANEL_ALT, activebackground=PANEL, activeforeground=GOLD, font=("Segoe UI", 9),
    ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(6, 0))

    shader_cb = ttk.Combobox(
        opt_frame, textvariable=var_shader_pack,
        values=["ComplementaryReimagined_r5.5.1.zip", "Fantasy_Shaders_v1.0.zip"],
        state="readonly", width=34, style="Hog.TCombobox",
    )
    shader_cb.grid(row=2, column=2, columnspan=2, sticky="w", padx=(6, 0), pady=(6, 0))

    tk.Checkbutton(
        opt_frame, text="Сразу загружать мир Hogwarts_1to1", variable=var_quickplay,
        bg=PANEL, fg=TEXT, selectcolor=PANEL_ALT, activebackground=PANEL, activeforeground=GOLD, font=("Segoe UI", 9),
    ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

    tk.Checkbutton(
        opt_frame, text="Обновлять мир (сделает резервную копию)", variable=var_update_world,
        bg=PANEL, fg=TEXT, selectcolor=PANEL_ALT, activebackground=PANEL, activeforeground=GOLD, font=("Segoe UI", 9),
    ).grid(row=3, column=2, columnspan=2, sticky="w", padx=(6, 0), pady=(4, 0))

    # ---- ACTION BUTTONS ----
    btn_frame = tk.Frame(app, bg=BG)
    btn_frame.pack(fill="x", padx=14, pady=(2, 8))

    btn_check = tk.Button(
        btn_frame, text="↻  Проверить обновления",
        bg=PANEL_ALT, fg=TEXT, activebackground="#2B3449", activeforeground=GOLD,
        relief="flat", padx=14, pady=10, font=("Segoe UI", 10, "bold"), cursor="hand2",
    )
    btn_check.pack(side="left", padx=(0, 8))

    btn_update = tk.Button(
        btn_frame, text="⬇  Установить / Обновить с GitHub",
        bg=GOLD_DIM, fg="#111319", activebackground=GOLD, activeforeground="#111319",
        relief="flat", padx=16, pady=10, font=("Segoe UI", 10, "bold"), cursor="hand2",
    )
    btn_update.pack(side="left", padx=(0, 8))

    btn_play = tk.Button(
        btn_frame, text="▶  ИГРАТЬ В ХОГВАРТС 1:1",
        bg=GREEN, fg="#FFFFFF", activebackground="#4CC280", activeforeground="#FFFFFF",
        relief="flat", padx=20, pady=10, font=("Segoe UI", 10, "bold"), cursor="hand2",
    )
    btn_play.pack(side="right", fill="x", expand=True)

    # ---- PROGRESS ----
    prog_frame = tk.Frame(app, bg=BG)
    prog_frame.pack(fill="x", padx=14, pady=(0, 6))
    lbl_status = tk.Label(prog_frame, text="Готов к работе.", bg=BG, fg=MUTED, font=("Segoe UI", 9))
    lbl_status.pack(anchor="w")
    progress = ttk.Progressbar(prog_frame, mode="determinate", maximum=100, style="Gold.Horizontal.TProgressbar")
    progress.pack(fill="x", pady=(4, 0))

    # ---- LOG PANEL ----
    log_box = scrolledtext.ScrolledText(
        app, bg="#0D1017", fg="#D9DFEB", insertbackground=GOLD,
        relief="flat", font=("Consolas", 9), height=11, wrap="word",
        highlightthickness=1, highlightbackground="#2B3245",
    )
    log_box.pack(fill="both", expand=True, padx=14, pady=(0, 8))

    def log(msg: str) -> None:
        ts = time.strftime("%H:%M:%S")
        app.after(0, lambda: (log_box.insert("end", f"[{ts}] {msg}\n"), log_box.see("end")))

    def set_status(msg: str, color: str = MUTED) -> None:
        app.after(0, lambda: lbl_status.config(text=msg, fg=color))

    def set_progress(pct: float) -> None:
        app.after(0, lambda: progress.config(value=max(0.0, min(100.0, pct))))

    def set_busy(flag: bool) -> None:
        busy["flag"] = flag
        st = "disabled" if flag else "normal"
        app.after(0, lambda: (btn_check.config(state=st), btn_update.config(state=st), btn_play.config(state=st)))

    def refresh_env() -> dict:
        env = core_launcher.detect_environment(mc_dir=var_mc_dir.get().strip() or None, java_override=var_java_path.get().strip() or None)
        if env["version"]:
            lbl_forge.config(text=f"● Forge: {env['version']}", fg=GREEN)
        else:
            lbl_forge.config(text="● Forge 1.20.1: НЕ НАЙДЕН", fg=RED)
        if env["java"]:
            lbl_java.config(text=f"● Java: OK", fg=GREEN)
        else:
            lbl_java.config(text="● Java 17: НЕ НАЙДЕНА", fg=RED)
        has_core = bundle_present_locally("core_update")
        has_world = bundle_present_locally("world")
        has_tp = bundle_present_locally("thirdparty_mods")
        if has_core and has_world and has_tp:
            lbl_pack.config(text="● Сборка: УСТАНОВЛЕНА", fg=GREEN)
        else:
            missing = [nm for ok, nm in ((has_tp, "моды"), (has_core, "ядро"), (has_world, "мир")) if not ok]
            lbl_pack.config(text=f"● Нужно скачать: {', '.join(missing)}", fg=GOLD)
        return env

    def do_check_updates() -> None:
        if busy["flag"]:
            return
        set_busy(True)
        set_status("Проверка последнего релиза на GitHub...", BLUE)
        def worker() -> None:
            try:
                rel, manifest, assets = fetch_latest_release()
                latest_data["rel"] = rel
                latest_data["manifest"] = manifest
                latest_data["assets"] = assets
                ver = manifest.get("version") or rel.get("tag_name", "?")
                cur_state = load_json(STATE_FILE)
                pending = compute_pending_bundles(manifest, cur_state, include_world=bool(var_update_world.get()))
                app.after(0, lambda: lbl_remote_ver.config(text=f"GitHub: {ver}", fg=GOLD))
                if pending:
                    total_sz = sum(info["size"] for _, info in pending)
                    names = ", ".join(k for k, _ in pending)
                    log(f"Доступно обновление {ver}: [{names}] ({fmt_mb(total_sz)}).")
                    if rel.get("body"):
                        log(f"Описание: {rel['body'].strip()[:400]}")
                    set_status(f"Доступно обновление {ver} ({fmt_mb(total_sz)}) — нажмите «Установить / Обновить».", GOLD)
                    app.after(0, lambda: btn_update.config(bg=GOLD, fg="#111319"))
                else:
                    log(f"У вас актуальная версия {ver}!")
                    set_status(f"Всё актуально ({ver}). Можно играть!", GREEN)
                    app.after(0, lambda: btn_update.config(bg=PANEL_ALT, fg=TEXT))
            except Exception as e:
                log(f"Ошибка проверки обновлений: {e}")
                set_status("Не удалось связаться с GitHub (проверьте интернет).", RED)
                app.after(0, lambda: lbl_remote_ver.config(text="GitHub: ошибка", fg=RED))
            finally:
                app.after(0, refresh_env)
                set_busy(False)
        threading.Thread(target=worker, daemon=True).start()

    def download_file(url: str, dest: Path, expected_size: int, label: str) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        t0 = time.monotonic()
        done = 0
        with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as out:
            total = int(resp.headers.get("Content-Length") or expected_size or 1)
            while True:
                chunk = resp.read(262144)
                if not chunk:
                    break
                out.write(chunk)
                done += len(chunk)
                pct = (done / total) * 100.0 if total else 0.0
                elapsed = max(0.05, time.monotonic() - t0)
                speed = (done / (1024 * 1024)) / elapsed
                set_progress(pct)
                set_status(f"Скачивание {label}: {fmt_mb(done)} / {fmt_mb(total)} ({pct:.0f}%, {speed:.1f} MB/s)", BLUE)

    def extract_bundle(key: str, zip_path: Path) -> None:
        if key == "world":
            world_dir = GAME_DIR / "saves" / "Hogwarts_1to1"
            if world_dir.exists():
                backup_dir = BACKUPS_DIR / "Hogwarts_1to1_prev"
                BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
                if backup_dir.exists():
                    shutil.rmtree(backup_dir, ignore_errors=True)
                log(f"Создаю резервную копию мира -> {backup_dir}")
                shutil.move(str(world_dir), str(backup_dir))
        if key == "core_update":
            mods_dir = GAME_DIR / "mods"
            if mods_dir.exists():
                for old_jar in list(mods_dir.glob("hogwarts_core*.jar")) + list(mods_dir.glob("hogwarts_tooltip*.jar")):
                    old_jar.unlink(missing_ok=True)
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(ROOT)

    def do_install_update() -> None:
        if busy["flag"]:
            return
        persist_settings()
        set_busy(True)
        set_progress(0)

        def worker() -> None:
            try:
                if not latest_data["manifest"]:
                    set_status("Получаю manifest.json с GitHub...", BLUE)
                    rel, manifest, assets = fetch_latest_release()
                    latest_data["rel"] = rel
                    latest_data["manifest"] = manifest
                    latest_data["assets"] = assets
                manifest = latest_data["manifest"]
                assets = latest_data["assets"]
                ver = manifest.get("version", "latest")
                cur_state = load_json(STATE_FILE)
                pending = compute_pending_bundles(manifest, cur_state, include_world=bool(var_update_world.get()))
                if not pending:
                    log(f"Все файлы уже актуальны ({ver})!")
                    set_status(f"Всё актуально ({ver}).", GREEN)
                    return

                cur_state.setdefault("bundles", {})
                for key, info in pending:
                    fname = info["file"]
                    url = info.get("url") or assets.get(fname)
                    if not url:
                        raise RuntimeError(f"Не найден URL для архива {fname}")
                    dest = DOWNLOAD_DIR / fname
                    log(f"Загрузка пакета '{key}' ({fname}, {fmt_mb(info['size'])})...")
                    download_file(url, dest, int(info.get("size", 0)), fname)
                    set_status(f"Проверка SHA-256 для {fname}...", GOLD)
                    got_sha = file_sha256(dest)
                    want_sha = info.get("sha256", "")
                    if want_sha and got_sha.lower() != want_sha.lower():
                        dest.unlink(missing_ok=True)
                        raise RuntimeError(f"SHA-256 не совпал для {fname}: {got_sha[:12]} != {want_sha[:12]}")
                    set_status(f"Распаковка {fname}...", GOLD)
                    log(f"Распаковываю {fname}...")
                    extract_bundle(key, dest)
                    dest.unlink(missing_ok=True)
                    cur_state["bundles"][key] = want_sha
                    cur_state["version"] = ver
                    save_json(STATE_FILE, cur_state)
                    log(f"Пакет '{key}' успешно установлен!")

                set_progress(100)
                app.after(0, lambda: lbl_local_ver.config(text=f"Установлено: {ver}"))
                app.after(0, lambda: lbl_remote_ver.config(text=f"GitHub: {ver}", fg=GREEN))
                app.after(0, lambda: btn_update.config(bg=PANEL_ALT, fg=TEXT))
                set_status(f"Обновление {ver} завершено! Нажмите «ИГРАТЬ В ХОГВАРТС 1:1».", GREEN)
                log(f"ГОТОВО: установлена версия {ver}.")
            except Exception as e:
                log(f"ОШИБКА обновления: {e}")
                set_status(f"Ошибка: {e}", RED)
                app.after(0, lambda: messagebox.showerror("Ошибка обновления", str(e)))
            finally:
                app.after(0, refresh_env)
                set_busy(False)

        threading.Thread(target=worker, daemon=True).start()

    def do_play() -> None:
        if busy["flag"]:
            return
        persist_settings()
        env = refresh_env()
        if not env["ok"]:
            messagebox.showwarning("Не хватает компонентов", "\n\n".join(env["errors"]))
            return
        if not (bundle_present_locally("core_update") and bundle_present_locally("thirdparty_mods")):
            messagebox.showwarning("Сборка не установлена", "Сначала нажмите «Установить / Обновить с GitHub».")
            return
        world_arg = "Hogwarts_1to1" if var_quickplay.get() else ""
        ram_num = int(var_ram.get().split()[0])
        cmd = [
            sys.executable,
            str(HERE / "launch_hogwarts_1201.py"),
            f"--world={world_arg}",
            f"--ram={ram_num}",
            f"--player={var_player.get().strip() or 'HarryPlayer'}",
            f"--shader-pack={var_shader_pack.get()}",
        ]
        if var_shaders.get():
            cmd.append("--shaders")
        if var_mc_dir.get().strip():
            cmd.append(f"--mc-dir={var_mc_dir.get().strip()}")
        if var_java_path.get().strip():
            cmd.append(f"--java={var_java_path.get().strip()}")
        log(f"Запуск Minecraft Forge 1.20.1 ({env['version']}, RAM={ram_num} GB, шейдеры={var_shaders.get()})...")
        set_status("Запуск Minecraft Forge 1.20.1...", GREEN)
        try:
            subprocess.Popen(cmd, cwd=str(ROOT), creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
            log("Клиент запущен! Это окно можно свернуть или закрыть.")
        except Exception as e:
            log(f"Ошибка запуска: {e}")
            messagebox.showerror("Ошибка запуска", str(e))

    btn_check.config(command=do_check_updates)
    btn_update.config(command=do_install_update)
    btn_play.config(command=do_play)

    # ---- FOOTER ----
    ftr = tk.Frame(app, bg=BG, padx=14, pady=6)
    ftr.pack(fill="x", side="bottom")

    def open_world_dir() -> None:
        p = GAME_DIR / "saves"
        p.mkdir(parents=True, exist_ok=True)
        os.startfile(str(p))

    tk.Button(ftr, text="Папка мира", command=open_world_dir, bg=PANEL, fg=MUTED, relief="flat", padx=10, font=("Segoe UI", 8), cursor="hand2").pack(side="left", padx=(0, 6))
    tk.Button(ftr, text="Открыть GitHub", command=lambda: webbrowser.open(RELEASES_URL), bg=PANEL, fg=MUTED, relief="flat", padx=10, font=("Segoe UI", 8), cursor="hand2").pack(side="left", padx=(0, 6))
    map_pdf = ROOT.parent / "MAP_HOGWARTS_1_1.pdf"
    if map_pdf.exists():
        tk.Button(ftr, text="Карта Хогвартса (PDF)", command=lambda: os.startfile(str(map_pdf)), bg=PANEL, fg=MUTED, relief="flat", padx=10, font=("Segoe UI", 8), cursor="hand2").pack(side="left", padx=(0, 6))
    tk.Label(ftr, text="Изолированная папка: game_instance/", bg=BG, fg="#5F687B", font=("Segoe UI", 8)).pack(side="right")

    refresh_env()
    log("Мини-лаунчер Hogwarts 1:1 запущен.")
    log(f"Источник обновлений: {REPO_URL}")
    app.after(300, do_check_updates)
    app.mainloop()
    return 0


if __name__ == "__main__":
    if "--check-only" in sys.argv:
        raise SystemExit(run_check_only())
    raise SystemExit(launch_gui())
