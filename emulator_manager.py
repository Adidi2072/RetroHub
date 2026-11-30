"""Gestion de RetroArch embarqué : consoles, cores, ROMs et lancement."""
from __future__ import annotations

import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


def app_dir() -> Path:
    """Dossier de l'application (à côté de RetroHub.exe une fois compilé)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


class LaunchError(Exception):
    pass


@dataclass(frozen=True)
class Console:
    id: str
    name: str
    core: str  # nom du core sans extension (ex. "mgba")
    extensions: tuple[str, ...]


CONSOLES: tuple[Console, ...] = (
    Console("nes", "NES", "nestopia_libretro", (".nes", ".unf")),
    Console("snes", "Super Nintendo", "snes9x_libretro", (".sfc", ".smc")),
    Console("n64", "Nintendo 64", "mupen64plus_next_libretro", (".z64", ".n64", ".v64")),
    Console("gba", "Game Boy Advance", "mgba_libretro", (".gba",)),
)
CONSOLES_BY_ID = {c.id: c for c in CONSOLES}


class EmulatorManager:
    def __init__(self, root: Path | None = None):
        self.root = root or app_dir()
        self.retroarch_dir = self.root / "RetroArch"
        self.cores_dir = self.retroarch_dir / "cores"
        self.roms_dir = self.root / "roms"
        self.saves_dir = self.root / "saves"
        self.config_dir = self.root / "config"
        self.ensure_dirs()

    # --- dossiers -------------------------------------------------------
    def ensure_dirs(self) -> None:
        for d in (self.retroarch_dir, self.cores_dir, self.saves_dir, self.config_dir):
            d.mkdir(parents=True, exist_ok=True)
        for c in CONSOLES:
            (self.roms_dir / c.id).mkdir(parents=True, exist_ok=True)

    @property
    def retroarch_exe(self) -> Path:
        return self.retroarch_dir / "retroarch.exe"

    def core_path(self, console: Console) -> Path:
        suffix = ".dll" if sys.platform == "win32" else ".so"
        return self.cores_dir / f"{console.core}{suffix}"

    # --- état -----------------------------------------------------------
    def problems(self) -> list[str]:
        out = []
        if not self.retroarch_exe.exists():
            out.append("retroarch.exe est introuvable dans le dossier RetroArch/.")
        for c in CONSOLES:
            if not self.core_path(c).exists():
                out.append(f"Core manquant pour {c.name} : {self.core_path(c).name}")
        return out

    # --- ROMs -----------------------------------------------------------
    def list_games(self, console: Console) -> list[Path]:
        folder = self.roms_dir / console.id
        games = [
            p for p in folder.rglob("*")
            if p.is_file() and p.suffix.lower() in console.extensions
        ]
        return sorted(games, key=lambda p: p.stem.lower())

    def count_games(self) -> int:
        return sum(len(self.list_games(c)) for c in CONSOLES)

    def add_rom(self, console: Console, source: Path) -> Path:
        dest = self.roms_dir / console.id / source.name
        shutil.copy2(source, dest)
        return dest

    # --- lancement ------------------------------------------------------
    def _write_append_config(self, fullscreen: bool) -> Path:
        """Config RetroArch ajoutée au lancement : tout reste dans le dossier de RetroHub."""
        lines = {
            "savefile_directory": (self.saves_dir / "saves").as_posix(),
            "savestate_directory": (self.saves_dir / "states").as_posix(),
            "libretro_directory": self.cores_dir.as_posix(),
            "system_directory": (self.retroarch_dir / "system").as_posix(),
            "sort_savefiles_enable": "true",
            "sort_savestates_enable": "true",
            "config_save_on_exit": "false",
            "video_fullscreen": "true" if fullscreen else "false",
        }
        for sub in ("saves", "states"):
            (self.saves_dir / sub).mkdir(parents=True, exist_ok=True)
        cfg = self.config_dir / "retroarch_append.cfg"
        cfg.write_text(
            "\n".join(f'{k} = "{v}"' for k, v in lines.items()) + "\n", encoding="utf-8"
        )
        return cfg

    def _run(self, args: list[str]) -> subprocess.Popen:
        if not self.retroarch_exe.exists():
            raise LaunchError(
                "RetroArch est introuvable.\nPlace RetroArch dans le dossier RetroArch/ "
                "(voir README)."
            )
        try:
            return subprocess.Popen(args, cwd=str(self.retroarch_dir))
        except OSError as exc:
            raise LaunchError(f"Impossible de lancer RetroArch : {exc}") from exc

    def launch(self, console: Console, rom: Path, fullscreen: bool = True) -> subprocess.Popen:
        core = self.core_path(console)
        if not core.exists():
            raise LaunchError(f"Core manquant : {core.name}\nPlace-le dans RetroArch/cores/.")
        if not rom.exists():
            raise LaunchError(f"ROM introuvable : {rom}")
        cfg = self._write_append_config(fullscreen)
        return self._run(
            [str(self.retroarch_exe), "-L", str(core), "--appendconfig", str(cfg), str(rom)]
        )

    def open_menu(self) -> subprocess.Popen:
        """Ouvre RetroArch sur son menu (configuration des manettes, etc.)."""
        cfg = self._write_append_config(False)
        return self._run([str(self.retroarch_exe), "--menu", "--appendconfig", str(cfg)])
