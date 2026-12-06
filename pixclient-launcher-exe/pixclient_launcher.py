import io
import json
import math
import os
import random
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

APP_TITLE = "PIX CLIENT LAUNCHER"
APP_VERSION = "3.0.0"

BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

# Alle Pix Hack / Pix Client Versionen von v1.8 bis v2.2
VERSIONS = [
    {
        "id": "v1.8-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v1.8",
        "mc": "1.21.11",
        "fallback_loader": "0.19.5",
        "desc": "Klassiker fuer Minecraft 1.21.11: Visual X-Ray, OP-Sucht Radar, Smart-KillAura, 50ms ShieldBreak, Fly, PixVault-1.8 & Minigames.",
        "highlights": ["Visual X-Ray", "OP-Sucht Radar", "50ms ShieldBreak"],
        "license_files": ["pixhack_license_v1_8.dat"],
        "accent": "#b84dff",
    },
    {
        "id": "v2.0-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v2.0 (1.21.11)",
        "mc": "1.21.11",
        "fallback_loader": "0.19.5",
        "desc": "Ultra Pass Update fuer 1.21.11: Full Self Fighting, Auto-Lava, Auto-Heal, Freecam, Visual X-Ray, 48m Radar & PixVault-2.0.",
        "highlights": ["Full Self Fighting", "Auto-Lava & Heal", "Freecam & X-Ray"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#d946ef",
    },
    {
        "id": "v2.0-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.0 (26.2)",
        "mc": "26.2",
        "fallback_loader": "0.19.5",
        "desc": "26.2 Port (Java 25): Full Self Fighting Normal & Unauffaellig, Auto-Lava, Auto-Cobweb, /pix Tarnmodus & 2. Owner-Zugang.",
        "highlights": ["Self-Fight Unauff.", "Auto-Cobweb", "/pix Tarnmodus"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#e040fb",
    },
    {
        "id": "v2.1-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.1 (26.2)",
        "mc": "26.2",
        "fallback_loader": "0.19.5",
        "desc": "Team-Update fuer 26.2: /hunt, /team create|join|hunt, Positions-Merker bei Auto-Lava, ueberarbeitetes Auto-Cobweb & PixVault-2.1.",
        "highlights": ["/hunt & /team", "Lava-Merker", "PixVault-2.1"],
        "license_files": ["pixhack_license_v2_1.dat"],
        "accent": "#ffbe3b",
    },
    {
        "id": "v2.2-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.2 (26.2)",
        "mc": "26.2",
        "fallback_loader": "0.19.5",
        "desc": "Profi-Update fuer 26.2: Self-Fight Normal / Unauffaellig / Profi, Multi-Person Squad-Hunt (2-5+), Soft-Block-Abbau & PixVault-2.2.",
        "highlights": ["Profi Self-Fight", "Squad-Hunt 2-5+", "Soft-Block Abbau"],
        "license_files": ["pixhack_license_v2_2.dat"],
        "accent": "#22d3ee",
    },
    {
        "id": "v2.2-26.3",
        "brand": "Pix Client",
        "label": "Pix Client v2.2 (26.3)",
        "mc": "26.3",
        "fallback_loader": "0.20.1",
        "desc": "Neuester Pix Client fuer Minecraft 26.3 (SDL3): Profi-Modus, 1v1-Fix, Squad-Hunt 2-5+, Soft-Block-Abbau, /pix Tarnmodus & PixVault-2.2.",
        "highlights": ["Profi-Modus + 1v1-Fix", "Squad-Hunt 360°", "MC 26.3 SDL3"],
        "license_files": ["pixclient_license_v2_2.dat", "pixhack_license_v2_2.dat"],
        "accent": "#38e58d",
    },
]

# Echte verifizierte Starlight SkinAPI Render-Typen (inkl. lunging & crouching statt ungueltigem 'fighting'!)
SKIN_POSES = [
    ("default", "Stehend"),
    ("marching", "Laufen"),
    ("lunging", "Kampf"),
    ("crouching", "Sneak"),
    ("head", "Kopf"),
]

# Optimierte Low-Lag G1GC Flags (laufen automatisch im Hintergrund)
FPS_BOOST_FLAGS = (
    "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=50 "
    "-XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC "
    "-XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 "
    "-XX:G1HeapRegionSize=8M -XX:G1ReservePercent=15"
)

# Neon-Violett Farbpalette
BG = "#070310"
PANEL = "#120822"
CARD = "#1b0e33"
CARD_HOVER = "#271449"
BORDER = "#692bb5"
BORDER_DIM = "#2f1754"
TEXT = "#f6f0ff"
MUTED = "#a794c9"
ACCENT = "#b84dff"
MAGENTA = "#f04dff"
CYAN = "#22d3ee"
GOLD = "#ffbe3b"
GREEN = "#38e58d"
RED = "#ff5c77"


def resource_path(rel_path: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / rel_path
    return Path(__file__).resolve().parent / rel_path


def get_default_mc_dir() -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            return Path(appdata) / ".minecraft"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "minecraft"
    return Path.home() / ".minecraft"


def get_launcher_data_dir() -> Path:
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
        base = Path(local) / "PixClientLauncher"
    else:
        base = Path.home() / ".pixclient_launcher"
    base.mkdir(parents=True, exist_ok=True)
    return base


def detect_mc_username(mc_dir: Path) -> str:
    acc_file = mc_dir / "launcher_accounts.json"
    if not acc_file.exists():
        return ""
    try:
        data = json.loads(acc_file.read_text(encoding="utf-8"))
        accounts = data.get("accounts", {})
        active_id = data.get("activeAccountLocalId", "")
        if active_id and active_id in accounts:
            prof = accounts[active_id].get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
        for acc in accounts.values():
            prof = acc.get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
    except Exception:
        pass
    return ""


def http_get_bytes(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": BROWSER_UA,
            "Accept": "*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_get_json(url: str, timeout: int = 15):
    return json.loads(http_get_bytes(url, timeout=timeout).decode("utf-8"))


def hex_lerp(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


class NeonPlayButton(tk.Canvas):
    """Animierter Neon-START-Button mit Hover-Glow, Shimmer und Lade-Fortschritt."""
    def __init__(self, parent, text: str, command, height: int = 56):
        super().__init__(parent, height=height, bg=PANEL, highlightthickness=0, cursor="hand2")
        self.command = command
        self.btn_text = text
        self.hover = False
        self.pressed = False
        self.busy = False
        self.phase = 0.0
        self.progress = 0.0

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_text(self, text: str):
        self.btn_text = text
        self.redraw()

    def set_busy(self, busy: bool, text: str = None, progress: float = 0.0):
        self.busy = busy
        if text is not None:
            self.btn_text = text
        self.progress = max(0.0, min(1.0, progress))
        self.configure(cursor="watch" if busy else "hand2")
        self.redraw()

    def _on_enter(self, _e):
        self.hover = True
        self.redraw()

    def _on_leave(self, _e):
        self.hover = False
        self.pressed = False
        self.redraw()

    def _on_press(self, _e):
        if not self.busy:
            self.pressed = True
            self.redraw()

    def _on_release(self, _e):
        was_pressed = self.pressed
        self.pressed = False
        self.redraw()
        if was_pressed and not self.busy and self.command:
            self.command()

    def tick(self, dt: float):
        self.phase = (self.phase + dt * 2.4) % (math.pi * 2.0)
        self.redraw()

    def redraw(self):
        w = max(20, self.winfo_width())
        h = max(20, self.winfo_height())
        self.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.phase)
        if self.busy:
            fill = hex_lerp("#5e24b8", "#9c3dff", pulse)
            outline = "#e0b3ff"
            txt_col = "#ffffff"
        elif self.pressed:
            fill = "#1ea866"
            outline = "#ffffff"
            txt_col = "#06190f"
        elif self.hover:
            fill = hex_lerp("#27d980", "#59ffb0", 0.35 + 0.45 * pulse)
            outline = "#c8ffe5"
            txt_col = "#06190f"
        else:
            fill = hex_lerp("#22c775", "#38e58d", pulse)
            outline = hex_lerp("#692bb5", "#7affbe", 0.4 + 0.4 * pulse)
            txt_col = "#06190f"

        self._round_rect(2, 2, w - 2, h - 2, 14, fill=fill, outline=outline, width=2)

        sweep_x = int(((self.phase / (math.pi * 2.0)) * (w + 150)) - 75)
        self.create_polygon(
            sweep_x, 4,
            sweep_x + 40, 4,
            sweep_x + 14, h - 4,
            sweep_x - 26, h - 4,
            fill=hex_lerp(fill, "#ffffff", 0.25 if self.hover else 0.14),
            outline="",
        )

        if self.busy and self.progress > 0.0:
            pw = int((w - 16) * self.progress)
            self.create_rectangle(8, h - 8, 8 + pw, h - 4, fill="#38e58d", outline="")

        self.create_text(
            w // 2, h // 2,
            text=self.btn_text,
            fill=txt_col,
            font=("Segoe UI", 12, "bold"),
        )

    def _round_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(pts, smooth=True, **kwargs)


class PixClientLauncherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{APP_TITLE} — The Next Generation")
        self.root.geometry("1080x630")
        self.root.minsize(960, 580)
        self.root.configure(bg=BG)

        # Sanfter Fade-In
        self._alpha = 0.0
        try:
            self.root.attributes("-alpha", 0.0)
            self._supports_alpha = True
        except Exception:
            self._supports_alpha = False

        self._set_window_icon()

        self.data_dir = get_launcher_data_dir()
        self.vault_dir = self.data_dir / "jars"
        self.fabric_cache_dir = self.data_dir / "fabric_cache"
        self.skin_cache_dir = self.data_dir / "skins_v3"
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.fabric_cache_dir.mkdir(parents=True, exist_ok=True)
        self.skin_cache_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.data_dir / "config.json"

        self.config = self.load_config()
        self.selected_id = self.config.get("selected_version", VERSIONS[-1]["id"])
        if not any(v["id"] == self.selected_id for v in VERSIONS):
            self.selected_id = VERSIONS[-1]["id"]

        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []

        self.ram_var = tk.IntVar(value=int(self.config.get("ram_gb", 4)))
        self.mc_dir_var = tk.StringVar(value=self.config.get("mc_dir", str(get_default_mc_dir())))
        self.custom_launcher_var = tk.StringVar(value=self.config.get("custom_launcher", ""))
        self.anim_enabled_var = tk.BooleanVar(value=bool(self.config.get("animations", True)))

        default_player = self.config.get("player_name", "").strip()
        if not default_player:
            default_player = detect_mc_username(Path(self.mc_dir_var.get())) or "Steve"
        self.player_name_var = tk.StringVar(value=default_player)

        saved_pose = self.config.get("skin_pose", "default")
        valid_poses = {p[0] for p in SKIN_POSES}
        if saved_pose not in valid_poses:
            saved_pose = "default"
        self.skin_pose_var = tk.StringVar(value=saved_pose)

        self.status_var = tk.StringVar(value="Alles vorbereitet — klicke einfach auf START!")

        # Assets & Animation
        self.logo_small_photo = self._load_tk_image(resource_path("assets/logo_small.png"))
        self.logo_card_photo = self._load_tk_image(resource_path("assets/logo_card.png"))
        self.skin_photo = None
        self.skin_loading = False
        self.skin_error_msg = ""
        self._skin_req_id = 0
        self._launching = False

        self.window_focused = True
        self.anim_phase = 0.0
        self.last_anim_time = time.perf_counter()
        self.particles = self._init_particles(26)
        self.mouse_in_stage = False

        # Integrierte / lokal liegende Mod-JARs beim Start automatisch einlesen
        self._import_bundled_and_local_jars(silent=True)

        self.build_ui()
        self.root.bind("<FocusIn>", lambda _e: setattr(self, "window_focused", True))
        self.root.bind("<FocusOut>", lambda _e: setattr(self, "window_focused", False))

        self.select_version(self.selected_id)
        self.load_player_skin(force_refresh=False)

        if self._supports_alpha:
            self._fade_in_step()
        self._animation_loop()

    # ------------------------------------------------------------------
    # ICON & IMAGE LOADER
    # ------------------------------------------------------------------
    def _set_window_icon(self):
        ico = resource_path("assets/pixclient.ico")
        if sys.platform == "win32" and ico.exists():
            try:
                self.root.iconbitmap(default=str(ico))
                return
            except Exception:
                pass
        png = resource_path("assets/logo_small.png")
        if png.exists():
            try:
                img = tk.PhotoImage(file=str(png))
                self.root.iconphoto(True, img)
                self._icon_ref = img
            except Exception:
                pass

    def _load_tk_image(self, path: Path):
        if not path.exists():
            return None
        try:
            if HAS_PIL:
                return ImageTk.PhotoImage(Image.open(path))
            return tk.PhotoImage(file=str(path))
        except Exception:
            return None

    def _fade_in_step(self):
        self._alpha = min(1.0, self._alpha + 0.12)
        try:
            self.root.attributes("-alpha", self._alpha)
        except Exception:
            return
        if self._alpha < 1.0:
            self.root.after(16, self._fade_in_step)

    # ------------------------------------------------------------------
    # CONFIG
    # ------------------------------------------------------------------
    def load_config(self) -> dict:
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {
            "selected_version": VERSIONS[-1]["id"],
            "mc_dir": str(get_default_mc_dir()),
            "ram_gb": 4,
            "custom_launcher": "",
            "player_name": "",
            "skin_pose": "default",
            "animations": True,
            "jars": {},
        }

    def save_config(self):
        self.config["selected_version"] = self.selected_id
        self.config["mc_dir"] = self.mc_dir_var.get().strip()
        self.config["ram_gb"] = int(self.ram_var.get())
        self.config["custom_launcher"] = self.custom_launcher_var.get().strip()
        self.config["player_name"] = self.player_name_var.get().strip()
        self.config["skin_pose"] = self.skin_pose_var.get()
        self.config["animations"] = bool(self.anim_enabled_var.get())
        try:
            self.config_path.write_text(json.dumps(self.config, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def get_mc_dir(self) -> Path:
        return Path(self.mc_dir_var.get().strip() or str(get_default_mc_dir()))

    def get_version_info(self, vid: str) -> dict:
        for v in VERSIONS:
            if v["id"] == vid:
                return v
        return VERSIONS[-1]

    def set_status(self, msg: str, error: bool = False, ok: bool = False):
        self.status_var.set(msg)
        if hasattr(self, "status_lbl"):
            color = RED if error else (GREEN if ok else MUTED)
            self.status_lbl.configure(fg=color)

    # ------------------------------------------------------------------
    # UI AUFBAU (CLEAN, OHNE RAM-SPALTE, 1-KLICK START)
    # ------------------------------------------------------------------
    def build_ui(self):
        # 1. Header
        header = tk.Frame(self.root, bg=PANEL, height=62, highlightbackground=BORDER, highlightthickness=1)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        brand_wrap = tk.Frame(header, bg=PANEL)
        brand_wrap.pack(side="left", padx=16, pady=8)
        if self.logo_small_photo:
            tk.Label(brand_wrap, image=self.logo_small_photo, bg=PANEL).pack(side="left", padx=(0, 10))

        title_col = tk.Frame(brand_wrap, bg=PANEL)
        title_col.pack(side="left")
        t_row = tk.Frame(title_col, bg=PANEL)
        t_row.pack(anchor="w")
        tk.Label(t_row, text="PIX", bg=PANEL, fg="#ffffff", font=("Segoe UI", 16, "bold")).pack(side="left")
        tk.Label(t_row, text=" CLIENT", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 16, "bold")).pack(side="left")
        tk.Label(t_row, text="  v1.8 – v2.2", bg=PANEL, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(side="left", pady=(4, 0))
        tk.Label(title_col, text="ALL-IN-ONE FABRIC CLIENT  •  1-KLICK START", bg=PANEL, fg=MUTED, font=("Segoe UI", 7, "bold")).pack(anchor="w")

        top_btns = tk.Frame(header, bg=PANEL)
        top_btns.pack(side="right", padx=14)
        self.anim_btn = self.make_btn(top_btns, "Animationen: AN", self.toggle_animations, bg=CARD, fg=MAGENTA)
        self.anim_btn.pack(side="left", padx=4)
        self.make_btn(top_btns, "JARs suchen", lambda: self._import_bundled_and_local_jars(silent=False), bg=CARD, fg=GOLD).pack(side="left", padx=4)
        self.make_btn(top_btns, "Einstellungen", self.open_settings_dialog, bg=CARD, fg=TEXT).pack(side="left", padx=4)

        # 2. Main 3-Column Body
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)

        # --- LEFT: Version Switcher ---
        sidebar = tk.Frame(body, bg=PANEL, width=240, highlightbackground=BORDER_DIM, highlightthickness=1)
        sidebar.pack(side="left", fill="y", padx=(0, 10))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="VERSION WAEHLEN",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=12, pady=(12, 6))

        for v in VERSIONS:
            btn_frame = tk.Frame(sidebar, bg=CARD, cursor="hand2", highlightbackground=BORDER_DIM, highlightthickness=1)
            btn_frame.pack(fill="x", padx=9, pady=4)

            top_row = tk.Frame(btn_frame, bg=CARD)
            top_row.pack(fill="x", padx=9, pady=(7, 2))
            lbl_name = tk.Label(top_row, text=v["label"], bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"))
            lbl_name.pack(side="left")
            lbl_mc = tk.Label(top_row, text=v["mc"], bg=CARD, fg=v["accent"], font=("Segoe UI", 8, "bold"))
            lbl_mc.pack(side="right")

            lbl_sub = tk.Label(btn_frame, text="Bereit", bg=CARD, fg=MUTED, font=("Segoe UI", 8))
            lbl_sub.pack(anchor="w", padx=9, pady=(0, 6))

            for w in (btn_frame, top_row, lbl_name, lbl_mc, lbl_sub):
                w.bind("<Button-1>", lambda _e, vid=v["id"]: self.select_version(vid))
                w.bind("<Enter>", lambda _e, vid=v["id"]: self._hover_version(vid, True))
                w.bind("<Leave>", lambda _e, vid=v["id"]: self._hover_version(vid, False))

            self.version_buttons[v["id"]] = (btn_frame, top_row, lbl_name, lbl_mc, lbl_sub)

        badge_box = tk.Frame(sidebar, bg="#170a2e", highlightbackground="#4a1e85", highlightthickness=1)
        badge_box.pack(side="bottom", fill="x", padx=9, pady=10)
        for feat in ("✔ Fabric Loader integriert", "✔ Fabric API integriert", "✔ 1-Klick Minecraft Start"):
            tk.Label(badge_box, text=feat, bg="#170a2e", fg="#d9c6ff", font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x", padx=10, pady=2)

        # --- CENTER: Clean Hero Card + 1-Click START (KEINE RAM-SPALTE!) ---
        center = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        center.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Hero Banner mit Logo & Titel
        hero = tk.Frame(center, bg=CARD, highlightbackground="#421d7a", highlightthickness=1)
        hero.pack(fill="x", padx=18, pady=(16, 10))

        if self.logo_card_photo:
            tk.Label(hero, image=self.logo_card_photo, bg=CARD).pack(side="left", padx=14, pady=12)

        hero_txt = tk.Frame(hero, bg=CARD)
        hero_txt.pack(side="left", fill="both", expand=True, padx=(4, 14), pady=12)

        h_top = tk.Frame(hero_txt, bg=CARD)
        h_top.pack(fill="x")
        self.det_title = tk.Label(h_top, text="", bg=CARD, fg=TEXT, font=("Segoe UI", 16, "bold"))
        self.det_title.pack(side="left")
        self.det_mc_badge = tk.Label(h_top, text="", bg="#2a134f", fg=CYAN, font=("Segoe UI", 8, "bold"), padx=9, pady=3)
        self.det_mc_badge.pack(side="right")

        self.det_desc = tk.Label(
            hero_txt, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9),
            justify="left", wraplength=380
        )
        self.det_desc.pack(anchor="w", pady=(6, 0))

        # Feature Highlight Chips
        chips_row = tk.Frame(center, bg=PANEL)
        chips_row.pack(fill="x", padx=18, pady=(2, 10))
        for _ in range(3):
            chip = tk.Label(
                chips_row, text="", bg="#1c0d36", fg="#e6d6ff",
                font=("Segoe UI", 8, "bold"), padx=10, pady=5,
                highlightbackground="#462080", highlightthickness=1
            )
            chip.pack(side="left", expand=True, fill="x", padx=3)
            self.highlight_labels.append(chip)

        # Kompakte All-in-One Status-Uebersicht (Fabric ist automatisch drin!)
        info_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        info_card.pack(fill="x", padx=18, pady=4)

        r_fab = tk.Frame(info_card, bg=CARD)
        r_fab.pack(fill="x", padx=12, pady=(10, 5))
        tk.Label(r_fab, text="Fabric Paket:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), width=13, anchor="w").pack(side="left")
        self.fabric_auto_lbl = tk.Label(r_fab, text="", bg=CARD, fg=GREEN, font=("Segoe UI", 9, "bold"), anchor="w")
        self.fabric_auto_lbl.pack(side="left", fill="x", expand=True)

        r_jar = tk.Frame(info_card, bg=CARD)
        r_jar.pack(fill="x", padx=12, pady=5)
        tk.Label(r_jar, text="Client-Datei:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), width=13, anchor="w").pack(side="left")
        self.jar_status_lbl = tk.Label(r_jar, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9), anchor="w")
        self.jar_status_lbl.pack(side="left", fill="x", expand=True)
        self.make_btn(r_jar, "JAR waehlen...", self.import_mod_jar, bg="#2c1652", fg="#ffffff").pack(side="right")

        r_lic = tk.Frame(info_card, bg=CARD)
        r_lic.pack(fill="x", padx=12, pady=(5, 10))
        tk.Label(r_lic, text="Lizenz:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), width=13, anchor="w").pack(side="left")
        self.lic_status_lbl = tk.Label(r_lic, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8), anchor="w")
        self.lic_status_lbl.pack(side="left", fill="x", expand=True)
        self.make_btn(r_lic, "Ordner", self.open_current_instance_dir, bg="#261347", fg=CYAN).pack(side="right")

        # Grosses 1-Klick START Panel unten
        action_bar = tk.Frame(center, bg=PANEL)
        action_bar.pack(fill="x", side="bottom", padx=18, pady=16)

        self.play_btn = NeonPlayButton(action_bar, "▶  START", self.launch_selected, height=58)
        self.play_btn.pack(fill="x")

        tk.Label(
            action_bar,
            text="Klicke auf START — Fabric Loader, Fabric API & Pix Client werden automatisch eingerichtet und der Minecraft Launcher oeffnet sich.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 8), wraplength=480, justify="center"
        ).pack(pady=(8, 0))

        # --- RIGHT: Animated 3D Skin Showcase (FIXED POSES!) ---
        right_panel = tk.Frame(body, bg=PANEL, width=294, highlightbackground=BORDER, highlightthickness=1)
        right_panel.pack(side="left", fill="y")
        right_panel.pack_propagate(False)

        stage_head = tk.Frame(right_panel, bg=PANEL)
        stage_head.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(stage_head, text="DEIN 3D MINECRAFT SKIN", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 9, "bold")).pack(side="left")
        self.skin_state_lbl = tk.Label(stage_head, text="LIVE 3D", bg="#261247", fg=GREEN, font=("Segoe UI", 7, "bold"), padx=6, pady=2)
        self.skin_state_lbl.pack(side="right")

        self.stage_canvas = tk.Canvas(right_panel, width=270, height=340, bg="#090414", highlightthickness=1, highlightbackground="#4a1d88")
        self.stage_canvas.pack(padx=12, pady=4)
        self.stage_canvas.bind("<Enter>", lambda _e: setattr(self, "mouse_in_stage", True))
        self.stage_canvas.bind("<Leave>", lambda _e: setattr(self, "mouse_in_stage", False))
        self.stage_canvas.bind("<Button-1>", self._on_stage_click)

        # 5 funktionierende 3D-Posen
        pose_row = tk.Frame(right_panel, bg=PANEL)
        pose_row.pack(fill="x", padx=10, pady=(4, 6))
        for pose_key, pose_label in SKIN_POSES:
            pb = tk.Button(
                pose_row, text=pose_label, command=lambda p=pose_key: self.set_skin_pose(p),
                bg=CARD, fg=MUTED, font=("Segoe UI", 7, "bold"),
                relief="flat", cursor="hand2", padx=3, pady=4
            )
            pb.pack(side="left", expand=True, fill="x", padx=2)
            self.pose_buttons[pose_key] = pb

        # Spielername-Box
        name_box = tk.Frame(right_panel, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        name_box.pack(fill="x", padx=12, pady=(2, 10))
        tk.Label(name_box, text="Minecraft-Name:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=9, pady=(6, 2))
        n_row = tk.Frame(name_box, bg=CARD)
        n_row.pack(fill="x", padx=8, pady=(0, 8))
        name_entry = tk.Entry(
            n_row, textvariable=self.player_name_var, bg="#100620", fg="#ffffff",
            insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold")
        )
        name_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))
        name_entry.bind("<Return>", lambda _e: self.apply_player_name())
        self.make_btn(n_row, "Laden", self.apply_player_name, bg=ACCENT, fg="#ffffff").pack(side="right")

        # 3. Bottom Status Bar
        status_bar = tk.Frame(self.root, bg="#0c051a", height=28, highlightbackground=BORDER_DIM, highlightthickness=1)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        self.status_lbl = tk.Label(status_bar, textvariable=self.status_var, bg="#0c051a", fg=MUTED, font=("Segoe UI", 8))
        self.status_lbl.pack(side="left", padx=12)

    def make_btn(self, parent, text, cmd, bg=CARD, fg=TEXT):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg=fg,
            activebackground=CARD_HOVER, activeforeground=fg,
            font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=9, pady=4
        )

    # ------------------------------------------------------------------
    # ANIMATIONS-ENGINE
    # ------------------------------------------------------------------
    def _init_particles(self, count: int):
        pts = []
        colors = [ACCENT, MAGENTA, CYAN, "#8c38ff", "#ff80ff"]
        for _ in range(count):
            pts.append({
                "x": random.uniform(14, 256),
                "y": random.uniform(14, 326),
                "vy": random.uniform(16.0, 42.0),
                "vx": random.uniform(-8.0, 8.0),
                "size": random.choice([3, 4, 5, 7]),
                "color": random.choice(colors),
                "is_cube": random.random() < 0.35,
                "phase": random.uniform(0, math.pi * 2),
            })
        return pts

    def _on_stage_click(self, event):
        for _ in range(6):
            self.particles.append({
                "x": float(event.x),
                "y": float(event.y),
                "vy": random.uniform(35.0, 75.0),
                "vx": random.uniform(-35.0, 35.0),
                "size": random.choice([3, 4, 5]),
                "color": random.choice([MAGENTA, CYAN, "#ffffff"]),
                "is_cube": False,
                "phase": 0.0,
                "burst": True,
            })
        if len(self.particles) > 48:
            self.particles = self.particles[-48:]

    def toggle_animations(self):
        self.anim_enabled_var.set(not self.anim_enabled_var.get())
        self.save_config()
        self.refresh_ui()
        if not self.anim_enabled_var.get():
            self.draw_skin_stage()

    def _animation_loop(self):
        now = time.perf_counter()
        dt = min(0.08, max(0.005, now - self.last_anim_time))
        self.last_anim_time = now

        if not self.anim_enabled_var.get() or not self.window_focused:
            self.root.after(450, self._animation_loop)
            return

        self.anim_phase = (self.anim_phase + dt * 2.4) % (math.pi * 200.0)

        alive = []
        for p in self.particles:
            p["y"] -= p["vy"] * dt
            p["x"] += (p["vx"] + math.sin(self.anim_phase + p["phase"]) * 8.0) * dt
            if p["y"] < -12 or p["x"] < -12 or p["x"] > 282:
                if p.get("burst"):
                    continue
                p["y"] = 348.0
                p["x"] = random.uniform(14, 256)
            alive.append(p)
        self.particles = alive

        self.draw_skin_stage()
        self.play_btn.tick(dt)
        self.root.after(33, self._animation_loop)

    def draw_skin_stage(self):
        c = self.stage_canvas
        w, h = 270, 340
        cx = w // 2
        c.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.anim_phase * 1.1)
        aura_outer = hex_lerp("#1b0838", "#350f6e", pulse)
        aura_inner = hex_lerp("#2b0d59", "#5c1ba8", pulse)

        c.create_oval(cx - 125, 36, cx + 125, 286, fill="#0e051f", outline="")
        c.create_oval(cx - 95, 62, cx + 95, 256, fill=aura_outer, outline="")
        c.create_oval(cx - 64, 90, cx + 64, 224, fill=aura_inner, outline="")

        for p in self.particles:
            px, py, s = int(p["x"]), int(p["y"]), p["size"]
            if p["is_cube"]:
                c.create_rectangle(px - s, py - s, px + s, py + s, fill=p["color"], outline="#f6dcff", width=1)
            else:
                c.create_oval(px - s // 2, py - s // 2, px + s // 2, py + s // 2, fill=p["color"], outline="")

        ped_y = 282
        ring_boost = 1.0 if self.mouse_in_stage else 0.65
        ring_col1 = hex_lerp(ACCENT, MAGENTA, pulse * ring_boost)
        ring_col2 = hex_lerp(CYAN, ACCENT, 1.0 - pulse)

        rx1 = 88 + int(4 * math.sin(self.anim_phase * 1.5))
        ry1 = 22 + int(2 * math.cos(self.anim_phase * 1.5))
        c.create_oval(cx - rx1, ped_y - ry1, cx + rx1, ped_y + ry1, outline=ring_col1, width=2)

        rx2 = 60 + int(3 * math.cos(self.anim_phase * 2.0))
        c.create_oval(cx - rx2, ped_y - 14, cx + rx2, ped_y + 14, fill="#1a0936", outline=ring_col2, width=2)

        for offset in (0.0, math.pi):
            ang = self.anim_phase * 1.6 + offset
            ox = cx + math.cos(ang) * rx1
            oy = ped_y + math.sin(ang) * ry1
            c.create_oval(ox - 4, oy - 4, ox + 4, oy + 4, fill="#ffffff", outline=MAGENTA, width=1)

        bob = math.sin(self.anim_phase * 1.4) * 5.0
        shadow_r = int(34 - bob * 0.8)
        c.create_oval(cx - shadow_r, ped_y - 7, cx + shadow_r, ped_y + 7, fill="#080212", outline="")

        skin_cy = int(154 + bob)
        if self.skin_photo is not None:
            c.create_image(cx, skin_cy, image=self.skin_photo)
        else:
            self._draw_fallback_avatar(c, cx, skin_cy, pulse, self.skin_pose_var.get())

        pname = self.player_name_var.get().strip() or "Spieler"
        tag_y = 22
        tag_w = max(76, min(224, len(pname) * 8 + 26))
        c.create_rectangle(cx - tag_w // 2, tag_y - 11, cx + tag_w // 2, tag_y + 11, fill="#140826", outline=ACCENT, width=1)
        c.create_text(cx, tag_y, text=pname, fill="#ffffff", font=("Segoe UI", 9, "bold"))

        pose_name = dict(SKIN_POSES).get(self.skin_pose_var.get(), "Stehend")
        bottom_txt = f"Lade Pose '{pose_name}'..." if self.skin_loading else (self.skin_error_msg or f"Pose: {pose_name}")
        c.create_text(cx, h - 14, text=bottom_txt, fill=CYAN if self.skin_loading else MUTED, font=("Segoe UI", 8, "bold"))

    def _draw_fallback_avatar(self, c: tk.Canvas, cx: int, cy: int, pulse: float, pose: str):
        eye_col = hex_lerp("#d866ff", "#ffffff", pulse)
        if pose == "head":
            c.create_rectangle(cx - 46, cy - 46, cx + 46, cy + 46, fill="#1d0d38", outline=MAGENTA, width=3)
            c.create_rectangle(cx - 28, cy - 8, cx - 8, cy + 8, fill=eye_col, outline="")
            c.create_rectangle(cx + 8, cy - 8, cx + 28, cy + 8, fill=eye_col, outline="")
            return
        dy_crouch = 12 if pose == "crouching" else 0
        c.create_rectangle(cx - 26, cy - 78 + dy_crouch, cx + 26, cy - 26 + dy_crouch, fill="#1d0d38", outline=MAGENTA, width=2)
        c.create_rectangle(cx - 16, cy - 56 + dy_crouch, cx - 5, cy - 47 + dy_crouch, fill=eye_col, outline="")
        c.create_rectangle(cx + 5, cy - 56 + dy_crouch, cx + 16, cy - 47 + dy_crouch, fill=eye_col, outline="")
        c.create_rectangle(cx - 24, cy - 24 + dy_crouch, cx + 24, cy + 34, fill="#241046", outline=ACCENT, width=2)
        if pose == "lunging":
            c.create_rectangle(cx - 44, cy - 30, cx - 26, cy + 16, fill="#190b30", outline=CYAN, width=2)
            c.create_rectangle(cx + 26, cy - 42, cx + 46, cy + 8, fill="#190b30", outline=MAGENTA, width=2)
        elif pose == "marching":
            c.create_rectangle(cx - 44, cy - 12, cx - 26, cy + 38, fill="#190b30", outline=ACCENT, width=1)
            c.create_rectangle(cx + 26, cy - 30, cx + 44, cy + 20, fill="#190b30", outline=ACCENT, width=1)
        else:
            c.create_rectangle(cx - 42, cy - 22 + dy_crouch, cx - 26, cy + 32, fill="#190b30", outline=ACCENT, width=1)
            c.create_rectangle(cx + 26, cy - 22 + dy_crouch, cx + 42, cy + 32, fill="#190b30", outline=ACCENT, width=1)
        c.create_rectangle(cx - 22, cy + 36, cx - 2, cy + 92, fill="#16092b", outline=ACCENT, width=1)
        c.create_rectangle(cx + 2, cy + 36, cx + 22, cy + 92, fill="#16092b", outline=ACCENT, width=1)

    # ------------------------------------------------------------------
    # GEFIXTER 3D SKIN & POSEN LOADER (STARLIGHT API + REQUEST-ID SCHUTZ)
    # ------------------------------------------------------------------
    def apply_player_name(self):
        name = self.player_name_var.get().strip()
        if not name:
            return
        self.save_config()
        self.load_player_skin(force_refresh=True)

    def set_skin_pose(self, pose: str):
        self.skin_pose_var.set(pose)
        self.save_config()
        self.refresh_ui()
        self.load_player_skin(force_refresh=False)

    def load_player_skin(self, force_refresh: bool = False):
        if not HAS_PIL:
            self.skin_error_msg = "Pillow fehlt"
            self.draw_skin_stage()
            return

        name = self.player_name_var.get().strip()
        if not name:
            return
        pose = self.skin_pose_var.get() or "default"
        safe_key = "".join(ch for ch in name.lower() if ch.isalnum() or ch == "_") or "steve"
        cache_file = self.skin_cache_dir / f"{safe_key}_{pose}.png"

        self._skin_req_id += 1
        req_id = self._skin_req_id

        if cache_file.exists() and not force_refresh:
            if self._apply_skin_bytes(cache_file.read_bytes()):
                self.skin_loading = False
                self.skin_error_msg = ""
                self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
                self.draw_skin_stage()
                return

        self.skin_loading = True
        self.skin_error_msg = ""
        self.skin_state_lbl.configure(text="LADE...", fg=GOLD)
        self.draw_skin_stage()

        def worker():
            q_name = urllib.parse.quote(name)
            # Primär: Starlight SkinAPI mit echten verifizierten Render-Typen (default, marching, lunging, crouching, head)
            if pose == "head":
                urls = [
                    f"https://starlightskins.lunareclipse.studio/render/head/{q_name}/full",
                    f"https://vzge.me/head/256/{q_name}.png",
                    f"https://mc-heads.net/head/{q_name}/170",
                ]
            elif pose == "marching":
                urls = [
                    f"https://starlightskins.lunareclipse.studio/render/marching/{q_name}/full",
                    f"https://starlightskins.lunareclipse.studio/render/walking/{q_name}/full",
                    f"https://vzge.me/full/384/{q_name}.png",
                ]
            elif pose == "lunging":
                urls = [
                    f"https://starlightskins.lunareclipse.studio/render/lunging/{q_name}/full",
                    f"https://starlightskins.lunareclipse.studio/render/dungeons/{q_name}/full",
                    f"https://starlightskins.lunareclipse.studio/render/archer/{q_name}/full",
                    f"https://vzge.me/full/384/{q_name}.png",
                ]
            elif pose == "crouching":
                urls = [
                    f"https://starlightskins.lunareclipse.studio/render/crouching/{q_name}/full",
                    f"https://starlightskins.lunareclipse.studio/render/crossed/{q_name}/full",
                    f"https://vzge.me/bust/256/{q_name}.png",
                ]
            else:
                urls = [
                    f"https://starlightskins.lunareclipse.studio/render/default/{q_name}/full",
                    f"https://vzge.me/full/384/{q_name}.png",
                    f"https://mc-heads.net/body/{q_name}/220",
                ]

            raw_bytes = None
            for url in urls:
                try:
                    data = http_get_bytes(url, timeout=12)
                    if data and len(data) > 250:
                        Image.open(io.BytesIO(data)).verify()
                        raw_bytes = data
                        break
                except Exception:
                    continue

            if raw_bytes:
                try:
                    cache_file.write_bytes(raw_bytes)
                except Exception:
                    pass
                self.root.after(0, lambda: self._finish_skin_load(req_id, raw_bytes, name, pose))
            else:
                self.root.after(0, lambda: self._fail_skin_load(req_id, name))

        threading.Thread(target=worker, daemon=True).start()

    def _apply_skin_bytes(self, raw_bytes: bytes) -> bool:
        try:
            img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
            bbox = img.getbbox()
            if bbox:
                img = img.crop(bbox)
            img.thumbnail((178, 224), Image.Resampling.LANCZOS)
            self.skin_photo = ImageTk.PhotoImage(img)
            return True
        except Exception:
            return False

    def _finish_skin_load(self, req_id: int, raw_bytes: bytes, name: str, pose: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        if self._apply_skin_bytes(raw_bytes):
            self.skin_error_msg = ""
            self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
            pose_label = dict(SKIN_POSES).get(pose, pose)
            self.set_status(f"3D-Skin '{name}' ({pose_label}) geladen!", ok=True)
        else:
            self.skin_error_msg = "Skin-Vorschau nicht lesbar"
            self.skin_state_lbl.configure(text="OFFLINE", fg=GOLD)
        self.draw_skin_stage()

    def _fail_skin_load(self, req_id: int, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        self.skin_photo = None
        self.skin_error_msg = f"Offline / '{name}' nicht erreichbar"
        self.skin_state_lbl.configure(text="OFFLINE", fg=GOLD)
        self.draw_skin_stage()

    # ------------------------------------------------------------------
    # INTEGRIERTER FABRIC-LOADER & FABRIC-API AUTO-INSTALLER
    # ------------------------------------------------------------------
    def _load_fabric_manifest(self) -> dict:
        mf = resource_path("assets/fabric/manifest.json")
        if mf.exists():
            try:
                return json.loads(mf.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def has_bundled_fabric_for(self, mc_ver: str) -> bool:
        p_json = resource_path(f"assets/fabric/profile-{mc_ver}.json")
        p_api = resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar")
        return p_json.exists() and p_api.exists()

    def find_installed_fabric_version(self, mc_ver: str):
        versions_dir = self.get_mc_dir() / "versions"
        if not versions_dir.exists():
            return None
        matches = []
        suffix = f"-{mc_ver}"
        for entry in versions_dir.iterdir():
            if entry.is_dir() and entry.name.startswith("fabric-loader-") and entry.name.endswith(suffix):
                if (entry / f"{entry.name}.json").exists():
                    matches.append(entry.name)
        if not matches:
            return None
        matches.sort(reverse=True)
        return matches[0]

    def ensure_fabric_loader_installed(self, vinfo: dict) -> str:
        """Installiert den Fabric Loader fuer diese MC-Version vollautomatisch (erst aus integriertem Paket, sonst live von meta.fabricmc.net)."""
        mc_ver = vinfo["mc"]
        existing = self.find_installed_fabric_version(mc_ver)
        if existing:
            return existing

        mc_dir = self.get_mc_dir()
        versions_dir = mc_dir / "versions"
        versions_dir.mkdir(parents=True, exist_ok=True)

        profile_data = None

        # 1. Aus in der .exe eingebettetem Fabric-Paket laden (klappt auch komplett offline!)
        bundled_json = resource_path(f"assets/fabric/profile-{mc_ver}.json")
        if bundled_json.exists():
            try:
                profile_data = json.loads(bundled_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        # 2. Aus lokalem Cache laden
        cached_json = self.fabric_cache_dir / f"profile-{mc_ver}.json"
        if profile_data is None and cached_json.exists():
            try:
                profile_data = json.loads(cached_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        # 3. Live von der offiziellen Fabric Meta API laden
        if profile_data is None:
            loader_ver = vinfo.get("fallback_loader", "0.19.5")
            try:
                meta_list = http_get_json(f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}?limit=1", timeout=12)
                if isinstance(meta_list, list) and meta_list and meta_list[0].get("loader", {}).get("version"):
                    loader_ver = meta_list[0]["loader"]["version"]
            except Exception:
                pass
            prof_url = f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}/{urllib.parse.quote(loader_ver)}/profile/json"
            raw_json = http_get_bytes(prof_url, timeout=15)
            profile_data = json.loads(raw_json.decode("utf-8"))
            try:
                cached_json.write_bytes(raw_json)
            except Exception:
                pass

        version_id = profile_data.get("id") or f"fabric-loader-{vinfo.get('fallback_loader', '0.19.5')}-{mc_ver}"
        target_dir = versions_dir / version_id
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / f"{version_id}.json").write_text(
            json.dumps(profile_data, indent=2),
            encoding="utf-8"
        )
        return version_id

    def ensure_fabric_api_jar(self, mc_ver: str):
        """Liefert die exakte Fabric API .jar (erst integriert aus der .exe, dann Cache, sonst live von Modrinth)."""
        manifest = self._load_fabric_manifest()
        nice_name = manifest.get(mc_ver, {}).get("api_filename", f"fabric-api-{mc_ver}.jar")

        # 1. Eingebettete Fabric API aus der .exe
        bundled_api = resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar")
        if bundled_api.exists():
            return bundled_api, nice_name

        # 2. Lokaler Cache
        cached_api = self.fabric_cache_dir / f"fabric-api-{mc_ver}.jar"
        if cached_api.exists() and cached_api.stat().st_size > 10_000:
            return cached_api, nice_name

        # 3. Live von Modrinth (offizielles Fabric API Projekt P7dR8mSH)
        try:
            q = urllib.parse.urlencode({
                "loaders": '["fabric"]',
                "game_versions": json.dumps([mc_ver]),
            })
            versions = http_get_json(f"https://api.modrinth.com/v2/project/P7dR8mSH/version?{q}", timeout=15)
            if isinstance(versions, list) and versions:
                files = versions[0].get("files") or []
                chosen = next((f for f in files if f.get("primary")), files[0] if files else None)
                if chosen and chosen.get("url"):
                    data = http_get_bytes(chosen["url"], timeout=35)
                    if data and len(data) > 10_000:
                        cached_api.write_bytes(data)
                        return cached_api, chosen.get("filename", f"fabric-api-{mc_ver}.jar")
        except Exception:
            pass

        return None, nice_name

    # ------------------------------------------------------------------
    # CLIENT-JAR ERKENNUNG & IMPORT
    # ------------------------------------------------------------------
    def _store_jar_for(self, vid: str, src: Path):
        dest_dir = self.vault_dir / vid
        dest_dir.mkdir(parents=True, exist_ok=True)
        for old in dest_dir.glob("*.jar"):
            old.unlink(missing_ok=True)
        dest = dest_dir / src.name
        shutil.copy2(src, dest)
        self.config.setdefault("jars", {})[vid] = str(dest)

    def _import_bundled_and_local_jars(self, silent: bool = True) -> int:
        """Importiert automatisch JARs aus bundled_mods/ (in der .exe), .minecraft/mods und Downloads."""
        found = 0
        # 1. Direkt in der .exe eingebettete Mods (assets/bundled_mods/<version_id>.jar oder pix*.jar)
        bundled_dir = resource_path("assets/bundled_mods")
        search_dirs = [bundled_dir, self.get_mc_dir() / "mods", Path.home() / "Downloads"]

        for d in search_dirs:
            if not d.exists():
                continue
            for jar in d.glob("*.jar"):
                low = jar.name.lower()
                if "sources" in low or "fabric-api" in low:
                    continue
                target_vid = None
                for v in VERSIONS:
                    if low == f"{v['id']}.jar":
                        target_vid = v["id"]
                        break
                if target_vid is None:
                    if "pixclient" in low and "2.2" in low:
                        target_vid = "v2.2-26.3"
                    elif "pixhack" in low:
                        if "2.2" in low:
                            target_vid = "v2.2-26.2"
                        elif "2.1" in low:
                            target_vid = "v2.1-26.2"
                        elif "2.0" in low:
                            target_vid = "v2.0-26.2" if "26.2" in low else "v2.0-1.21.11"
                        elif "1.8" in low:
                            target_vid = "v1.8-1.21.11"
                if target_vid and not self.get_stored_mod_jar(target_vid):
                    try:
                        self._store_jar_for(target_vid, jar)
                        found += 1
                    except Exception:
                        pass

        if found > 0:
            self.save_config()
        if not silent:
            self.refresh_ui()
            if found > 0:
                self.set_status(f"{found} Pix Client / PixHack JAR(s) automatisch gefunden & eingebunden!", ok=True)
            else:
                self.set_status("Keine neuen Client-JARs in .minecraft\\mods oder Downloads gefunden.")
        return found

    def get_stored_mod_jar(self, vid: str):
        p = self.config.get("jars", {}).get(vid)
        if p and Path(p).exists():
            return Path(p)
        return None

    def import_mod_jar(self) -> bool:
        vinfo = self.get_version_info(self.selected_id)
        path = filedialog.askopenfilename(
            title=f"Waehle deine gebaute .jar fuer {vinfo['label']}",
            filetypes=[("Minecraft Mod JAR", "*.jar"), ("Alle Dateien", "*.*")]
        )
        if not path:
            return False
        src = Path(path)
        self._store_jar_for(self.selected_id, src)
        self.save_config()
        self.refresh_ui()
        self.set_status(f"{src.name} fuer {vinfo['label']} gespeichert!", ok=True)
        return True

    # ------------------------------------------------------------------
    # UI REFRESH & SELECTION
    # ------------------------------------------------------------------
    def _hover_version(self, vid: str, entering: bool):
        if vid == self.selected_id:
            return
        frame, top_row, lbl_name, lbl_mc, lbl_sub = self.version_buttons[vid]
        bg_col = "#221140" if entering else CARD
        for w in (frame, top_row, lbl_name, lbl_mc, lbl_sub):
            w.configure(bg=bg_col)

    def select_version(self, vid: str):
        self.selected_id = vid
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def get_instance_dir(self, vid: str) -> Path:
        return self.get_mc_dir() / "pixclient_instances" / vid

    def check_license_exists(self, vinfo: dict) -> str:
        dirs_to_check = [
            self.get_instance_dir(vinfo["id"]) / "config",
            self.get_mc_dir() / "config",
        ]
        for d in dirs_to_check:
            for fname in vinfo["license_files"]:
                if (d / fname).exists():
                    return f"Aktiv ({fname})"
        return "Im Spiel per /code freischalten"

    def refresh_ui(self):
        if self.anim_enabled_var.get():
            self.anim_btn.configure(text="Animationen: AN", fg=MAGENTA)
        else:
            self.anim_btn.configure(text="Animationen: AUS", fg=MUTED)

        for v in VERSIONS:
            vid = v["id"]
            frame, top_row, lbl_name, lbl_mc, lbl_sub = self.version_buttons[vid]
            jar = self.get_stored_mod_jar(vid)
            is_sel = (vid == self.selected_id)
            bg_col = CARD_HOVER if is_sel else CARD
            border_col = v["accent"] if is_sel else BORDER_DIM
            frame.configure(bg=bg_col, highlightbackground=border_col, highlightthickness=2 if is_sel else 1)
            top_row.configure(bg=bg_col)
            lbl_name.configure(bg=bg_col, fg="#ffffff" if is_sel else TEXT)
            lbl_mc.configure(bg=bg_col)
            if jar:
                lbl_sub.configure(bg=bg_col, text=f"✔ Bereit ({jar.name})", fg=GREEN)
            else:
                lbl_sub.configure(bg=bg_col, text="• Klicke START / JAR", fg=MUTED)

        cur_pose = self.skin_pose_var.get()
        for pk, b in self.pose_buttons.items():
            if pk == cur_pose:
                b.configure(bg=MAGENTA, fg="#ffffff")
            else:
                b.configure(bg=CARD, fg=MUTED)

        vinfo = self.get_version_info(self.selected_id)
        self.det_title.configure(text=vinfo["label"], fg=vinfo["accent"])
        self.det_mc_badge.configure(text=f"MC {vinfo['mc']}  •  Fabric integriert")
        self.det_desc.configure(text=vinfo["desc"])

        for idx, chip in enumerate(self.highlight_labels):
            txt = vinfo["highlights"][idx] if idx < len(vinfo["highlights"]) else ""
            chip.configure(text=f"✦ {txt}")

        if self.has_bundled_fabric_for(vinfo["mc"]):
            self.fabric_auto_lbl.configure(text=f"✔ Fabric Loader & API fuer MC {vinfo['mc']} integriert", fg=GREEN)
        else:
            self.fabric_auto_lbl.configure(text=f"✔ Auto-Download & Setup fuer MC {vinfo['mc']} beim Start", fg=CYAN)

        mod_jar = self.get_stored_mod_jar(self.selected_id)
        if mod_jar:
            self.jar_status_lbl.configure(text=f"✔ {mod_jar.name}", fg=GREEN)
        else:
            self.jar_status_lbl.configure(text="Noch nicht verknuepft (einmalig auswaehlen)", fg=GOLD)

        lic_text = self.check_license_exists(vinfo)
        self.lic_status_lbl.configure(text=lic_text, fg=GREEN if lic_text.startswith("Aktiv") else MUTED)

        if not self._launching:
            self.play_btn.set_text(f"▶  START  —  {vinfo['label'].upper()}")

    # ------------------------------------------------------------------
    # 1-KLICK START: INSTALLIERT FABRIC + MODS + PROFIL & OEFFNET LAUNCHER
    # ------------------------------------------------------------------
    def launch_selected(self):
        if self._launching:
            return
        vinfo = self.get_version_info(self.selected_id)

        # Falls Client-JAR noch fehlt: erst Auto-Scan, dann einmalig Datei-Dialog
        if not self.get_stored_mod_jar(self.selected_id):
            self._import_bundled_and_local_jars(silent=True)
        if not self.get_stored_mod_jar(self.selected_id):
            if not self.import_mod_jar():
                self.set_status("Start abgebrochen: Bitte zuerst deine Client-.jar auswaehlen.", error=True)
                return

        mc_dir = self.get_mc_dir()
        if not mc_dir.exists():
            messagebox.showerror(
                ".minecraft nicht gefunden",
                f"Der Ordner existiert nicht:\n{mc_dir}\n\nDu kannst den Pfad oben unter 'Einstellungen' anpassen."
            )
            return

        self._launching = True
        self.play_btn.set_busy(True, "RICHTE FABRIC LOADER EIN...", 0.20)
        self.set_status(f"Richte Fabric Loader fuer Minecraft {vinfo['mc']} automatisch ein...")

        def worker():
            try:
                # Schritt 1: Fabric Loader Profil-JSON vollautomatisch installieren
                fabric_id = self.ensure_fabric_loader_installed(vinfo)
                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "RICHTE FABRIC API & MODS EIN...", 0.55),
                    self.set_status(f"Fabric Loader '{fabric_id}' bereit — kopiere Fabric API & Client...")
                ))

                # Schritt 2: Fabric API .jar holen (integriert oder live)
                api_path, api_filename = self.ensure_fabric_api_jar(vinfo["mc"])

                # Schritt 3: Isolierte Instanz synchronisieren + Serverliste/Optionen/Lizenzen uebernehmen
                inst_dir = self.get_instance_dir(vinfo["id"])
                mods_dir = inst_dir / "mods"
                cfg_dir = inst_dir / "config"
                mods_dir.mkdir(parents=True, exist_ok=True)
                cfg_dir.mkdir(parents=True, exist_ok=True)

                mod_jar = self.get_stored_mod_jar(vinfo["id"])
                for old in mods_dir.glob("*.jar"):
                    low = old.name.lower()
                    if "pixhack" in low or "pixclient" in low or "fabric-api" in low:
                        old.unlink(missing_ok=True)
                if mod_jar:
                    shutil.copy2(mod_jar, mods_dir / mod_jar.name)
                if api_path and api_path.exists():
                    shutil.copy2(api_path, mods_dir / api_filename)

                global_cfg = mc_dir / "config"
                if global_cfg.exists():
                    for lf in vinfo["license_files"]:
                        src_lic = global_cfg / lf
                        dst_lic = cfg_dir / lf
                        if src_lic.exists() and not dst_lic.exists():
                            shutil.copy2(src_lic, dst_lic)
                for shared_file in ("servers.dat", "options.txt"):
                    src_f = mc_dir / shared_file
                    dst_f = inst_dir / shared_file
                    if src_f.exists() and not dst_f.exists():
                        try:
                            shutil.copy2(src_f, dst_f)
                        except Exception:
                            pass

                # Schritt 4: Profil in launcher_profiles.json & launcher_profiles_microsoft_store.json eintragen
                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "STARTE MINECRAFT LAUNCHER...", 0.85),
                    self.set_status("Trage Pix Client Profil im Minecraft Launcher ein...")
                ))
                self.update_all_launcher_profiles(mc_dir, vinfo, fabric_id, inst_dir)

                # Schritt 5: Minecraft Launcher starten!
                launched = self.start_minecraft_launcher()
                self.root.after(0, lambda: self._finish_launch(vinfo, fabric_id, api_path is not None, launched))
            except Exception as exc:
                self.root.after(0, lambda: self._fail_launch(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_launch(self, vinfo: dict, fabric_id: str, has_api: bool, launched: bool):
        self._launching = False
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.refresh_ui()
        api_note = "inkl. Fabric API" if has_api else "ohne Fabric API (offline)"
        if launched:
            self.set_status(
                f"Minecraft Launcher gestartet! Profil '{vinfo['label']}' ({fabric_id}, {api_note}) ist fertig eingerichtet.",
                ok=True
            )
        else:
            self.set_status(f"Profil '{vinfo['label']}' fertig ({fabric_id}) — bitte Minecraft Launcher starten.", ok=True)
            messagebox.showinfo(
                "Bereit zum Spielen",
                f"{vinfo['label']} ({fabric_id}) wurde vollstaendig eingerichtet!\n\n"
                f"Oeffne jetzt den Minecraft Launcher und waehle das Profil '{vinfo['label']} [MC {vinfo['mc']}]'."
            )

    def _fail_launch(self, err_msg: str):
        self._launching = False
        vinfo = self.get_version_info(self.selected_id)
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.set_status(f"Fehler beim Einrichten: {err_msg}", error=True)
        messagebox.showerror("Start-Fehler", f"Konnte Fabric / Profil nicht einrichten:\n\n{err_msg}")

    def update_all_launcher_profiles(self, mc_dir: Path, vinfo: dict, fabric_id: str, inst_dir: Path):
        """Aktualisiert sowohl launcher_profiles.json als auch launcher_profiles_microsoft_store.json."""
        candidates = [
            mc_dir / "launcher_profiles.json",
            mc_dir / "launcher_profiles_microsoft_store.json",
        ]
        ram_gb = int(self.ram_var.get())
        profile_key = f"pixclient_{vinfo['id'].replace('.', '_')}"
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

        for pf in candidates:
            if not pf.exists():
                continue
            backup = pf.with_suffix(".pixclient.bak")
            if not backup.exists():
                try:
                    shutil.copy2(pf, backup)
                except Exception:
                    pass
            try:
                data = json.loads(pf.read_text(encoding="utf-8"))
            except Exception:
                continue

            profiles = data.setdefault("profiles", {})
            profiles[profile_key] = {
                "name": f"{vinfo['label']} [MC {vinfo['mc']}]",
                "type": "custom",
                "created": profiles.get(profile_key, {}).get("created", now_iso),
                "lastUsed": now_iso,
                "icon": "Amethyst_Block",
                "lastVersionId": fabric_id,
                "gameDir": str(inst_dir),
                "javaArgs": f"-Xmx{ram_gb}G -Xms{min(ram_gb, 2)}G {FPS_BOOST_FLAGS}",
            }
            if "selectedProfile" in data:
                data["selectedProfile"] = profile_key
            pf.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def start_minecraft_launcher(self) -> bool:
        custom = self.custom_launcher_var.get().strip()
        if custom and Path(custom).exists():
            try:
                subprocess.Popen([custom], close_fds=True)
                return True
            except Exception:
                pass

        if sys.platform == "win32":
            candidates = [
                Path(r"C:\XboxGames\Minecraft Launcher\Content\Minecraft.exe"),
                Path(r"C:\Program Files (x86)\Minecraft Launcher\MinecraftLauncher.exe"),
                Path(r"C:\Program Files\Minecraft Launcher\MinecraftLauncher.exe"),
            ]
            for c in candidates:
                if c.exists():
                    try:
                        subprocess.Popen([str(c)], close_fds=True)
                        return True
                    except Exception:
                        pass
            try:
                subprocess.Popen(
                    ["explorer.exe", r"shell:AppsFolder\Microsoft.4297127D64EC6_8wekyb3d8bbwe!Minecraft"],
                    close_fds=True
                )
                return True
            except Exception:
                return False
        return False

    # ------------------------------------------------------------------
    # ORDNER & EINSTELLUNGEN
    # ------------------------------------------------------------------
    def open_current_instance_dir(self):
        d = self.get_instance_dir(self.selected_id)
        d.mkdir(parents=True, exist_ok=True)
        self.open_folder(d)

    def open_folder(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(path))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as e:
            self.set_status(f"Ordner konnte nicht geoeffnet werden: {e}", error=True)

    def open_settings_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Pix Client Launcher — Einstellungen")
        win.geometry("550x240")
        win.configure(bg=PANEL)
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text=".minecraft Ordner:", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        r1 = tk.Frame(win, bg=PANEL)
        r1.pack(fill="x", padx=16)
        tk.Entry(r1, textvariable=self.mc_dir_var, bg=CARD, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=5)
        self.make_btn(r1, "Waehlen...", lambda: self.pick_dir(self.mc_dir_var)).pack(side="left", padx=(6, 0))

        tk.Label(win, text="Eigener Launcher .exe (optional, leer = Offizieller Minecraft Launcher):", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        r2 = tk.Frame(win, bg=PANEL)
        r2.pack(fill="x", padx=16)
        tk.Entry(r2, textvariable=self.custom_launcher_var, bg=CARD, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=5)
        self.make_btn(r2, "Waehlen...", lambda: self.pick_exe(self.custom_launcher_var)).pack(side="left", padx=(6, 0))

        def save_and_close():
            self.save_config()
            self.refresh_ui()
            win.destroy()
            self.set_status("Einstellungen gespeichert.", ok=True)

        r3 = tk.Frame(win, bg=PANEL)
        r3.pack(fill="x", padx=16, pady=20)
        self.make_btn(r3, "Mod-Tresor oeffnen", lambda: self.open_folder(self.vault_dir), bg=CARD, fg=CYAN).pack(side="left")
        self.make_btn(r3, "Speichern", save_and_close, bg=GREEN, fg="#071a10").pack(side="right")
        self.make_btn(r3, "Abbrechen", win.destroy, bg=CARD, fg=MUTED).pack(side="right", padx=8)

    def pick_dir(self, var: tk.StringVar):
        d = filedialog.askdirectory(initialdir=var.get() or str(Path.home()))
        if d:
            var.set(d)

    def pick_exe(self, var: tk.StringVar):
        f = filedialog.askopenfilename(filetypes=[("Windows Programm", "*.exe"), ("Alle Dateien", "*.*")])
        if f:
            var.set(f)


def main():
    root = tk.Tk()
    PixClientLauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
