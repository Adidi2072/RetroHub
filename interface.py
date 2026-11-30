"""Interface RetroHub : thème sombre, glassmorphism, accents orange."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QButtonGroup, QFileDialog, QFrame, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget,
)

from emulator_manager import CONSOLES, CONSOLES_BY_ID, EmulatorManager, LaunchError
from settings import Settings

STYLE = """
QWidget { color: #f3f3f6; font-family: 'Segoe UI', sans-serif; font-size: 14px; }
#root { background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #0b0b12, stop:0.55 #17121f, stop:1 #2e1708); }
#sidebar { background: rgba(255,255,255,0.04); border-right: 1px solid rgba(255,255,255,0.08); }
#logo { font-size: 22px; font-weight: 700; color: #ff8a1f; padding: 8px 12px 16px 12px; }
#glass { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.12);
         border-radius: 16px; }
#title { font-size: 26px; font-weight: 700; }
#subtitle { color: rgba(255,255,255,0.6); }
#statValue { font-size: 28px; font-weight: 700; color: #ff8a1f; }
#statLabel { color: rgba(255,255,255,0.6); }
#warning { background: rgba(255,138,31,0.15); border: 1px solid rgba(255,138,31,0.5);
           border-radius: 12px; padding: 10px; color: #ffc48a; }
QLabel { background: transparent; }
QPushButton { background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.12);
              border-radius: 12px; padding: 10px 16px; }
QPushButton:hover { background: rgba(255,138,31,0.18); border-color: rgba(255,138,31,0.6); }
QPushButton#primary { background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #ff9d3d, stop:1 #ff6a00); border: none; color: #1a0e02; font-weight: 700; }
QPushButton#primary:hover { background: #ffa84f; }
QPushButton#nav { text-align: left; padding: 12px 16px; border: none; background: transparent; }
QPushButton#nav:hover { background: rgba(255,255,255,0.06); }
QPushButton#nav:checked { background: rgba(255,138,31,0.2); color: #ff8a1f; font-weight: 600; }
QListWidget { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.1);
              border-radius: 12px; padding: 6px; outline: 0; }
QListWidget::item { padding: 10px; border-radius: 8px; }
QListWidget::item:hover { background: rgba(255,255,255,0.06); }
QListWidget::item:selected { background: rgba(255,138,31,0.25); color: #fff; }
"""


def make_label(text: str, name: str = "", wrap: bool = False) -> QLabel:
    label = QLabel(text)
    if name:
        label.setObjectName(name)
    label.setWordWrap(wrap)
    return label


def header(title: str, subtitle: str) -> QVBoxLayout:
    box = QVBoxLayout()
    box.setSpacing(2)
    box.addWidget(make_label(title, "title"))
    box.addWidget(make_label(subtitle, "subtitle"))
    return box


def open_folder(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))


class StatCard(QFrame):
    def __init__(self, label: str):
        super().__init__()
        self.setObjectName("glass")
        lay = QVBoxLayout(self)
        self.value = make_label("0", "statValue")
        lay.addWidget(self.value)
        lay.addWidget(make_label(label, "statLabel"))

    def set_value(self, text: str) -> None:
        self.value.setText(text)


class DashboardPage(QWidget):
    def __init__(self, win: "MainWindow"):
        super().__init__()
        self.win = win
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)
        lay.addLayout(header("Dashboard", "Ton coin rétro, 100 % hors ligne."))

        self.warning = make_label("", "warning", wrap=True)
        lay.addWidget(self.warning)

        stats = QHBoxLayout()
        self.card_consoles = StatCard("Consoles")
        self.card_games = StatCard("Jeux dans la bibliothèque")
        stats.addWidget(self.card_consoles)
        stats.addWidget(self.card_games)
        lay.addLayout(stats)

        lay.addWidget(make_label("Joués récemment", "subtitle"))
        self.recent = QListWidget()
        self.recent.itemDoubleClicked.connect(self._play_selected)
        lay.addWidget(self.recent, 1)

        btn = QPushButton("Jouer")
        btn.setObjectName("primary")
        btn.clicked.connect(lambda: self._play_selected(self.recent.currentItem()))
        lay.addWidget(btn)

    def refresh(self) -> None:
        problems = self.win.manager.problems()
        self.warning.setVisible(bool(problems))
        self.warning.setText("⚠ " + "\n".join(problems))
        self.card_consoles.set_value(str(len(CONSOLES)))
        self.card_games.set_value(str(self.win.manager.count_games()))
        self.recent.clear()
        for e in self.win.settings.recent:
            console = CONSOLES_BY_ID.get(e.get("console", ""))
            if not console:
                continue
            item = QListWidgetItem(f"{e.get('name', '?')}   ·   {console.name}")
            item.setData(Qt.UserRole, (console.id, e.get("path", "")))
            self.recent.addItem(item)

    def _play_selected(self, item: QListWidgetItem | None) -> None:
        if item is None:
            return
        console_id, path = item.data(Qt.UserRole)
        self.win.play(console_id, Path(path))


class LibraryPage(QWidget):
    def __init__(self, win: "MainWindow"):
        super().__init__()
        self.win = win
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)
        lay.addLayout(header("Bibliothèque", "Choisis une console, puis un jeu."))

        body = QHBoxLayout()
        body.setSpacing(16)
        self.consoles = QListWidget()
        self.consoles.setFixedWidth(220)
        for c in CONSOLES:
            item = QListWidgetItem(c.name)
            item.setData(Qt.UserRole, c.id)
            self.consoles.addItem(item)
        self.consoles.currentRowChanged.connect(self._load_games)
        self.games = QListWidget()
        self.games.itemDoubleClicked.connect(lambda _: self._play())
        body.addWidget(self.consoles)
        body.addWidget(self.games, 1)
        lay.addLayout(body, 1)

        self.info = make_label("", "subtitle")
        lay.addWidget(self.info)

        row = QHBoxLayout()
        add = QPushButton("Ajouter une ROM…")
        add.clicked.connect(self._add_rom)
        folder = QPushButton("Ouvrir le dossier")
        folder.clicked.connect(self._open_folder)
        play = QPushButton("Jouer")
        play.setObjectName("primary")
        play.clicked.connect(self._play)
        row.addWidget(add)
        row.addWidget(folder)
        row.addStretch(1)
        row.addWidget(play)
        lay.addLayout(row)
        self.consoles.setCurrentRow(0)

    def _console(self):
        item = self.consoles.currentItem()
        return CONSOLES_BY_ID[item.data(Qt.UserRole)] if item else None

    def refresh(self) -> None:
        self._load_games(self.consoles.currentRow())

    def _load_games(self, _row: int) -> None:
        self.games.clear()
        console = self._console()
        if not console:
            return
        games = self.win.manager.list_games(console)
        for g in games:
            item = QListWidgetItem(g.stem)
            item.setData(Qt.UserRole, str(g))
            self.games.addItem(item)
        exts = ", ".join(console.extensions)
        self.info.setText(f"{len(games)} jeu(x) · formats : {exts}")

    def _add_rom(self) -> None:
        console = self._console()
        if not console:
            return
        pattern = " ".join(f"*{e}" for e in console.extensions)
        files, _ = QFileDialog.getOpenFileNames(
            self, f"Ajouter des ROMs ({console.name})", "", f"ROMs ({pattern})"
        )
        for f in files:
            try:
                self.win.manager.add_rom(console, Path(f))
            except OSError as exc:
                QMessageBox.warning(self, "RetroHub", f"Copie impossible : {exc}")
        self.refresh()

    def _open_folder(self) -> None:
        console = self._console()
        if console:
            open_folder(self.win.manager.roms_dir / console.id)

    def _play(self) -> None:
        console, item = self._console(), self.games.currentItem()
        if console and item:
            self.win.play(console.id, Path(item.data(Qt.UserRole)))


class SavesPage(QWidget):
    def __init__(self, win: "MainWindow"):
        super().__init__()
        self.win = win
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)
        lay.addLayout(header("Sauvegardes", "Sauvegardes et états, rangés dans saves/."))
        self.files = QListWidget()
        lay.addWidget(self.files, 1)
        btn = QPushButton("Ouvrir le dossier des sauvegardes")
        btn.clicked.connect(lambda: open_folder(self.win.manager.saves_dir))
        lay.addWidget(btn)

    def refresh(self) -> None:
        self.files.clear()
        root = self.win.manager.saves_dir
        found = sorted(p for p in root.rglob("*") if p.is_file() and p.name != ".gitkeep")
        for p in found:
            kb = max(1, p.stat().st_size // 1024)
            self.files.addItem(f"{p.relative_to(root).as_posix()}   ·   {kb} Ko")
        if not found:
            self.files.addItem("Aucune sauvegarde pour le moment.")


class ControllersPage(QWidget):
    def __init__(self, win: "MainWindow"):
        super().__init__()
        self.win = win
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(16)
        lay.addLayout(header("Manettes", "Configuration via RetroArch."))
        card = QFrame()
        card.setObjectName("glass")
        inner = QVBoxLayout(card)
        inner.addWidget(make_label(
            "Branche ta manette : RetroArch la reconnaît automatiquement dans la plupart "
            "des cas.\n\nPour changer les touches, ouvre RetroArch puis va dans "
            "Réglages → Entrées → Contrôles du port 1.", wrap=True))
        lay.addWidget(card)
        btn = QPushButton("Ouvrir RetroArch (menu)")
        btn.setObjectName("primary")
        btn.clicked.connect(self._open)
        lay.addWidget(btn, alignment=Qt.AlignLeft)
        lay.addStretch(1)

    def _open(self) -> None:
        try:
            self.win.manager.open_menu()
        except LaunchError as exc:
            QMessageBox.warning(self, "RetroHub", str(exc))


class MainWindow(QMainWindow):
    def __init__(self, version: str):
        super().__init__()
        self.setWindowTitle(f"RetroHub {version}")
        self.resize(1000, 650)
        self.manager = EmulatorManager()
        self.settings = Settings(self.manager.config_dir / "settings.json")

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        self.setStyleSheet(STYLE)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(12, 16, 12, 16)
        side.addWidget(make_label("RetroHub", "logo"))

        self.stack = QStackedWidget()
        self.pages = [
            ("Dashboard", DashboardPage(self)),
            ("Bibliothèque", LibraryPage(self)),
            ("Sauvegardes", SavesPage(self)),
            ("Manettes", ControllersPage(self)),
        ]
        group = QButtonGroup(self)
        group.setExclusive(True)
        for i, (name, page) in enumerate(self.pages):
            self.stack.addWidget(page)
            btn = QPushButton(name)
            btn.setObjectName("nav")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            group.addButton(btn, i)
            side.addWidget(btn)
        side.addStretch(1)
        side.addWidget(make_label(f"v{version}", "subtitle"))
        group.idClicked.connect(self.stack.setCurrentIndex)
        group.button(0).setChecked(True)
        self.stack.currentChanged.connect(self._refresh_current)

        outer.addWidget(sidebar)
        outer.addWidget(self.stack, 1)
        self._refresh_current(0)

    def _refresh_current(self, index: int) -> None:
        page = self.pages[index][1]
        if hasattr(page, "refresh"):
            page.refresh()

    def play(self, console_id: str, rom: Path) -> None:
        console = CONSOLES_BY_ID[console_id]
        try:
            self.manager.launch(console, rom, self.settings.fullscreen)
        except LaunchError as exc:
            QMessageBox.warning(self, "RetroHub", str(exc))
            return
        self.settings.add_recent(console_id, rom)
        self._refresh_current(self.stack.currentIndex())
