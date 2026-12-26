# -*- coding: utf-8 -*-
"""
ХОГВАРТС 1:1 — ГЕНЕРАЛЬНЫЙ ПЛАН ВСЕЙ КАРТЫ (Вариант A · канон · Огромная Шотландия).
Векторный PDF (2 стр., matplotlib) + PNG-превью + встроенный геометрический аудит.
Все размеры зданий, мостов, дворов, стадиона и хижин выдержаны в честном масштабе 1:1 (1 блок = 1 м).
"""
from __future__ import annotations

import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import Polygon, Circle, Rectangle, Ellipse, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.patheffects as pe

OUT = r"C:\Users\rysla\Desktop\Проекты\Harry Potter\MAP_HOGWARTS_1_1.pdf"
rng = np.random.default_rng(20261226)

# ----------------------------- палитра -----------------------------
C_BG       = "#c8d7b2"
C_MEADOW   = "#bfd0a7"
C_HIGHLAND = "#cec7b4"
C_PEAK_E   = "#7d7768"
C_SNOW     = "#f5f3ed"
C_FOREST   = "#2c4f2f"
C_FOREST_E = "#172d16"
C_LAKE     = ["#c4e1ee", "#9ecbe2", "#74b1d2", "#4c8eb5", "#2c6b92", "#1c4e6f"]
C_LAKE_E   = "#1a4661"
C_CASTLE   = "#97948e"
C_CASTLE_D = "#7a7770"
C_CASTLE_E = "#3d3a35"
C_HALL     = "#b39f79"
C_COURT    = "#c5bfb0"
C_BRIDGE   = "#8c765a"
C_ROAD     = "#b89f72"
C_ROAD_E   = "#846f4a"
C_RAIL     = "#3b3b3b"
C_VILLAGE  = "#cbb07e"
C_TUNNEL   = "#9e2b25"
C_BOAT     = "#175e8a"

# ============================================================
# 1. ГЕОМЕТРИЯ ЧЁРНОГО ОЗЕРА (ЮГ, ~2530 × 1970 м, глубина 60–80 м)
# ============================================================
LAKE_CX, LAKE_CZ = 0.0, 1140.0
LAKE_RX, LAKE_RZ = 1220.0, 960.0
TH = np.linspace(0, 2 * np.pi, 3600, endpoint=False)

def _ang_diff(a: np.ndarray, b: float) -> np.ndarray:
    return (a - b + np.pi) % (2 * np.pi) - np.pi

_r_warp = (
    1.0
    + 0.045 * np.sin(3 * TH + 0.5)
    + 0.032 * np.sin(5 * TH - 1.1)
    + 0.022 * np.sin(8 * TH + 2.0)
    + 0.012 * np.sin(13 * TH + 0.4)
)
# Плавные отступы на СЗ и СВ (сухие склоны под Хагрида, Совятню и дорогу от Виадука)
_nw_pull      = -0.145 * np.exp(-0.5 * (_ang_diff(TH, -1.96) / 0.25) ** 2)
_ne_pull      = -0.090 * np.exp(-0.5 * (_ang_diff(TH, -1.08) / 0.26) ** 2)
# Бухта Лодочного сарая ровно под Большим залом (X=0 -> Z≈132, сарай Z=126..152)
_castle_cove  =  0.068 * np.exp(-0.5 * (_ang_diff(TH, -np.pi / 2) / 0.036) ** 2)
# Бухта рифа Слизерина западнее утёса Большого зала (X≈-55 -> Z≈122)
_slyth_cove   =  0.045 * np.exp(-0.5 * (_ang_diff(TH, -np.pi / 2 - 0.048) / 0.022) ** 2)
# Пристань первокурсников на восточном берегу у Станции Хогсмид (Z≈680, X≈+1070)
_station_cove =  0.045 * np.exp(-0.5 * (_ang_diff(TH, -0.44) / 0.09) ** 2)

_r_tot = _r_warp + _nw_pull + _ne_pull + _castle_cove + _slyth_cove + _station_cove
LX = LAKE_CX + LAKE_RX * _r_tot * np.cos(TH)
LZ = LAKE_CZ + LAKE_RZ * _r_tot * np.sin(TH)
lake_path = Path(np.c_[LX, LZ])

def lake_shore_x(z_target: float, side: str = "east") -> float:
    mask = (np.abs(LZ - z_target) < 18) & ((LX > 0) if side == "east" else (LX < 0))
    return float(LX[mask].max() if side == "east" else LX[mask].min())

def lake_shore_z_north(x_target: float) -> float:
    mask = (np.abs(LX - x_target) < 14) & (LZ < LAKE_CZ)
    return float(LZ[mask].min())

# Точные береговые привязки
PIER_X = round(lake_shore_x(680.0, "east"), 1)
WF_EAST_X = round(lake_shore_x(1350.0, "east"), 1)
WF_SW_X = round(lake_shore_x(1720.0, "west"), 1)

# 7 природных шотландских островов (все строго внутри озера)
ISLANDS = [
    (-380,  860,  85, 55, 1, "Сосновый утёс"),
    ( 210, 1080,  75, 50, 2, "Туманный шхер"),
    (-720, 1460, 145, 90, 3, "Большой остров"),
    ( 460, 1580,  95, 62, 4, "Восточный кряж"),
    (-960,  980,  72, 48, 5, "Западный островок"),
    ( 820, 1060,  70, 46, 6, "Остров маяка"),
    (-140, 1840, 105, 65, 7, "Южный шпиль"),
]

# ============================================================
# 2. ЗАПРЕТНЫЙ ЛЕС (ЗАПАД / СЕВЕРО-ЗАПАД)
# ============================================================
_fp = [
    [-2000.0, -1420.0],
    [-560.0,  -1420.0],
    [-560.0,   -400.0],
    [-520.0,   -240.0],
    [-515.0,    -60.0],
    [-485.0,     60.0],
    [-465.0,    220.0],
]
for z_step in range(300, 2150, 25):
    mask = (np.abs(LZ - z_step) < 20) & (LX < 0)
    if np.any(mask):
        xw = float(LX[mask].min()) - 55.0
        _fp.append([round(min(-465.0, xw), 1), float(z_step)])
    else:
        _fp.append([-1080.0, float(z_step)])
_fp.append([-1080.0, 2180.0])
_fp.append([-2000.0, 2180.0])

FP_ARR = np.array(_fp, float)
FX, FZ = FP_ARR[:, 0], FP_ARR[:, 1]
forest_path = Path(FP_ARR)
FOREST_AREA_KM2 = 0.5 * abs(np.dot(FX, np.roll(FZ, -1)) - np.dot(FZ, np.roll(FX, -1))) / 1e6
FOREST_W = int(round(FX.max() - FX.min()))
FOREST_H = int(round(FZ.max() - FZ.min()))

# ============================================================
# 3. ЗАМОК ХОГВАРТС — СТРОГИЙ 1:1 (БЕЗ ПЕРЕСЕЧЕНИЙ, БЕЗ «КОРОБКИ»)
#    Объекты №1–3 (Z-отзеркалены в канон: озеро южнее замка) + остальные крылья
# ============================================================
# Формат: (key, label_p2, x0, z0, x1, z1, shape, color)
CASTLE_PARTS = [
    ("stair",   "Башня Парадной\nлестницы\n44×44 м",          -22,  -22,   22,   22, "rect",   "#87837c"),
    ("ehall",   "Входной\nхолл\n36×22 м",                     -18,   22,   18,   44, "rect",   "#a49b8c"),
    ("great",   "Большой зал\n40×72 м\n(внутри 31×67)",       -20,   44,   20,  116, "rect",   C_HALL),
    ("boat",    "Лодочный\nсарай 28×26",                      -14,  126,   14,  152, "rect",   "#7c6750"),
    ("cstairs", "Скальный\nподъём",                            20,   44,   31,  134, "rect",   "#a99e8b"),
    ("gryff",   "Башня\nГриффиндора\nØ30 м",                  -52,  -15,  -22,   15, "circle", "#8b7e78"),
    ("head",    "Кабинет\nДамблдора\nØ26 м",                  -30,  -48,   -4,  -22, "circle", "#848086"),
    ("hosp",    "Западное крыло и\nБольничное крыло\n40×28 м",-92,  -14,  -52,   14, "rect",   "#9d9992"),
    ("clock",   "Часовая\nбашня\n30×36 м",                   -122,  -18,  -92,   18, "rect",   "#837f78"),
    ("ccourt",  "Часовой\nдвор\n40×38 м",                    -122,   18,  -82,   56, "rect",   C_COURT),
    ("vcourt",  "Входной двор\n(Виадук-двор)\n58×32 м",        22,   12,   76,   44, "rect",   C_COURT),
    ("viaduct", "Каменный виадук · 90×14 м",                   76,   22,  166,   36, "rect",   "#959088"),
    ("quad",    "Квадратный двор\nи учебные крылья\n80×74 м",  -4,  -96,   76,  -22, "quad",   "#97938b"),
    ("raven",   "Башня\nКогтеврана\nØ30 м",                   -34,  -96,   -4,  -66, "circle", "#7a8594"),
    ("astro",   "Астрономическая\nбашня\n32×32 · Y=230",       18, -128,   50,  -96, "rect",   "#7a787e"),
    ("bell",    "Колокольни\n32×32 м",                         76,  -96,  108,  -64, "rect",   "#86827b"),
    ("lib",     "Библиотека\n36×52 м",                         76,  -64,  112,  -12, "rect",   "#9a9183"),
]

# Крытый деревянный мост (наклонный, от Часового двора (-122, 37) к Кругу камней (-202, 62))
WOOD_BRIDGE_POLY = np.array([
    [-122.0, 32.0],
    [-202.0, 57.0],
    [-200.0, 67.0],
    [-122.0, 42.0],
], float)

# ============================================================
# 4. УГОДЬЯ (GROUNDS) — ЧЕСТНЫЕ 1:1 КООРДИНАТЫ И РАЗМЕРЫ
# ============================================================
GREENHOUSES = [
    (128, -74, 144, -42),  # 16×32 м
    (150, -74, 166, -42),  # 16×32 м
    (172, -74, 188, -42),  # 16×32 м
]
QUIDDITCH = dict(cx=-350.0, cz=-140.0, w_outer=186.0, h_outer=96.0, w_field=152.0, h_field=55.0)
STONE_CIRCLE = dict(cx=-255.0, cz=75.0, r=12.0)        # Ø24 м
OWLERY       = dict(cx=-270.0, cz=185.0, r=8.0)        # Ø16 м на ЮЗ утёсе над озером
HAGRID       = dict(cx=-395.0, cz=155.0, w=14.0, h=10.0) # сруб 14×10 м + огород/загон
WILLOW       = dict(cx=310.0,  cz=-170.0, r=8.0)       # Ø16 м, на открытом холме угодий!
MAIN_GATES   = dict(cx=270.0,  cz=-340.0, w=24.0, h=8.0)
SHRIEKING    = dict(cx=430.0,  cz=-560.0, w=16.0, h=14.0) # 16×14 м на окраине Хогсмида!

# Хогсмид (северо-восток, органическая деревня ~420×280 м вдоль Главной улицы)
HOGSMEADE_CENTER = (660.0, -780.0)
HOGSMEADE_STREET = [(490, -650), (575, -715), (660, -775), (750, -825), (845, -860)]
HOGSMEADE_BUILDINGS = [
    (520, -692, 18, 14, "Три метлы"),
    (556, -720, 16, 13, "Сладкое королевство"),
    (600, -752, 16, 12, "Зонко"),
    (644, -782, 18, 14, "Дервиш и Бэнгз"),
    (690, -808, 16, 13, "Совиная почта"),
    (738, -834, 18, 14, "Кабанья голова"),
    (785, -856, 15, 12, "Мадам Паддифут"),
    (542, -662, 14, 11, ""),
    (586, -692, 15, 12, ""),
    (628, -722, 14, 11, ""),
    (676, -752, 15, 12, ""),
    (722, -778, 14, 11, ""),
    (768, -802, 14, 12, ""),
    (812, -826, 15, 12, ""),
]

# Станция Хогсмид — на ВОСТОЧНОМ берегу Чёрного озера (1:1 платформа 48×18 м)
STATION = dict(x0=1120.0, z0=658.0, w=48.0, h=18.0)
STATION_PIER = (PIER_X, 680.0)

# Железная дорога Хогвартс-экспресс (из СВ нагорья через виадук Гленфиннан к Станции Хогсмид)
RAIL_PTS = [
    (1990, -860), (1860, -660), (1730, -440), (1640, -240),
    (1560, -20),  (1480, 190),  (1380, 390),  (1260, 550),
    (1144, 667),  (1110, 740),
]
GLENFINNAN_VIADUCT = [(1730, -440), (1640, -240)]

# Дороги и тропы (проверяются на 0% наложений с водой и лесом!)
ROADS = {
    "main_hogsmeade": [(166, 29), (205, -20), (205, -140), (230, -255), (270, -340),
                       (355, -455), (435, -590), (490, -650), (575, -715), (660, -775), (750, -825), (845, -860)],
    "carriage_station": [(1144, 658), (1185, 520), (1145, 355), (960, 145),
                         (700, -45), (460, -210), (315, -310), (270, -340)],
    "hagrid_path": [(-201, 62), (-255, 75), (-320, 115), (-388, 155)],
    "owlery_path": [(-255, 75), (-265, 130), (-270, 185)],
    "quidditch_path": [(-92, -14), (-165, -72), (-257, -140)],
    "greenhouse_path": [(108, -68), (128, -58)],
    "station_pier_path": [(1120, 670), (PIER_X + 6, 680)],
}

# Лодочный маршрут первокурсников (100% по воде Чёрного озера!)
BOAT_ROUTE = [(PIER_X - 20, 692), (820, 655), (540, 535), (260, 415), (85, 285), (0, 152)]

# Подземные тайные ходы (канон)
TUNNEL_WILLOW_SHACK = [(WILLOW["cx"], WILLOW["cz"]), (SHRIEKING["cx"], SHRIEKING["cz"])]
TUNNEL_ONE_EYED_WITCH = [(45, -62), (564, -714)]  # от 3-го этажа Квадратного двора -> Сладкое королевство

# Горные ручьи, питающие оба водопада (из нагорья точно к берегам озера)
STREAM_EAST = [(1580, 1210), (1440, 1280), (1320, 1330), (WF_EAST_X + 4, 1350)]
STREAM_SW   = [(-1420, 1650), (-1240, 1690), (-1110, 1712), (WF_SW_X - 4, 1720)]

# Косой переулок (изолированная зона телепортации Floo, ЮВ угол)
DIAGON_BOX = (1460, 1540, 480, 480)

# ============================================================
# 5. ВСТРОЕННЫЙ ГЕОМЕТРИЧЕСКИЙ АУДИТ (FAIL-FAST)
# ============================================================
def _rect_frac(x0: float, z0: float, x1: float, z1: float, path: Path, step: float = 2.0) -> float:
    xs = np.arange(x0, x1 + 0.1, step)
    zs = np.arange(z0, z1 + 0.1, step)
    gx, gz = np.meshgrid(xs, zs)
    return float(path.contains_points(np.c_[gx.ravel(), gz.ravel()]).mean() * 100.0)

def _polyline_frac(pts: list[tuple[float, float]], path: Path) -> float:
    hits = tot = 0
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        for t in np.linspace(0.0, 1.0, 80):
            tot += 1
            if path.contains_point((x1 + (x2 - x1) * t, z1 + (z2 - z1) * t)):
                hits += 1
    return 100.0 * hits / max(tot, 1)

def run_audit() -> dict[str, float]:
    # 1) Замок ↔ Замок
    castle_ov = 0
    for i in range(len(CASTLE_PARTS)):
        for j in range(i + 1, len(CASTLE_PARTS)):
            n1, _, x1, z1, X1, Z1, _, _ = CASTLE_PARTS[i]
            n2, _, x2, z2, X2, Z2, _, _ = CASTLE_PARTS[j]
            if min(X1, X2) - max(x1, x2) > 0 and min(Z1, Z2) - max(z1, z2) > 0:
                raise RuntimeError(f"Castle overlap: {n1} <-> {n2}")
    # 2) Все наземные постройки ↔ озеро и лес (кроме Лодочного сарая — он причал на воде!)
    ground_boxes = [
        ("Grand Staircase Tower", -22, -22, 22, 22),
        ("Great Hall", -20, 44, 20, 116),
        ("Clock Tower", -122, -18, -92, 18),
        ("Greenhouses", 128, -74, 188, -42),
        ("Stone Circle", -267, 63, -243, 87),
        ("Owlery", -278, 177, -262, 193),
        ("Hagrid Hut", -402, 150, -388, 160),
        ("Quidditch Pitch", -443, -188, -257, -92),
        ("Whomping Willow", 302, -178, 318, -162),
        ("Main Gates", 258, -344, 282, -336),
        ("Shrieking Shack", 422, -567, 438, -553),
        ("Hogsmeade Station", 1120, 658, 1168, 676),
        ("Diagon Alley", 1460, 1540, 1940, 2020),
    ]
    for nm, x0, z0, x1, z1 in ground_boxes:
        fl = _rect_frac(x0, z0, x1, z1, lake_path)
        ff = _rect_frac(x0, z0, x1, z1, forest_path)
        if fl > 0.0 or ff > 0.0:
            raise RuntimeError(f"Overlap detected for {nm}: lake={fl:.1f}%, forest={ff:.1f}%")
    boat_in_lake = _rect_frac(-14, 126, 14, 152, lake_path)
    # 3) Все дороги ↔ озеро и лес
    for rname, rpts in ROADS.items():
        rl = _polyline_frac(rpts, lake_path)
        rf = _polyline_frac(rpts, forest_path)
        if rl > 0.0 or rf > 0.0:
            raise RuntimeError(f"Road overlap {rname}: lake={rl:.1f}%, forest={rf:.1f}%")
    # 4) Лодочный маршрут 100% на воде
    boat_route_water = _polyline_frac(BOAT_ROUTE, lake_path)
    if boat_route_water < 99.0:
        raise RuntimeError(f"Boat route leaves water: {boat_route_water:.1f}%")
    # 5) Все 7 островов 100% внутри озера
    for ix, iz, irx, irz, _, inm in ISLANDS:
        ang = np.linspace(0, 2 * np.pi, 72)
        pts = np.c_[ix + irx * 1.15 * np.cos(ang), iz + irz * 1.15 * np.sin(ang)]
        if lake_path.contains_points(pts).mean() < 1.0:
            raise RuntimeError(f"Island {inm} touches shoreline!")
    willow_to_shack = math.hypot(SHRIEKING["cx"] - WILLOW["cx"], SHRIEKING["cz"] - WILLOW["cz"])
    boat_len = sum(math.hypot(x2 - x1, z2 - z1) for (x1, z1), (x2, z2) in zip(BOAT_ROUTE, BOAT_ROUTE[1:]))
    res = {
        "castle_overlaps": castle_ov,
        "boathouse_water_pct": round(boat_in_lake, 1),
        "boat_route_water_pct": round(boat_route_water, 1),
        "willow_shack_m": round(willow_to_shack, 1),
        "boat_route_m": round(boat_len, 1),
        "lake_w": round(float(LX.max() - LX.min()), 1),
        "lake_h": round(float(LZ.max() - LZ.min()), 1),
        "lake_z_min_x0": round(lake_shore_z_north(0.0), 1),
    }
    print("AUDIT PASSED:", res)
    return res

AUDIT = run_audit()

# ----------------------------- helpers -----------------------------
def L(ax_, x, y, s, fs=11, color="#1a1a1a", weight="normal", ha="center", va="center",
      halo="white", hw=2.6, al=1.0, z=25, style="normal"):
    t = ax_.text(x, y, s, fontsize=fs, color=color, fontweight=weight, ha=ha, va=va,
                 alpha=al, zorder=z, style=style)
    if halo is not None:
        t.set_path_effects([pe.withStroke(linewidth=hw, foreground=halo), pe.Normal()])
    return t

def blob(cx, cz, rx, rz, seed=0, rough=0.14, n=180):
    r2 = np.random.default_rng(seed)
    t = np.linspace(0, 2 * np.pi, n)
    w = 1 + rough * (
        0.50 * np.sin(3 * t + r2.uniform(0, 6))
        + 0.30 * np.sin(5 * t + r2.uniform(0, 6))
        + 0.20 * np.sin(8 * t + r2.uniform(0, 6))
    )
    return cx + rx * w * np.cos(t), cz + rz * w * np.sin(t)

def draw_castle_1_1(ax_, z_base=8.0, detail=False):
    """Отрисовка реальной архитектуры Замка Хогвартс 1:1 (без квадратной коробки)."""
    # Подземный контур (Подземелья Слизерина / Кухни Пуффендуя / Тайная комната)
    if detail:
        ax_.add_patch(Rectangle(
            (-34, 16), 72, 98, facecolor="none", edgecolor="#2b5f4a",
            lw=1.5, ls=(0, (5, 4)), zorder=z_base - 0.5, alpha=0.85,
        ))
        # Молы-волнорезы Лодочного сарая (Z=152..166)
        ax_.add_patch(Rectangle((-14, 152), 4, 14, facecolor="#6f6354", edgecolor=C_CASTLE_E, lw=0.9, zorder=z_base + 0.1))
        ax_.add_patch(Rectangle(( 10, 152), 4, 14, facecolor="#6f6354", edgecolor=C_CASTLE_E, lw=0.9, zorder=z_base + 0.1))

    # Крытый деревянный мост
    ax_.add_patch(Polygon(
        WOOD_BRIDGE_POLY, closed=True, facecolor=C_BRIDGE, edgecolor="#3e2f1e",
        lw=(1.3 if detail else 0.9), zorder=z_base + 0.15,
    ))

    # Все 17 корпусов и башен в точном 1:1
    for key, _, x0, z0, x1, z1, shape, col in CASTLE_PARTS:
        w, h = x1 - x0, z1 - z0
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        lw = 1.3 if detail else 0.85
        if shape == "circle":
            ax_.add_patch(Circle((cx, cz), w / 2.0, facecolor=col, edgecolor=C_CASTLE_E, lw=lw, zorder=z_base + 0.35))
            if detail:
                ax_.add_patch(Circle((cx, cz), w / 4.8, facecolor="#6c6964", edgecolor=C_CASTLE_E, lw=0.7, zorder=z_base + 0.4))
        elif shape == "quad":
            ax_.add_patch(Rectangle((x0, z0), w, h, facecolor=col, edgecolor=C_CASTLE_E, lw=lw, zorder=z_base + 0.25))
            # Открытый газон внутри Квадратного двора
            ax_.add_patch(Rectangle((x0 + 16, z0 + 16), w - 32, h - 32, facecolor="#a8ba90",
                                    edgecolor=C_CASTLE_E, lw=(0.9 if detail else 0.5), zorder=z_base + 0.3))
        else:
            ax_.add_patch(Rectangle((x0, z0), w, h, facecolor=col, edgecolor=C_CASTLE_E, lw=lw, zorder=z_base + 0.3))
            if detail and key == "viaduct":
                for px in range(86, 162, 16):
                    ax_.plot([px, px], [z0, z1], color="#59554e", lw=0.9, zorder=z_base + 0.35)
            if detail and key == "stair":
                for tx, tz in [(-20, -20), (20, -20), (-20, 20), (20, 20)]:
                    ax_.add_patch(Circle((tx, tz), 4.5, facecolor="#73706a", edgecolor=C_CASTLE_E, lw=0.8, zorder=z_base + 0.42))
            if detail and key == "great":
                # 4 стола факультетов + Высокий стол (у южного окна-розы Z=+110)
                for sx in (-11, -4, 4, 11):
                    ax_.plot([sx, sx], [52, 95], color="#6b4e2b", lw=1.6, zorder=z_base + 0.38)
                ax_.plot([-12, 12], [106, 106], color="#8f5d1e", lw=2.2, zorder=z_base + 0.38)
            if detail and key == "bell":
                ax_.add_patch(Rectangle((x0 + 3, z0 + 3), 11, 11, facecolor="#6e6a64", edgecolor=C_CASTLE_E, lw=0.8, zorder=z_base + 0.36))
                ax_.add_patch(Rectangle((x1 - 14, z0 + 3), 11, 11, facecolor="#6e6a64", edgecolor=C_CASTLE_E, lw=0.8, zorder=z_base + 0.36))
            if detail and key == "vcourt":
                ax_.add_patch(Circle((49, 28), 5.0, facecolor="#86b7d1", edgecolor="#4d5e66", lw=0.8, zorder=z_base + 0.36))
            if detail and key == "ccourt":
                ax_.add_patch(Circle((-102, 37), 4.5, facecolor="#86b7d1", edgecolor="#4d5e66", lw=0.8, zorder=z_base + 0.36))

def draw_grounds_features(ax_, detail=False):
    """Отрисовка всех объектов угодий в честном 1:1."""
    # Стадион для квиддича (186×96 м с трибунами, поле 152×55 м)
    qc, qz = QUIDDITCH["cx"], QUIDDITCH["cz"]
    ax_.add_patch(Ellipse((qc, qz), QUIDDITCH["w_outer"], QUIDDITCH["h_outer"],
                          facecolor="#729d5e", edgecolor="#365428", lw=(1.5 if detail else 1.1), zorder=6.2))
    ax_.add_patch(Ellipse((qc, qz), QUIDDITCH["w_field"], QUIDDITCH["h_field"],
                          facecolor="#93be79", edgecolor="#486e35", lw=(1.0 if detail else 0.7), zorder=6.3))
    # 14 башен-трибун по периметру
    for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
        tx = qc + (QUIDDITCH["w_outer"] * 0.48) * np.cos(a)
        tz = qz + (QUIDDITCH["h_outer"] * 0.48) * np.sin(a)
        ax_.add_patch(Circle((tx, tz), (4.5 if detail else 6.0),
                             facecolor=["#a32929", "#2c6b42", "#2b4f8c", "#c9a326"][int(round(a * 2)) % 4],
                             edgecolor="#2a2a2a", lw=0.5, zorder=6.4))
    if detail:
        for hx in (qc - 64, qc + 64):
            for dz in (-12, 0, 12):
                ax_.add_patch(Circle((hx, qz + dz), 2.8, facecolor="#e0ba3a", edgecolor="#6e560d", lw=0.7, zorder=6.5))

    # Теплицы №1–3 (каждая 16×32 м)
    for gx0, gz0, gx1, gz1 in GREENHOUSES:
        ax_.add_patch(Rectangle((gx0, gz0), gx1 - gx0, gz1 - gz0,
                                facecolor="#b8e4d4", edgecolor="#326352", lw=(1.2 if detail else 0.9), zorder=6.4))

    # Круг камней (Ø24 м, 12 мегалитов)
    scx, scz, scr = STONE_CIRCLE["cx"], STONE_CIRCLE["cz"], STONE_CIRCLE["r"]
    ax_.add_patch(Circle((scx, scz), scr, facecolor="#b8c79e", edgecolor="#69755a", lw=0.8, ls=":", zorder=6.1))
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        ax_.add_patch(Circle((scx + scr * np.cos(a), scz + scr * np.sin(a)), (1.8 if detail else 3.2),
                             facecolor="#7f7f7f", edgecolor="#3f3f3f", lw=0.5, zorder=6.4))

    # Совятня (Ø16 м на ЮЗ утёсе над озером)
    ox, oz, orad = OWLERY["cx"], OWLERY["cz"], OWLERY["r"]
    ax_.add_patch(Circle((ox, oz), (orad if detail else 13.0), facecolor="#8d8a84", edgecolor="#3a3834", lw=1.1, zorder=6.5))
    ax_.add_patch(Circle((ox, oz), (orad * 0.45 if detail else 5.5), facecolor="#d4d1ca", edgecolor="#3a3834", lw=0.6, zorder=6.6))

    # Хижина Хагрида (14×10 м + тыквенный огород + загон Клювокрыла)
    hx, hz = HAGRID["cx"], HAGRID["cz"]
    if detail:
        ax_.add_patch(Circle((hx - 2.5, hz), 5.2, facecolor="#7d6748", edgecolor="#3a2e1d", lw=1.1, zorder=6.5))
        ax_.add_patch(Circle((hx + 4.5, hz + 1.5), 3.6, facecolor="#7d6748", edgecolor="#3a2e1d", lw=1.0, zorder=6.5))
        # Тыквенный огород + загон
        ax_.add_patch(Rectangle((hx - 14, hz + 7), 16, 11, facecolor="#8d9b58", edgecolor="#4d5c28", lw=0.8, ls="--", zorder=6.2))
        for px, pz in [(-406, 165), (-402, 168), (-398, 165), (-404, 171), (-396, 171), (-400, 169)]:
            ax_.add_patch(Circle((px, pz), 1.4, facecolor="#e08922", edgecolor="#7d4a0d", lw=0.4, zorder=6.6))
        ax_.add_patch(Rectangle((hx + 9, hz - 9), 14, 15, facecolor="#9ead6c", edgecolor="#5c4932", lw=0.9, ls="--", zorder=6.2))
    else:
        ax_.add_patch(Rectangle((hx - 10, hz - 7), 20, 14, facecolor="#7d6748", edgecolor="#3a2e1d", lw=1.1, zorder=6.5))

    # Гремучая ива (Ø16 м — на открытом холме угодий (+310, -170)!)
    wx, wz, wr = WILLOW["cx"], WILLOW["cz"], (WILLOW["r"] if detail else 14.0)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        ax_.plot([wx, wx + wr * 1.45 * np.cos(a)], [wz, wz + wr * 1.45 * np.sin(a)],
                 color="#385723", lw=(1.8 if detail else 1.4), zorder=6.5)
    ax_.add_patch(Circle((wx, wz), wr * 0.72, facecolor="#476e2c", edgecolor="#1e3312", lw=1.0, zorder=6.6))

    # Главные ворота (на периметре угодий (+270, -340))
    if not detail:
        gx, gz = MAIN_GATES["cx"], MAIN_GATES["cz"]
        ax_.add_patch(Rectangle((gx - 18, gz - 6), 12, 12, facecolor="#605e5a", edgecolor="#2a2a2a", lw=0.9, zorder=6.6))
        ax_.add_patch(Rectangle((gx + 6,  gz - 6), 12, 12, facecolor="#605e5a", edgecolor="#2a2a2a", lw=0.9, zorder=6.6))

# ============================================================
# PAGE 1 — ГЕНЕРАЛЬНЫЙ ПЛАН ВСЕЙ КАРТЫ (4000 × 4200 блоков)
# ============================================================
fig = plt.figure(figsize=(18, 20), dpi=130)
fig.patch.set_facecolor("#f6f2e4")
AX1_RECT = [0.042, 0.055, 0.916, 0.875]
ax = fig.add_axes(AX1_RECT)
ax.set_xlim(-2000, 2000)
ax.set_ylim(2200, -2000)
ax.set_aspect("equal")
ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_edgecolor("#4b593c")
    sp.set_linewidth(1.4)

# Вычисленный честный масштаб печати на листе 18×20 дюймов
_sheet_h_m = 20.0 * AX1_RECT[3] * 0.0254
_print_scale_p1 = int(round(4200.0 / _sheet_h_m / 50.0) * 50)

fig.text(0.5, 0.986, "ХОГВАРТС 1:1 — ГЕНЕРАЛЬНЫЙ ПЛАН ВСЕЙ КАРТЫ (ВАРИАНТ A · КАНОН)",
         ha="center", va="top", fontsize=25, fontweight="bold", color="#232323")
fig.text(0.5, 0.961,
         f"Вид сверху · мир 4000 × 4200 блоков (16,8 км²) · архитектура 1:1 (1 блок = 1 м) · масштаб листа ~1:{_print_scale_p1:,}".replace(",", " "),
         ha="center", va="top", fontsize=12.5, color="#4f4f4f")

# Базовый фон + координатная сетка
ax.add_patch(Rectangle((-2000, -2000), 4000, 4200, facecolor=C_BG, edgecolor="none", zorder=0))
for g in range(-2000, 2001, 250):
    major = (g % 500 == 0)
    ax.plot([g, g], [-2000, 2200], color="#7a9164", lw=(0.85 if major else 0.32),
            alpha=(0.50 if major else 0.24), zorder=1)
for g in range(-2000, 2201, 250):
    major = (g % 500 == 0)
    ax.plot([-2000, 2000], [g, g], color="#7a9164", lw=(0.85 if major else 0.32),
            alpha=(0.50 if major else 0.24), zorder=1)

# Подписи осей СНАРУЖИ рамки (0 пересечений в углах!)
for g in range(-1500, 1501, 500):
    ax.text(g, -2032, f"{g:+d}" if g != 0 else "0", fontsize=9, ha="center", va="bottom", color="#3a4c2c", clip_on=False)
    ax.text(g,  2232, f"{g:+d}" if g != 0 else "0", fontsize=9, ha="center", va="top",    color="#3a4c2c", clip_on=False)
for g in range(-1500, 2001, 500):
    ax.text(-2030, g, f"{g:+d}" if g != 0 else "0", fontsize=9, ha="right", va="center", color="#3a4c2c", clip_on=False)
    ax.text( 2030, g, f"{g:+d}" if g != 0 else "0", fontsize=9, ha="left",  va="center", color="#3a4c2c", clip_on=False)
ax.text(0, -2078, "← Запад (−X)          Ось X (блоки = метры)          Восток (+X) →",
        fontsize=9.5, ha="center", va="bottom", color="#3a4c2c", fontweight="bold", clip_on=False)
ax.text(-2115, 100, "← Юг (+Z)          Ось Z (блоки = метры)          Север (−Z) →",
        fontsize=9.5, ha="center", va="center", rotation=90, color="#3a4c2c", fontweight="bold", clip_on=False)

# ----------------------------- Шотландское нагорье -----------------------------
# Северный хребет (Z -2000..-1420), Западные пики (X -2000..-1520, Z -1420..-980), Восточный хребет (X +1460..+2000, Z -2000..+1380)
for (hx0, hz0, hw, hh) in [
    (-2000, -2000, 4000, 580),
    (-2000, -1420,  480, 440),
    ( 1460, -1420,  540, 2820),
]:
    ax.add_patch(Rectangle((hx0, hz0), hw, hh, facecolor=C_HIGHLAND, edgecolor="none", zorder=2))

def draw_peaks(ax_, n, x0, x1, z0, z1, seed=7, minw=85, maxw=195, minh=42, maxh=112):
    r2 = np.random.default_rng(seed)
    for _ in range(n):
        x = r2.uniform(x0, x1)
        z = r2.uniform(z0, z1)
        w = r2.uniform(minw, maxw)
        h = r2.uniform(minh, maxh)
        col = ["#b9b2a2", "#aea797", "#c3bca9"][int(r2.integers(0, 3))]
        ax_.add_patch(Polygon([[x - w / 2, z], [x, z - h], [x + w / 2, z]], closed=True,
                              facecolor=col, edgecolor=C_PEAK_E, lw=0.75, zorder=2.5))
        if h > 72:
            ax_.add_patch(Polygon([[x - w * 0.16, z - h * 0.66], [x, z - h], [x + w * 0.16, z - h * 0.66]],
                                  closed=True, facecolor=C_SNOW, edgecolor="none", zorder=2.55))

draw_peaks(ax, 95, -1960, 1960, -1960, -1460, seed=11)
draw_peaks(ax, 18, -1960, -1560, -1400, -1020, seed=12)
draw_peaks(ax, 58,  1510, 1960, -1400,  1340, seed=13)

L(ax, -150, -1740, "ШОТЛАНДСКОЕ НАГОРЬЕ", fs=29, color="#5f5848", weight="bold", halo="#f3f0e4", hw=4)
L(ax, -150, -1675, "горные хребты до Y=134–180 · туманные перевалы · виадук Гленфиннан", fs=12.5, color="#5f5848", halo="#f3f0e4", hw=3)

# ----------------------------- Запретный лес -----------------------------
ax.add_patch(Polygon(np.c_[FX, FZ], closed=True, facecolor=C_FOREST, edgecolor=C_FOREST_E, lw=1.5, zorder=3))
_n_try = 3400
_pts = np.c_[rng.uniform(-1990, -470, _n_try), rng.uniform(-1410, 2170, _n_try)]
_pts = _pts[forest_path.contains_points(_pts)]
# Не рисуем деревья прямо под легендой
_keep = ~((_pts[:, 0] < -1230) & (_pts[:, 1] > 1470))
_pts = _pts[_keep]
for i in range(min(1300, len(_pts))):
    ax.scatter([_pts[i, 0]], [_pts[i, 1]], marker="^",
               s=float(rng.uniform(7, 20)),
               c=["#19381a", "#21441e", "#2b5427"][i % 3],
               alpha=0.88, zorder=3.3, linewidths=0)

L(ax, -1240, -120, "ЗАПРЕТНЫЙ ЛЕС", fs=32, color="#dcebc9", weight="bold", halo="#162b14", hw=4.8)
L(ax, -1240,  -55, f"обширный · {FOREST_W}×{FOREST_H} м · {FOREST_AREA_KM2:.2f} км²", fs=13, color="#c8dbb6", halo="#162b14", hw=2.8)
for lx, lz, ltxt in [
    (-1080, -880, "лес фестралов"),
    (-1180, -420, "древние руины"),
    ( -960,  320, "колония кентавров"),
    (-1380,  680, "логово Арагога"),
    (-1580, 1120, "поляна единорогов"),
]:
    ax.scatter([lx], [lz - 26], marker="o", s=16, c="#d9ecc8", edgecolors="#162b14", lw=0.7, zorder=24)
    L(ax, lx, lz, ltxt, fs=11, color="#d9ecc8", halo="#162b14", hw=2.3)

# ----------------------------- Чёрное озеро -----------------------------
for i, sc in enumerate([1.0, 0.82, 0.64, 0.46, 0.28]):
    ax.add_patch(Polygon(np.c_[LAKE_CX + (LX - LAKE_CX) * sc, LAKE_CZ + (LZ - LAKE_CZ) * sc],
                         closed=True, facecolor=C_LAKE[i], edgecolor="none", zorder=4))
    if sc != 1.0:
        ax.plot(LAKE_CX + (LX - LAKE_CX) * sc, LAKE_CZ + (LZ - LAKE_CZ) * sc,
                color="#e8f4fb", lw=0.95, alpha=0.72, zorder=4.1)
ax.plot(LX, LZ, color=C_LAKE_E, lw=2.0, zorder=4.2)

# Горные ручьи, питающие водопады прямо на берегах озера
for st in (STREAM_EAST, STREAM_SW):
    sp_arr = np.array(st, float)
    ax.plot(sp_arr[:, 0], sp_arr[:, 1], color="#63a6cc", lw=3.8, solid_capstyle="round", zorder=4.3)
    ax.plot(sp_arr[:, 0], sp_arr[:, 1], color="#d8f0fc", lw=1.1, ls=(0, (4, 3)), zorder=4.35)

# Маркеры водопадов СТРОГО НА БЕРЕГУ
for wx, wz, wtxt, ha_, dx_off, dy_off in [
    (WF_EAST_X, 1350, "Восточный водопад\n(береговой каскад)", "left", 35, 0),
    (WF_SW_X,   1720, "Юго-западный водопад\n(береговой каскад)", "left", 38, 12),
]:
    ax.scatter([wx], [wz], s=55, c="#eef9ff", edgecolors="#154764", lw=1.4, zorder=8.2)
    L(ax, wx + dx_off, wz + dy_off, wtxt, fs=9.8, color="#173e57", weight="bold", ha=ha_, halo="#e8f4fb", hw=2.4, z=25)

# Батиметрия (отметки глубин — под углом 0.42 рад, без пересечения с подписями)
for sc, lab in [(0.82, "−15 м"), (0.64, "−30 м"), (0.46, "−45 м"), (0.28, "−65 м")]:
    px = LAKE_CX + LAKE_RX * sc * np.cos(0.42)
    pz = LAKE_CZ + LAKE_RZ * sc * np.sin(0.42)
    L(ax, px, pz, lab, fs=9.5, color="#ebf6fc", halo="#1a4661", hw=1.8, z=8)

# 7 островов
for cx_, cz_, rx_, rz_, sd, _ in ISLANDS:
    bx, bz = blob(cx_, cz_, rx_, rz_, sd)
    ax.add_patch(Polygon(np.c_[bx, bz], closed=True, facecolor="#5d7b3d", edgecolor="#2d451c", lw=1.2, zorder=6))
    for _ in range(4):
        tx = cx_ + rng.uniform(-rx_ * 0.42, rx_ * 0.42)
        tz = cz_ + rng.uniform(-rz_ * 0.42, rz_ * 0.42)
        ax.scatter([tx], [tz], marker="^", s=14, c="#233d18", zorder=6.4)

L(ax, -20, 740, "ЧЁРНОЕ ОЗЕРО", fs=38, color="#eef8ff", weight="bold", halo="#18435e", hw=5)
L(ax, -20, 808,
  f"{int(round(AUDIT['lake_w']))}×{int(round(AUDIT['lake_h']))} м · зеркало Y=36 · глубина 60–80 м · 7 островов",
  fs=13.5, color="#dceefb", halo="#18435e", hw=2.8)

# Подводные канонические локации
L(ax, -160,  310, "▽ риф Слизерина (у утёса)", fs=9.5, color="#dff0ff", halo="#18435e", hw=2.0, z=22)
L(ax,  220,  345, "▽ затонувшая лодка", fs=9.5, color="#dff0ff", halo="#18435e", hw=2.0, z=22)
L(ax, -145, 1360, "▽ деревня русалок и круг монолитов (дно, −65 м)", fs=10.5, color="#d7ecff", halo="#18435e", hw=2.2, z=22)

# Лодочный маршрут первокурсников (Станция Хогсмид -> Лодочный сарай, 100% по воде!)
br_arr = np.array(BOAT_ROUTE, float)
ax.plot(br_arr[:, 0], br_arr[:, 1], color="#ffffff", lw=4.0, ls=(0, (6, 4)), alpha=0.85, zorder=7.0)
ax.plot(br_arr[:, 0], br_arr[:, 1], color=C_BOAT,    lw=2.2, ls=(0, (6, 4)), zorder=7.1)
ax.annotate("", xy=(0, 165), xytext=(65, 250),
            arrowprops=dict(arrowstyle="-|>", color=C_BOAT, lw=2.2), zorder=7.5)
L(ax, 540, 495, f"Лодочный маршрут первокурсников (~{int(round(AUDIT['boat_route_m']))} м)",
  fs=10, color="#0d3c59", weight="bold", halo="#dff2fc", hw=2.3, z=24)

# ----------------------------- Дороги и ж/д -----------------------------
for rname, rpts in ROADS.items():
    p = np.array(rpts, float)
    lw = 4.6 if rname in ("main_hogsmeade", "carriage_station") else 2.8
    ax.plot(p[:, 0], p[:, 1], color=C_ROAD,   lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=5.2)
    ax.plot(p[:, 0], p[:, 1], color=C_ROAD_E, lw=0.8, ls=(0, (5, 5)), zorder=5.25)

# Хогвартс-экспресс + Виадук Гленфиннан
rp = np.array(RAIL_PTS, float)
ax.plot(rp[:, 0], rp[:, 1], color=C_RAIL, lw=4.8, solid_capstyle="round", zorder=5.5)
ax.plot(rp[:, 0], rp[:, 1], color="#e5e5e5", lw=1.4, ls=(0, (2, 3)), zorder=5.55)
gv = np.array(GLENFINNAN_VIADUCT, float)
ax.plot(gv[:, 0], gv[:, 1], color="#7a6d5c", lw=9.0, solid_capstyle="butt", zorder=5.4)
L(ax, 1465, -340, "Хогвартс-экспресс ·\nВиадук Гленфиннан", fs=10.5, color="#2b2b2b", weight="bold",
  ha="right", halo="#efeae0", hw=2.5, z=25)
ax.annotate("", xy=(1675, -340), xytext=(1480, -340),
            arrowprops=dict(arrowstyle="->", color="#3b3b3b", lw=1.4), zorder=24)

# Тайные подземные ходы
tw = np.array(TUNNEL_WILLOW_SHACK, float)
ax.plot(tw[:, 0], tw[:, 1], color=C_TUNNEL, lw=2.0, ls=(0, (3, 3)), zorder=7.6)
to = np.array(TUNNEL_ONE_EYED_WITCH, float)
ax.plot(to[:, 0], to[:, 1], color="#7b3b75", lw=1.4, ls=(0, (2, 4)), alpha=0.85, zorder=7.4)

# ----------------------------- Хогсмид + Визжащая хижина + Станция -----------------------------
# Органическое пятно деревни Хогсмид (не квадрат!)
hbx, hbz = blob(670, -765, 220, 140, seed=42, rough=0.12)
ax.add_patch(Polygon(np.c_[hbx, hbz], closed=True, facecolor=C_VILLAGE, edgecolor="#856b3e", lw=1.6, alpha=0.85, zorder=5.1))
hs = np.array(HOGSMEADE_STREET, float)
ax.plot(hs[:, 0], hs[:, 1], color="#8f7548", lw=5.5, solid_capstyle="round", zorder=5.6)
for bx, bz, bw, bh, _ in HOGSMEADE_BUILDINGS:
    ax.add_patch(Rectangle((bx, bz), bw, bh, facecolor="#7d6138", edgecolor="#3f2f17", lw=0.7, zorder=6.0))
L(ax, 675, -945, "ХОГСМИД", fs=25, color="#3a2a14", weight="bold", halo="#f4ead0", hw=3.8)
L(ax, 675, -895, "Главная улица · Три метлы · Сладкое королевство · Зонко · Кабанья голова",
  fs=9.5, color="#4a381d", halo="#f4ead0", hw=2.2)

# Визжащая хижина (16×14 м на окраине Хогсмида)
sx, sz, sw, sh = SHRIEKING["cx"], SHRIEKING["cz"], SHRIEKING["w"], SHRIEKING["h"]
ax.add_patch(Rectangle((sx - sw / 2, sz - sh / 2), sw, sh, facecolor="#5e5a55", edgecolor="#222", lw=1.1, zorder=6.6))
L(ax, 540, -545, "Визжащая хижина\n(16×14 м · окраина Хогсмида)", fs=9.5, color="#1f1f1f", weight="bold",
  ha="left", halo="#e8f3dc", hw=2.3, z=25)
ax.annotate("", xy=(sx + 10, sz), xytext=(532, -548),
            arrowprops=dict(arrowstyle="->", color="#333", lw=1.3), zorder=24)

# Станция Хогсмид + Пристань первокурсников (ВОСТОЧНЫЙ берег Чёрного озера!)
stx, stz, stw, sth = STATION["x0"], STATION["z0"], STATION["w"], STATION["h"]
ax.add_patch(Rectangle((stx, stz), stw, sth, facecolor="#7a5e39", edgecolor="#332512", lw=1.4, zorder=6.8))
ax.add_patch(Rectangle((PIER_X - 6, 674), 18, 12, facecolor="#6e5332", edgecolor="#2d2010", lw=1.0, zorder=6.8))
L(ax, 1210, 620, "Станция Хогсмид (48×18 м)\n+ Пристань первокурсников", fs=10.5, color="#2a1e0e", weight="bold",
  ha="left", halo="#f2ead2", hw=2.4, z=25)
ax.annotate("", xy=(stx + stw, stz + 6), xytext=(1205, 628),
            arrowprops=dict(arrowstyle="->", color="#3a2a14", lw=1.4), zorder=24)
L(ax, 910, 35, "Дорога карет\nк Главным воротам", fs=9.5, color="#4a3d24", halo="#e8f3dc", hw=2.2, z=24)

# ----------------------------- Замок и ближние угодья 1:1 -----------------------------
draw_castle_1_1(ax, z_base=8.0, detail=False)
draw_grounds_features(ax, detail=False)

# Чистые подписи с выносками (0 перекрытий!)
L(ax, 10, -214, "ЗАМОК ХОГВАРТС", fs=16.5, color="#1e1e1e", weight="bold", halo="#f2f6e6", hw=3.4, z=26)
L(ax, 10, -172, "234×280 м · 1:1 (см. стр. 2)", fs=9.2, color="#3a3a3a", halo="#f2f6e6", hw=2.2, z=26)

L(ax, -370, -278, "Стадион для квиддича\n186×96 м (поле 152×55)", fs=9.5, color="#1a2c12", weight="bold", halo="#e2eed2", hw=2.3, z=25)
ax.annotate("", xy=(-350, -190), xytext=(-365, -242), arrowprops=dict(arrowstyle="->", color="#2e4a1f", lw=1.2), zorder=24)

L(ax, 540, -165, f"Гремучая ива (Ø16 м)\n+ тоннель {int(round(AUDIT['willow_shack_m']))} м → Визж. хижина",
  fs=9.5, color="#1a2e10", weight="bold", ha="left", halo="#e8f3dc", hw=2.3, z=25)
ax.annotate("", xy=(WILLOW["cx"] + 16, WILLOW["cz"]), xytext=(532, -165),
            arrowprops=dict(arrowstyle="->", color="#2d4c1c", lw=1.3), zorder=24)

L(ax, 445, -42, "Теплицы №1–3\n(3 × 16×32 м)", fs=9.2, color="#17382b", weight="bold", ha="left", halo="#e8f3dc", hw=2.2, z=25)
ax.annotate("", xy=(192, -55), xytext=(438, -45), arrowprops=dict(arrowstyle="->", color="#2b5e4c", lw=1.2), zorder=24)

L(ax, 115, -395, "Главные ворота\n(с крылатыми кабанами)", fs=9.2, color="#222", weight="bold", ha="right", halo="#e8f3dc", hw=2.2, z=25)
ax.annotate("", xy=(252, -342), xytext=(122, -388), arrowprops=dict(arrowstyle="->", color="#333", lw=1.2), zorder=24)

L(ax, -565, 200, "Хижина Хагрида (14×10 м)\nогород · загон Клювокрыла", fs=9.3, color="#e6f2d8", weight="bold",
  ha="right", halo="#162b14", hw=2.4, z=25)
ax.annotate("", xy=(-408, 158), xytext=(-558, 194), arrowprops=dict(arrowstyle="->", color="#e6f2d8", lw=1.5), zorder=24)

L(ax, -445, 295, "Совятня (Ø16 м)", fs=9.2, color="#1d1d1d", weight="bold", ha="right", halo="#e8f3dc", hw=2.2, z=25)
ax.annotate("", xy=(-280, 192), xytext=(-438, 288), arrowprops=dict(arrowstyle="->", color="#333", lw=1.2), zorder=24)

L(ax, -255, 18, "Круг камней", fs=8.8, color="#222", weight="bold", halo="#e8f3dc", hw=2.1, z=25)
ax.annotate("", xy=(-255, 60), xytext=(-255, 32), arrowprops=dict(arrowstyle="->", color="#444", lw=1.1), zorder=24)

# ----------------------------- Косой переулок (Floo) -----------------------------
dx0, dz0, dw, dh = DIAGON_BOX
ax.add_patch(Rectangle((dx0, dz0), dw, dh, facecolor="#dfd0b1", edgecolor="#856a3e", lw=2.0, ls="--", zorder=5.5))
ax.plot([dx0 + 70, dx0 + 180, dx0 + 300, dx0 + 410], [dz0 + 95, dz0 + 195, dz0 + 295, dz0 + 410],
        color="#876b3d", lw=4.5, solid_capstyle="round", zorder=6.0)
for i in range(7):
    ax.add_patch(Rectangle((dx0 + 75 + i * 44, dz0 + 115 + i * 32), 24, 18,
                           facecolor="#7d6138", edgecolor="#3f2f17", lw=0.7, zorder=6.1))
L(ax, dx0 + dw / 2, dz0 + 195, "КОСОЙ ПЕРЕУЛОК", fs=19, color="#3a2a14", weight="bold", halo="#f4ead0", hw=3.2)
L(ax, dx0 + dw / 2, dz0 + 250, "Кингс-Кросс 9¾ · Гринготтс · Олливандер", fs=10, color="#4a381d", halo="#f4ead0", hw=2)
L(ax, dx0 + dw / 2, dz0 + 290, "Лютный переулок · Флориш и Блоттс", fs=10, color="#4a381d", halo="#f4ead0", hw=2)
L(ax, dx0 + dw / 2, dz0 + 355, "(отдельная зона 480×480 м · Летучий порох)", fs=9.2, color="#4a381d", halo="#f4ead0", hw=2)

# ----------------------------- Легенда (низ-лево, 0 пересечений с подписями) -----------------------------
leg_x, leg_z, leg_w, leg_h = -1965, 1515, 705, 655
ax.add_patch(FancyBboxPatch((leg_x, leg_z), leg_w, leg_h, boxstyle="round,pad=8,rounding_size=18",
                            facecolor="#fbf8ec", edgecolor="#524d3a", lw=1.5, zorder=30, alpha=0.97))
L(ax, leg_x + 24, leg_z + 38, "ЛЕГЕНДА КАРТЫ (1 БЛОК = 1 М)", fs=11.0, color="#222", weight="bold", ha="left", halo=None, z=31)
leg_items = [
    ("box",  C_FOREST,   "Запретный лес (4,33 км²)"),
    ("box",  "#2c6b92",  "Чёрное озеро (глубина 60–80 м)"),
    ("box",  C_HIGHLAND, "Шотландское нагорье (до Y=180)"),
    ("box",  C_CASTLE,   "Замок Хогвартс (17 корпусов 1:1)"),
    ("box",  C_VILLAGE,  "Хогсмид / Косой переулок"),
    ("line", C_ROAD,     "Дороги и каретный тракт"),
    ("rail", C_RAIL,     "Ж/д Хогвартс-экспресс"),
    ("boat", C_BOAT,     "Лодочный путь первокурсников"),
    ("tun",  C_TUNNEL,   "Тайный ход (Ива → Визж. хижина)"),
]
for i, (kind, col, nm) in enumerate(leg_items):
    yy = leg_z + 82 + i * 61
    if kind == "box":
        ax.add_patch(Rectangle((leg_x + 24, yy), 42, 28, facecolor=col, edgecolor="#333", lw=0.8, zorder=31))
    elif kind == "line":
        ax.plot([leg_x + 24, leg_x + 66], [yy + 14, yy + 14], color=col, lw=4.2, zorder=31)
    elif kind == "rail":
        ax.plot([leg_x + 24, leg_x + 66], [yy + 14, yy + 14], color=col, lw=4.2, zorder=31)
        ax.plot([leg_x + 24, leg_x + 66], [yy + 14, yy + 14], color="#e5e5e5", lw=1.2, ls=(0, (2, 2)), zorder=31.1)
    elif kind == "boat":
        ax.plot([leg_x + 24, leg_x + 66], [yy + 14, yy + 14], color=col, lw=2.4, ls=(0, (5, 3)), zorder=31)
    elif kind == "tun":
        ax.plot([leg_x + 24, leg_x + 66], [yy + 14, yy + 14], color=col, lw=2.2, ls=(0, (3, 3)), zorder=31)
    L(ax, leg_x + 82, yy + 14, nm, fs=9.5, color="#222", ha="left", halo=None, z=31)

# Масштабная линейка (честная, 500 м = 500 единиц оси)
sb_x, sb_z = 1430, 2115
for i in range(5):
    ax.add_patch(Rectangle((sb_x + i * 100, sb_z), 100, 24,
                           facecolor=("#222" if i % 2 == 0 else "#fff"), edgecolor="#222", lw=0.8, zorder=31))
for i in range(6):
    ax.text(sb_x + i * 100, sb_z + 36, str(i * 100), fontsize=8.5, ha="center", va="top", color="#222", zorder=31)
L(ax, sb_x + 250, sb_z - 22, f"МАСШТАБ ЛИСТА ~1:{_print_scale_p1:,} · 500 блоков (м)".replace(",", " "),
  fs=10, color="#222", weight="bold", halo="#e8f3dc", z=31)

# Компас (верх-право)
cax, caz = 1835, -1730
ax.add_patch(Circle((cax, caz), 92, facecolor="#fbf8ec", edgecolor="#524d3a", lw=1.2, alpha=0.92, zorder=30))
ax.annotate("", xy=(cax, caz - 72), xytext=(cax, caz + 52),
            arrowprops=dict(arrowstyle="-|>", color="#222", lw=2.6), zorder=31)
ax.plot([cax - 55, cax + 55], [caz, caz], color="#666", lw=1.2, zorder=30.5)
ax.text(cax, caz - 98, "С (−Z)", fontsize=12, ha="center", va="bottom", fontweight="bold", color="#222", zorder=31)
ax.text(cax, caz + 98, "Ю (+Z)", fontsize=9.5, ha="center", va="top", color="#555", zorder=31)
ax.text(cax - 102, caz, "З", fontsize=10, ha="right", va="center", color="#555", zorder=31)
ax.text(cax + 102, caz, "В", fontsize=10, ha="left",  va="center", color="#555", zorder=31)

fig.text(
    0.5, 0.016,
    f"Аудит 1:1 пройден: пересечения замок ↔ замок = 0 · постройки ↔ озеро/лес = 0% (Лодочный сарай на воде {AUDIT['boathouse_water_pct']}%) · дороги ↔ озеро/лес = 0% · лодочный путь по воде = {AUDIT['boat_route_water_pct']}% · 7/7 островов в воде.",
    ha="center", va="bottom", fontsize=9.8, color="#4d4d4d",
)

# ============================================================
# PAGE 2 — ДЕТАЛЬНЫЙ 1:1 ПЛАН ЗАМКА И БЛИЖНИХ УГОДИЙ
# ============================================================
def build_page2():
    f2 = plt.figure(figsize=(18, 20), dpi=130)
    f2.patch.set_facecolor("#f6f2e4")
    AX2_RECT = [0.055, 0.235, 0.890, 0.680]
    a2 = f2.add_axes(AX2_RECT)
    a2.set_xlim(-470, 380)   # 850 м
    a2.set_ylim(290, -250)   # 540 м
    a2.set_aspect("equal")
    a2.set_xticks([]); a2.set_yticks([])
    for sp in a2.spines.values():
        sp.set_edgecolor("#4b593c")
        sp.set_linewidth(1.4)

    _w2_m = 18.0 * AX2_RECT[2] * 0.0254
    _print_scale_p2 = int(round(850.0 / _w2_m / 50.0) * 50)

    f2.text(0.5, 0.986, "ХОГВАРТС 1:1 — ДЕТАЛЬНЫЙ ПЛАН ЗАМКА И БЛИЖНИХ УГОДИЙ",
            ha="center", va="top", fontsize=25, fontweight="bold", color="#232323")
    f2.text(0.5, 0.960,
            f"Увеличенный фрагмент 850 × 540 м · сетка 50 блоков · честный масштаб 1:1 · масштаб листа ~1:{_print_scale_p2:,}".replace(",", " "),
            ha="center", va="top", fontsize=12.5, color="#4f4f4f")

    a2.add_patch(Rectangle((-470, -250), 850, 540, facecolor=C_BG, edgecolor="none", zorder=0))
    for g in range(-450, 381, 25):
        major = (g % 50 == 0)
        a2.plot([g, g], [-250, 290], color="#7a9164", lw=(0.75 if major else 0.28),
                alpha=(0.48 if major else 0.22), zorder=1)
    for g in range(-250, 291, 25):
        major = (g % 50 == 0)
        a2.plot([-470, 380], [g, g], color="#7a9164", lw=(0.75 if major else 0.28),
                alpha=(0.48 if major else 0.22), zorder=1)

    for g in range(-450, 351, 50):
        a2.text(g, -256, f"{g:+d}" if g != 0 else "0", fontsize=8.2, ha="center", va="bottom", color="#3a4c2c", clip_on=False)
        a2.text(g,  296, f"{g:+d}" if g != 0 else "0", fontsize=8.2, ha="center", va="top",    color="#3a4c2c", clip_on=False)
    for g in range(-200, 251, 50):
        a2.text(-476, g, f"{g:+d}" if g != 0 else "0", fontsize=8.2, ha="right", va="center", color="#3a4c2c", clip_on=False)
        a2.text( 386, g, f"{g:+d}" if g != 0 else "0", fontsize=8.2, ha="left",  va="center", color="#3a4c2c", clip_on=False)

    # Край Запретного леса на западе
    a2.add_patch(Polygon(np.c_[FX, FZ], closed=True, facecolor=C_FOREST, edgecolor=C_FOREST_E, lw=1.6, zorder=3))
    L(a2, -465, -20, "Край\nЗапретного\nлеса", fs=8.5, color="#dcebc9", weight="bold", ha="left", halo="#162b14", hw=2.2, z=20)

    # Чёрное озеро (северный берег и бухты)
    a2.add_patch(Polygon(np.c_[LX, LZ], closed=True, facecolor="#9ccae3", edgecolor=C_LAKE_E, lw=2.0, zorder=3.5))
    L(a2, 20, 235, "ЧЁРНОЕ ОЗЕРО (зеркало Y=36)", fs=14, color="#154059", weight="bold", halo="#dff2fc", hw=2.6, z=15)

    # Подводный риф Слизерина в западной бухте у утёса Большого зала
    a2.add_patch(Circle((-52, 138), 9, facecolor="#3f8f7b", edgecolor="#16473b", lw=1.1, ls="--", zorder=4.5))
    L(a2, -135, 165, "▽ Риф и арка Слизерина\n(подводный вид из гостиной)", fs=8.0, color="#0f3e34",
      ha="right", halo="#dff2fc", hw=2.0, z=20)
    a2.annotate("", xy=(-60, 142), xytext=(-130, 162), arrowprops=dict(arrowstyle="->", color="#16473b", lw=1.1), zorder=19)

    # Лодочный маршрут прибытия к Лодочному сараю
    br = np.array(BOAT_ROUTE, float)
    a2.plot(br[:, 0], br[:, 1], color=C_BOAT, lw=2.2, ls=(0, (6, 4)), zorder=5.0)
    L(a2, 128, 265, "← Лодки от Станции Хогсмид", fs=8.5, color=C_BOAT, weight="bold", halo="#dff2fc", hw=2.1, z=20)

    # Дороги и тропы
    for rname, rpts in ROADS.items():
        p = np.array(rpts, float)
        lw = 4.4 if rname == "main_hogsmeade" else 2.8
        a2.plot(p[:, 0], p[:, 1], color=C_ROAD,   lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=5.2)
        a2.plot(p[:, 0], p[:, 1], color=C_ROAD_E, lw=0.8, ls=(0, (5, 5)), zorder=5.25)

    # Тайные ходы
    tw = np.array(TUNNEL_WILLOW_SHACK, float)
    a2.plot(tw[:, 0], tw[:, 1], color=C_TUNNEL, lw=2.0, ls=(0, (3, 3)), zorder=7.5)
    L(a2, 338, -225, "Тоннель 408 м\n↗ Визжащая хижина", fs=8.2, color=C_TUNNEL, weight="bold", halo="#f4f1e6", hw=2.1, z=22)

    to = np.array(TUNNEL_ONE_EYED_WITCH, float)
    a2.plot(to[:, 0], to[:, 1], color="#7b3b75", lw=1.5, ls=(0, (2, 4)), zorder=7.4)
    L(a2, 165, -210, "Ход Одноглазой ведьмы\n↗ «Сладкое королевство»", fs=7.8, color="#6b2d65", halo="#f4f1e6", hw=2.0, z=22)

    # Замок 1:1 + угодья 1:1
    draw_castle_1_1(a2, z_base=8.0, detail=True)
    draw_grounds_features(a2, detail=True)

    # Точные подписи всех 17 корпусов замка (выверенные, без перекрытий)
    castle_labels = [
        ("stair",   "Башня Парадной\nлестницы",            0,    0,  6.8, None),
        ("ehall",   "Входной холл",                        0,   33,  6.8, None),
        ("great",   "Большой зал\n31×67",                  0,   78,  8.4, None),
        ("boat",    "Лодочный\nсарай",                     0,  139,  6.5, None),
        ("cstairs", "Скальный подъём",                    75,   96,  7.4, (28, 92)),
        ("gryff",   "Башня\nГриффиндора",                -46,   34,  6.7, (-37, 13)),
        ("head",    "Кабинет\nДамблдора",                -55,  -46,  7.0, (-22, -36)),
        ("hosp",    "Больничное\nкрыло",                 -72,    0,  6.6, None),
        ("clock",   "Часовая\nбашня",                   -107,    0,  6.8, None),
        ("ccourt",  "Часовой\nдвор",                    -102,   37,  6.8, None),
        ("vcourt",  "Входной двор\n(Виадук-двор)",        49,   28,  7.0, None),
        ("viaduct", "Каменный виадук · 90 м",            121,   29,  7.2, None),
        ("quad",    "Квадратный двор\nи классы 1–3 эт.",  36,  -59,  7.4, None),
        ("raven",   "Башня\nКогтеврана",                 -62,  -95,  7.0, (-24, -84)),
        ("astro",   "Астрономическая\nбашня (Y=230)",     34, -146,  7.4, (34, -124)),
        ("bell",    "Колокольни",                         92, -110,  7.2, (92, -94)),
        ("lib",     "Библиотека",                         94,  -38,  7.0, None),
    ]
    for _, txt, tx, tz, fs_, arrow_to in castle_labels:
        L(a2, tx, tz, txt, fs=fs_, color="#141414", weight="bold", halo="white", hw=2.3, z=24)
        if arrow_to is not None:
            a2.annotate("", xy=arrow_to, xytext=(tx, tz),
                        arrowprops=dict(arrowstyle="->", color="#333", lw=0.9, shrinkA=14, shrinkB=2), zorder=23)

    # Крытый деревянный мост
    L(a2, -172, 18, "Крытый деревянный мост\n(~84 м)", fs=7.5, color="#3a2a18", weight="bold", halo="#f0f5e6", hw=2.2, z=24)
    a2.annotate("", xy=(-162, 48), xytext=(-172, 28), arrowprops=dict(arrowstyle="->", color="#4a3620", lw=1.0), zorder=23)

    # Подземный контур подпись
    L(a2, -78, 92, "Подземелья (Y=44..63):\nСлизерин · Кухни · Пуффендуй\nи Тайная комната (Y=12)",
      fs=7.2, color="#194d3a", ha="right", halo="#eef5e6", hw=2.1, z=24)
    a2.annotate("", xy=(-34, 82), xytext=(-76, 88), arrowprops=dict(arrowstyle="->", color="#194d3a", lw=1.0), zorder=23)

    # Подписи объектов ближних угодий
    L(a2, -350, -140, "Стадион для квиддича\n186×96 м · поле 152×55 м\n14 башен · 6 колец",
      fs=8.5, color="#15290d", weight="bold", halo="#dff0cd", hw=2.3, z=24)
    L(a2, 158, -88, "Теплицы №1–3\n(3 × 16×32 м)", fs=8.0, color="#163b2d", weight="bold", halo="#e8f3dc", hw=2.2, z=24)
    L(a2, -255, 44, "Круг камней (Ø24 м)", fs=7.8, color="#222", weight="bold", halo="#e8f3dc", hw=2.1, z=24)
    L(a2, -395, 130, "Хижина Хагрида (14×10 м)\nогород · загон Клювокрыла",
      fs=7.8, color="#2d2010", weight="bold", halo="#e8f3dc", hw=2.2, z=24)
    L(a2, -270, 212, "Совятня (Ø16 м)", fs=8.0, color="#1c1c1c", weight="bold", halo="#e8f3dc", hw=2.2, z=24)
    L(a2, 310, -140, "Гремучая ива (Ø16 м)\nна открытом холме угодий",
      fs=8.2, color="#1a2f0f", weight="bold", halo="#e8f3dc", hw=2.3, z=24)
    L(a2, 238, -234, "↑ Дорога к Главным воротам\n   и деревне Хогсмид", fs=7.8, color="#4a3a1e", ha="left", halo="#e8f3dc", hw=2.1, z=24)

    # Масштабная линейка стр. 2 (100 м)
    sb2x, sb2z = 240, 255
    for i in range(5):
        a2.add_patch(Rectangle((sb2x + i * 20, sb2z), 20, 7,
                               facecolor=("#222" if i % 2 == 0 else "#fff"), edgecolor="#222", lw=0.7, zorder=30))
    for i in range(6):
        a2.text(sb2x + i * 20, sb2z + 11, str(i * 20), fontsize=7.2, ha="center", va="top", color="#111", zorder=30)
    L(a2, sb2x + 50, sb2z - 8, f"100 м (масштаб ~1:{_print_scale_p2:,})".replace(",", " "),
      fs=8.0, color="#111", weight="bold", halo="#dff2fc", hw=2.0, z=30)

    # --- Нижняя панель: Экспликация + Высотная шкала (НИЧЕГО на карте не перекрывает!) ---
    ax_info = f2.add_axes([0.055, 0.055, 0.890, 0.160])
    ax_info.set_xlim(0, 100); ax_info.set_ylim(0, 100)
    ax_info.axis("off")
    ax_info.add_patch(FancyBboxPatch((0.5, 2), 99, 96, boxstyle="round,pad=0.6,rounding_size=2",
                                     facecolor="#fbf8ec", edgecolor="#524d3a", lw=1.3))

    ax_info.text(2.5, 86, "ЭКСПЛИКАЦИЯ ЗАМКА И КАНОНИЧЕСКИЕ СВЯЗИ (1 БЛОК = 1 МЕТР)",
                 fontsize=10.5, fontweight="bold", color="#222", va="top")
    col1 = [
        "• Башня Парадной лестницы (0, 0): 44×44 м, 7 эт. (Y=64..186), 6 движ. лестниц Create, Полная Дама на X=−18 → Гриффиндор.",
        "• Входной холл (36×22 м) + Большой зал (40×72 м, внутри 31×67 м): южное окно-роза смотрит прямо на Чёрное озеро.",
        "• Лодочный сарай (28×26 м, Y=36): у подножия утёса Большого зала; скальный подъём ведёт вверх во Входной двор.",
        "• Западная ось: Больничное крыло → Часовая башня → Часовой двор → Крытый деревянный мост (84 м) → Круг камней → Хагрид.",
    ]
    for idx, ln in enumerate(col1):
        ax_info.text(2.5, 67 - idx * 16.5, ln, fontsize=8.3, color="#262626", va="top")

    ax_info.plot([63.5, 63.5], [10, 88], color="#c9c2ab", lw=1.1)
    ax_info.text(65.5, 86, "ВЫСОТНАЯ ШКАЛА (Y) И Z-ЗЕРКАЛИРОВАНИЕ", fontsize=10.2, fontweight="bold", color="#222", va="top")
    col2 = [
        "• Астрономическая башня: до Y=230 (высшая точка).",
        "• Башни лестницы / Гриффиндора / Дамблдора: Y=186..205.",
        "• Этаж 0 (Холл, Зал, Дворы, Виадук, Теплицы): пол Y=64.",
        "• Подземелья / Кухни: Y=52..58 · Озеро: Y=36 (дно Y=−44).",
        "• Тайная комната: Y=12 · Объекты №1–3: z_new = −z_old.",
    ]
    for idx, ln in enumerate(col2):
        ax_info.text(65.5, 68 - idx * 13.5, ln, fontsize=8.1, color="#262626", va="top")

    f2.text(0.5, 0.016,
            "Страница 2 из 2 · детальный 1:1 план замка и ближних угодий · см. стр. 1 — генеральный план всей карты (16,8 км²)",
            ha="center", va="bottom", fontsize=9.8, color="#4d4d4d")
    return f2

fig2 = build_page2()
with PdfPages(OUT) as _pdf:
    _pdf.savefig(fig)
    _pdf.savefig(fig2)

fig.savefig(OUT.replace(".pdf", "_preview.png"), dpi=125)
fig2.savefig(OUT.replace(".pdf", "_page2.png"), dpi=125)
print("SAVED:", OUT)
