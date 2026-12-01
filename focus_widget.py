import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import (
    QByteArray,
    QEasingCurve,
    QPoint,
    QVariantAnimation,
    QRect,
    QRectF,
    QSize,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import (
    QAction,
    QColor,
    QCursor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QStackedWidget,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

try:
    import winsound
except ImportError:
    winsound = None

try:
    import winreg
except ImportError:
    winreg = None


if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

NOTES_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "FocusWidget" / "notes"
NOTES_FILE = NOTES_DIR / "notes.md"
LEGACY_NOTES_FILE = APP_DIR / "notes" / "notes.md"
CONFIG_FILE = APP_DIR / "config.json"

AUTOSTART_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
AUTOSTART_NAME = "FocusWidget"


def get_resource_path(filename: str) -> Path:
    if hasattr(sys, "_MEIPASS"):
        bundled = Path(sys._MEIPASS) / filename
        if bundled.exists():
            return bundled
    return APP_DIR / filename


LANGUAGES = {
    "ru": {
        "name": "Русский",
        "timer": "Таймер",
        "notes": "Заметки",
        "pin": "Закрепить окно (не сворачивать)",
        "settings": "Настройки",
        "time_hint": "Крути колесо мыши или тяни вверх/вниз для настройки времени",
        "new_note": "Новая заметка...",
        "move_up": "Поднять выше",
        "move_down": "Опустить ниже",
        "delete_note": "Удалить заметку",
        "show": "Показать",
        "hide": "Скрыть",
        "quit": "Выход",
        "start": "Старт",
        "pause": "Пауза",
        "reset": "Сбросить таймер",
        "notes_folder": "Локальные в папке notes",
        "add_note": "Добавить заметку",
        "opacity": "Прозрачность фона",
        "gradient": "Цвет градиента",
        "language": "Язык",
        "always_on_top": "Поверх всех окон",
        "autostart": "Запускать с Windows",
        "open_notes": "Открыть папку с заметками",
        "close_widget": "Закрыть виджет",
        "orientation": "Ориентация полоски",
        "orientation_auto": "Авто (по краю)",
        "orientation_horizontal": "Горизонтальная",
        "orientation_vertical": "Вертикальная",
        "minutes": "м",
        "theme_names": {"indigo": "Индиго", "sunset": "Закат", "emerald": "Изумруд", "neon": "Коралл", "mono": "Графит"},
    },
    "en": {
        "name": "English",
        "timer": "Timer",
        "notes": "Notes",
        "pin": "Pin window (keep expanded)",
        "settings": "Settings",
        "time_hint": "Scroll or drag up/down to adjust the time",
        "new_note": "New note...",
        "move_up": "Move up",
        "move_down": "Move down",
        "delete_note": "Delete note",
        "show": "Show",
        "hide": "Hide",
        "quit": "Quit",
        "start": "Start",
        "pause": "Pause",
        "reset": "Reset timer",
        "notes_folder": "Local notes in the notes folder",
        "add_note": "Add note",
        "opacity": "Background opacity",
        "gradient": "Gradient color",
        "language": "Language",
        "always_on_top": "Always on top",
        "autostart": "Start with Windows",
        "open_notes": "Open notes folder",
        "close_widget": "Close widget",
        "orientation": "Progress orientation",
        "orientation_auto": "Auto (by edge)",
        "orientation_horizontal": "Horizontal",
        "orientation_vertical": "Vertical",
        "minutes": "m",
        "theme_names": {"indigo": "Indigo", "sunset": "Sunset", "emerald": "Emerald", "neon": "Coral", "mono": "Graphite"},
    },
}


GRADIENT_THEMES = {
    "indigo": {
        "name": "Индиго",
        "start": "#8290FF",
        "end": "#55C7E8",
        "hover_start": "#94A0FF",
        "hover_end": "#70D4ED",
        "accent": "#8290FF",
        "warn_start": "#F2A65A",
        "warn_end": "#F27C6B",
    },
    "sunset": {
        "name": "Закат",
        "start": "#FF9966",
        "end": "#FFD166",
        "hover_start": "#FFA97D",
        "hover_end": "#FFDC83",
        "accent": "#FF9F6E",
        "warn_start": "#E96A5F",
        "warn_end": "#F27C6B",
    },
    "emerald": {
        "name": "Изумруд",
        "start": "#39C995",
        "end": "#65D6C0",
        "hover_start": "#55D5A6",
        "hover_end": "#83E1D0",
        "accent": "#39C995",
        "warn_start": "#F2A65A",
        "warn_end": "#F27C6B",
    },
    "neon": {
        "name": "Коралл",
        "start": "#F27C6B",
        "end": "#FFB36B",
        "hover_start": "#F58F7D",
        "hover_end": "#FFC180",
        "accent": "#F27C6B",
        "warn_start": "#E96A5F",
        "warn_end": "#F27C6B",
    },
    "mono": {
        "name": "Графит",
        "start": "#E0E6EE",
        "end": "#8492A6",
        "hover_start": "#F4F7FA",
        "hover_end": "#AAB6C6",
        "accent": "#B9C5D6",
        "warn_start": "#F2A65A",
        "warn_end": "#F27C6B",
    },
}

SVG_ICONS = {
    "pin": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="{fill}" fill-opacity="{fill_opacity}" '
        'stroke="{color}" stroke-opacity="{stroke_opacity}" stroke-width="1.85" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 17v5"/>'
        '<path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12'
        'a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7'
        'a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/>'
        "</svg>"
    ),
    "plus": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="none" stroke="{color}" stroke-opacity="{stroke_opacity}" stroke-width="2.1" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 5v14"/>'
        '<path d="M5 12h14"/>'
        "</svg>"
    ),
    "close": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="none" stroke="{color}" stroke-opacity="{stroke_opacity}" stroke-width="2.0" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M18 6 6 18"/>'
        '<path d="m6 6 12 12"/>'
        "</svg>"
    ),
    "reset": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="none" stroke="{color}" stroke-opacity="{stroke_opacity}" stroke-width="1.95" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>'
        '<path d="M3 3v5h5"/>'
        "</svg>"
    ),
    "reset": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="none" stroke="{color}" stroke-opacity="{stroke_opacity}" stroke-width="1.95" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>'
        '<path d="M3 3v5h5"/>'
        "</svg>"
    ),
    "up": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="none" stroke="{color}" stroke-opacity="{stroke_opacity}" stroke-width="2.1" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m18 15-6-6-6 6"/>'
        "</svg>"
    ),
    "down": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="none" stroke="{color}" stroke-opacity="{stroke_opacity}" stroke-width="2.1" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m6 9 6 6 6-6"/>'
        "</svg>"
    ),
}


# ---------------------------------------------------------------------------
# Автозагрузка Windows (реестр текущего пользователя, без прав админа)
# ---------------------------------------------------------------------------
def is_autostart_enabled() -> bool:
    if not winreg:
        return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, AUTOSTART_KEY, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, AUTOSTART_NAME)
            return True
    except OSError:
        return False


def set_autostart(enabled: bool):
    if not winreg:
        return
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, AUTOSTART_KEY, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                if getattr(sys, "frozen", False):
                    cmd = f'"{sys.executable}"'
                else:
                    cmd = f'"{sys.executable}" "{Path(__file__).resolve()}"'
                winreg.SetValueEx(key, AUTOSTART_NAME, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, AUTOSTART_NAME)
                except FileNotFoundError:
                    pass
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Кнопка выбора цветовой темы (круглый градиентный свотч)
# ---------------------------------------------------------------------------
class ThemeSwatchButton(QPushButton):
    def __init__(self, theme_key: str, theme_data: dict, parent=None):
        super().__init__(parent)
        self.theme_key = theme_key
        self.theme_data = theme_data
        self.setFixedSize(26, 26)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(theme_data["name"])
        self._hovered = False

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        outer = QRectF(1.5, 1.5, self.width() - 3.0, self.height() - 3.0)
        if self.isChecked():
            p.setPen(QPen(QColor(255, 255, 255, 230), 1.8))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(outer)
        elif self._hovered:
            p.setPen(QPen(QColor(255, 255, 255, 110), 1.4))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(outer)

        inner = outer.adjusted(3.0, 3.0, -3.0, -3.0)
        grad = QLinearGradient(inner.topLeft(), inner.bottomRight())
        grad.setColorAt(0.0, QColor(self.theme_data["start"]))
        grad.setColorAt(1.0, QColor(self.theme_data["end"]))
        p.setPen(Qt.NoPen)
        p.setBrush(grad)
        p.drawEllipse(inner)


# ---------------------------------------------------------------------------
# Векторные SVG-кнопки (чёткие на 4K HiDPI)
# ---------------------------------------------------------------------------
class SvgIconButton(QPushButton):
    def __init__(
        self,
        icon_type: str,
        size: int = 26,
        icon_size: float = 14.0,
        accent_color: str = "#6366F1",
        shape: str = "circle",
        parent=None,
    ):
        super().__init__(parent)
        self.icon_type = icon_type
        self.icon_size = icon_size
        self.shape = shape
        self.accent_color = QColor(accent_color)
        self.setFixedSize(size, size)
        self.setCursor(Qt.PointingHandCursor)
        self._hovered = False
        self._svg_cache: dict[tuple[str, float, str, float], QSvgRenderer] = {}
        if icon_type == "pin":
            self.setCheckable(True)

    def set_accent_color(self, hex_color: str):
        self.accent_color = QColor(hex_color)
        self._svg_cache.clear()
        self.update()

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def _get_renderer(
        self,
        stroke_hex: str,
        stroke_opacity: float = 1.0,
        fill_hex: str = "none",
        fill_opacity: float = 0.0,
    ) -> QSvgRenderer:
        key = (stroke_hex, stroke_opacity, fill_hex, fill_opacity)
        renderer = self._svg_cache.get(key)
        if renderer is None:
            svg_text = SVG_ICONS[self.icon_type].format(
                color=stroke_hex,
                stroke_opacity=stroke_opacity,
                fill=fill_hex,
                fill_opacity=fill_opacity,
            )
            renderer = QSvgRenderer(QByteArray(svg_text.encode("utf-8")), self)
            self._svg_cache[key] = renderer
        return renderer

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)

        rect = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        cx, cy = rect.center().x(), rect.center().y()

        ac = QColor(self.accent_color)
        bg = QColor(0, 0, 0, 0)
        border = None
        stroke_hex = "#FFFFFF"
        stroke_op = 1.0
        fill_hex = "none"
        fill_op = 0.0
        rotation = 0.0

        if self.icon_type == "pin":
            if self.isChecked():
                bg = QColor(ac.red(), ac.green(), ac.blue(), 75 if self._hovered else 52)
                border = QColor(ac.red(), ac.green(), ac.blue(), 135)
                stroke_hex = "#FFFFFF"
                stroke_op = 1.0
                fill_hex = ac.name()
                fill_op = 0.35
                rotation = 0.0
            else:
                bg = QColor(255, 255, 255, 22) if self._hovered else QColor(0, 0, 0, 0)
                stroke_hex = "#FFFFFF"
                stroke_op = 0.9 if self._hovered else 0.5
                rotation = 35.0
        elif self.icon_type == "plus":
            if self._hovered:
                bg = QColor(ac.red(), ac.green(), ac.blue(), 175)
                border = QColor(ac.red(), ac.green(), ac.blue(), 220)
                stroke_hex = "#111216" if ac.lightness() > 170 else "#FFFFFF"
                stroke_op = 1.0
            else:
                bg = QColor(ac.red(), ac.green(), ac.blue(), 42)
                border = QColor(ac.red(), ac.green(), ac.blue(), 95)
                stroke_hex = "#FFFFFF"
                stroke_op = 0.9
        elif self.icon_type == "close":
            if self._hovered:
                bg = QColor(244, 63, 94, 58)
                stroke_hex = "#FDA4AF"
                stroke_op = 1.0
            else:
                bg = QColor(0, 0, 0, 0)
                stroke_hex = "#FFFFFF"
                stroke_op = 0.58
        elif self.icon_type in ("up", "down"):
            if self._hovered:
                bg = QColor(255, 255, 255, 24)
                stroke_hex = "#FFFFFF"
                stroke_op = 0.95
            else:
                bg = QColor(0, 0, 0, 0)
                stroke_hex = "#FFFFFF"
                stroke_op = 0.58
        elif self.icon_type == "settings":
            bg = QColor(255, 255, 255, 22) if self._hovered else QColor(0, 0, 0, 0)
            stroke_hex = "#FFFFFF"
            stroke_op = 0.95 if self._hovered else 0.62
        elif self.icon_type == "reset":
            bg = QColor(255, 255, 255, 28) if self._hovered else QColor(255, 255, 255, 16)
            stroke_hex = "#FFFFFF"
            stroke_op = 1.0 if self._hovered else 0.8

        p.setPen(QPen(border, 1.0) if border else Qt.NoPen)
        p.setBrush(bg)
        if self.shape == "rounded":
            p.drawRoundedRect(rect, 10.0, 10.0)
        else:
            p.drawEllipse(rect)

        renderer = self._get_renderer(stroke_hex, stroke_op, fill_hex, fill_op)
        half = self.icon_size / 2.0
        p.save()
        p.translate(cx, cy)
        if rotation:
            p.rotate(rotation)
        renderer.render(p, QRectF(-half, -half, self.icon_size, self.icon_size))
        p.restore()


# ---------------------------------------------------------------------------
# Хранилище заметок в читаемом Markdown (.md)
# ---------------------------------------------------------------------------
class NotesStorage:
    @staticmethod
    def ensure_dir():
        NOTES_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def load() -> list[dict]:
        NotesStorage.ensure_dir()
        if not NOTES_FILE.exists() and LEGACY_NOTES_FILE.exists():
            try:
                NOTES_FILE.parent.mkdir(parents=True, exist_ok=True)
                NOTES_FILE.write_text(LEGACY_NOTES_FILE.read_text(encoding="utf-8"), encoding="utf-8")
            except OSError:
                pass
        if not NOTES_FILE.exists():
            return []

        raw = NOTES_FILE.read_text(encoding="utf-8").strip()
        if not raw:
            return []

        if raw.startswith("# "):
            parts = raw.split("\n", 1)
            raw = parts[1].strip() if len(parts) > 1 else ""

        if not raw:
            return []

        blocks = [b.strip() for b in raw.split("\n---\n") if b.strip()]
        notes = []
        for block in blocks:
            lines = block.splitlines()
            timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")
            if lines and lines[-1].startswith("*") and lines[-1].endswith("*") and len(lines[-1]) > 2:
                timestamp = lines[-1].strip("*").strip()
                text = "\n".join(lines[:-1]).strip()
            else:
                text = block.strip()
            notes.append({"text": text, "timestamp": timestamp})
        return notes

    @staticmethod
    def save(notes: list[dict]):
        NotesStorage.ensure_dir()
        formatted_blocks = []
        for note in notes:
            text = note.get("text", "").strip()
            ts = note.get("timestamp", datetime.now().strftime("%d.%m.%Y %H:%M"))
            formatted_blocks.append(f"{text}\n\n*{ts}*")

        content = "# Локальные заметки\n\n" + "\n\n---\n\n".join(formatted_blocks) + "\n"
        NOTES_FILE.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Тактильный дисплей времени (колесо мыши + вертикальный свайп)
# ---------------------------------------------------------------------------
class TactileTimeLabel(QLabel):
    delta_seconds = Signal(int)

    def __init__(self, language="ru", parent=None):
        super().__init__("25:00", parent)
        self.language = language
        self.setAlignment(Qt.AlignCenter)
        self.setFixedHeight(58)
        self.setCursor(Qt.SizeVerCursor)
        self.setToolTip(LANGUAGES[language]["time_hint"])
        self._dragging = False
        self._last_y = 0
        self._accum_px = 0

        font = QFont("Segoe UI Variable Display", 38, QFont.DemiBold)
        font.setStyleHint(QFont.SansSerif)
        self.setFont(font)
        self.setStyleSheet("color: #F7F9FC; background: transparent; letter-spacing: 0.5px;")

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta == 0:
            return
        step = 15 if (event.modifiers() & Qt.ShiftModifier) else 60
        self.delta_seconds.emit(step if delta > 0 else -step)
        event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._last_y = event.globalPosition().toPoint().y()
            self._accum_px = 0
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging:
            curr_y = event.globalPosition().toPoint().y()
            dy = self._last_y - curr_y
            self._last_y = curr_y
            self._accum_px += dy
            step_px = 10
            if abs(self._accum_px) >= step_px:
                ticks = int(self._accum_px / step_px)
                self._accum_px -= ticks * step_px
                self.delta_seconds.emit(ticks * 60)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._dragging:
            self._dragging = False
            event.accept()
            return
        super().mouseReleaseEvent(event)


# ---------------------------------------------------------------------------
# Плавная градиентная полоса прогресса (внутри развёрнутого окна)
# ---------------------------------------------------------------------------
class SmoothProgressBar(QWidget):
    def __init__(self, theme: dict, orientation="horizontal", parent=None):
        super().__init__(parent)
        self.orientation = orientation
        self.setFixedHeight(8) if orientation == "horizontal" else self.setFixedWidth(8)
        self._progress = 1.0
        self._theme = theme

    def set_orientation(self, orientation: str):
        if orientation not in ("horizontal", "vertical"):
            return
        self.orientation = orientation
        if orientation == "horizontal":
            self.setMinimumSize(0, 8)
            self.setMaximumSize(16777215, 8)
        else:
            self.setMinimumSize(8, 0)
            self.setMaximumSize(8, 16777215)
        self.update()

    def set_theme(self, theme: dict):
        self._theme = theme
        self.update()

    def set_progress(self, value: float):
        self._progress = max(0.0, min(1.0, value))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        rect = QRectF(0, 0, self.width(), self.height())
        radius = min(rect.width(), rect.height()) / 2

        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 22))
        p.drawRoundedRect(rect, radius, radius)

        if self.orientation == "vertical":
            fill_h = rect.height() * self._progress
            if fill_h > 1.5:
                fill_rect = QRectF(0, rect.bottom() - fill_h, rect.width(), fill_h)
                grad = QLinearGradient(0, rect.bottom(), 0, rect.top())
            else:
                return
        else:
            fill_w = rect.width() * self._progress
            if fill_w <= 1.5:
                return
            fill_rect = QRectF(0, 0, fill_w, rect.height())
            grad = QLinearGradient(0, 0, rect.width(), 0)

        if self._progress > 0.25:
            grad.setColorAt(0.0, QColor(self._theme["start"]))
            grad.setColorAt(1.0, QColor(self._theme["end"]))
        else:
            grad.setColorAt(0.0, QColor(self._theme["warn_start"]))
            grad.setColorAt(1.0, QColor(self._theme["warn_end"]))
        p.setBrush(grad)
        p.drawRoundedRect(fill_rect, radius, radius)


# ---------------------------------------------------------------------------
# Карточка локальной заметки
# ---------------------------------------------------------------------------
class NoteCard(QFrame):
    changed = Signal()
    deleted = Signal(object)
    move_up = Signal(object)
    move_down = Signal(object)

    def __init__(self, text: str, timestamp: str, language="ru", parent=None):
        super().__init__(parent)
        self.language = language
        self.timestamp = timestamp
        self.setObjectName("NoteCard")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self.setStyleSheet("""
            #NoteCard {
                background-color: rgb(36, 37, 42);
                border: 1px solid rgb(63, 64, 71);
                border-radius: 12px;
            }
            #NoteCard:hover {
                background-color: rgb(44, 45, 51);
                border: 1px solid rgb(87, 88, 98);
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(7)

        self.editor = QPlainTextEdit(text)
        self.editor.setPlaceholderText(LANGUAGES[language]["new_note"])
        self.editor.setFrameShape(QFrame.NoFrame)
        self.editor.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.editor.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.editor.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.editor.setStyleSheet("""
            QPlainTextEdit {
                background: transparent;
                color: #ECEEF2;
                font-family: 'Segoe UI';
                font-size: 13px;
                selection-background-color: rgba(99, 102, 241, 140);
            }
        """)
        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.document().documentLayout().documentSizeChanged.connect(self._adjust_height)
        layout.addWidget(self.editor)

        footer = QHBoxLayout()
        footer.setContentsMargins(2, 0, 0, 0)
        footer.setSpacing(4)

        self.ts_label = QLabel(self.timestamp)
        self.ts_label.setStyleSheet("color: rgba(255, 255, 255, 145); font-size: 11px; background: transparent;")
        footer.addWidget(self.ts_label)
        footer.addStretch()

        self.btn_up = SvgIconButton("up", size=22, icon_size=12.0)
        btn_up = self.btn_up
        btn_up.setToolTip(LANGUAGES[language]["move_up"])
        btn_up.clicked.connect(lambda: self.move_up.emit(self))
        footer.addWidget(btn_up)

        self.btn_down = SvgIconButton("down", size=22, icon_size=12.0)
        btn_down = self.btn_down
        btn_down.setToolTip(LANGUAGES[language]["move_down"])
        btn_down.clicked.connect(lambda: self.move_down.emit(self))
        footer.addWidget(btn_down)

        self.del_btn = SvgIconButton("close", size=22, icon_size=11.5)
        del_btn = self.del_btn
        del_btn.setToolTip(LANGUAGES[language]["delete_note"])
        del_btn.clicked.connect(lambda: self.deleted.emit(self))
        footer.addWidget(del_btn)

        layout.addLayout(footer)
        QTimer.singleShot(0, self._adjust_height)

    def _on_text_changed(self):
        self._adjust_height()
        self.changed.emit()

    def _adjust_height(self):
        doc = self.editor.document()
        line_count = max(1.0, doc.size().height())
        line_h = self.editor.fontMetrics().lineSpacing()
        margins = self.editor.contentsMargins()
        doc_margin = doc.documentMargin() * 2.0
        h = int(line_count * line_h + doc_margin + margins.top() + margins.bottom() + 6)
        self.editor.setFixedHeight(max(32, h))
        self.updateGeometry()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(0, self._adjust_height)

    def to_dict(self) -> dict:
        return {"text": self.editor.toPlainText(), "timestamp": self.timestamp}


# ---------------------------------------------------------------------------
# Главное окно виджета
# ---------------------------------------------------------------------------
class FocusWidget(QWidget):
    STATE_EXPANDED = "expanded"
    STATE_BAR = "bar"
    STATE_DOT = "dot"

    MIN_WIDTH = 250
    MIN_HEIGHT = 270

    def __init__(self):
        super().__init__()
        self.config = self._load_config()
        self.language = self.config.get("language", "ru")
        if self.language not in LANGUAGES:
            self.language = "ru"
        self.setWindowTitle("Focus Widget")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self._apply_window_flags(self.config.get("always_on_top", True))

        self.expanded_size = QSize(
            max(self.MIN_WIDTH, self.config.get("width", 295)),
            max(self.MIN_HEIGHT, self.config.get("height", 285)),
        )
        self.bar_size = QSize(230, 14)
        self.dot_size = QSize(34, 34)
        self.view_state = self.STATE_EXPANDED
        self.bg_opacity = float(self.config.get("opacity", 0.86))
        self.is_pinned = bool(self.config.get("pinned", False))

        saved_theme = self.config.get("theme", "indigo")
        self.theme_key = saved_theme if saved_theme in GRADIENT_THEMES else "indigo"

        self.progress_orientation = self.config.get("progress_orientation", "auto")
        if self.progress_orientation not in ("auto", "horizontal", "vertical"):
            self.progress_orientation = "auto"
        self.progress_is_vertical = False

        self.total_seconds = 25 * 60
        self.remaining_seconds = float(self.total_seconds)
        self.is_running = False
        self._last_tick_time = None

        self._drag_pos: QPoint | None = None
        self._resize_mode: str | None = None
        self._resize_start_pos: QPoint | None = None
        self._resize_start_geom: QRect | None = None
        self.resize_margin = 8

        self._is_animating = False
        self._anim_rect = QRectF()
        self._target_screen_rect = QRect()

        self.anim = QVariantAnimation(self)
        self.anim.setDuration(200)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self._on_anim_value_changed)
        self.anim.finished.connect(self._on_anim_finished)

        self.collapse_timer = QTimer(self)
        self.collapse_timer.setSingleShot(True)
        self.collapse_timer.setInterval(380)
        self.collapse_timer.timeout.connect(self._try_collapse)

        self.tick_timer = QTimer(self)
        self.tick_timer.setInterval(16)
        self.tick_timer.timeout.connect(self._on_tick)

        self._build_ui()
        self._apply_theme()
        self._load_notes()
        self._setup_tray()

        screen = QApplication.primaryScreen().availableGeometry()
        default_x = screen.x() + screen.width() - self.expanded_size.width() - 24
        default_y = screen.y() + 24

        x = self.config.get("x", default_x)
        y = self.config.get("y", default_y)
        self.setGeometry(x, y, self.expanded_size.width(), self.expanded_size.height())
        self._sync_timer_ui()

    def _on_position_changed(self):
        self._update_progress_orientation()

    @property
    def current_theme(self) -> dict:
        return GRADIENT_THEMES[self.theme_key]

    # --- Системный трей Windows ---
    def tr(self, key: str) -> str:
        return LANGUAGES[self.language][key]

    def _load_app_icon(self) -> QIcon:
        ico_path = get_resource_path("icon.ico")
        if ico_path.exists():
            icon = QIcon(str(ico_path))
            if not icon.isNull():
                return icon

        # Запасная векторная иконка, если icon.ico не найден
        pm = QPixmap(64, 64)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        grad = QLinearGradient(0, 0, 64, 64)
        grad.setColorAt(0.0, QColor(self.current_theme["start"]))
        grad.setColorAt(1.0, QColor(self.current_theme["end"]))
        p.setPen(Qt.NoPen)
        p.setBrush(grad)
        p.drawRoundedRect(4, 4, 56, 56, 16, 16)
        p.end()
        return QIcon(pm)

    def _setup_tray(self):
        app_icon = self._load_app_icon()
        self.setWindowIcon(app_icon)

        self.tray_icon = QSystemTrayIcon(app_icon, self)
        self.tray_icon.setToolTip("Focus Widget")

        tray_menu = QMenu()
        tray_menu.setStyleSheet("""
            QMenu {
                background-color: #181920;
                color: #ECEEF2;
                border: 1px solid rgba(255, 255, 255, 28);
                border-radius: 8px;
                padding: 4px;
                font-family: 'Segoe UI';
                font-size: 12px;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 5px;
            }
            QMenu::item:selected {
                background-color: rgba(255, 255, 255, 22);
            }
            QMenu::separator {
                height: 1px;
                background: rgba(255, 255, 255, 18);
                margin: 4px 8px;
            }
        """)

        self.act_show = QAction(self.tr("show"), self)
        self.act_show.triggered.connect(self._show_from_tray)
        tray_menu.addAction(self.act_show)

        self.act_hide = QAction(self.tr("hide"), self)
        self.act_hide.triggered.connect(self.hide)
        tray_menu.addAction(self.act_hide)

        tray_menu.addSeparator()

        self.act_quit = QAction(self.tr("quit"), self)
        self.act_quit.triggered.connect(self._quit_app)
        tray_menu.addAction(self.act_quit)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    def _show_from_tray(self):
        self.show()
        self.raise_()
        self.activateWindow()
        if self.view_state != self.STATE_EXPANDED:
            self._morph_to(self.STATE_EXPANDED)

    def _on_tray_activated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            if self.isVisible():
                self.hide()
            else:
                self._show_from_tray()

    def _effective_progress_orientation(self) -> str:
        if self.progress_orientation != "auto":
            return self.progress_orientation
        screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        distances = {
            "left": abs(self.x() - screen.left()),
            "right": abs(screen.right() - self.geometry().right()),
            "top": abs(self.y() - screen.top()),
            "bottom": abs(screen.bottom() - self.geometry().bottom()),
        }
        edge = min(distances, key=distances.get)
        return "vertical" if edge in ("left", "right") else "horizontal"

    def _update_progress_orientation(self):
        """The expanded timer always uses its normal horizontal bar.
        Orientation is applied only to the collapsed STATE_BAR indicator.
        """
        return

    def _progress_bar_geometry(self) -> QRect:
        page_width = self.timer_page.width()
        screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        left_distance = abs(self.x() - screen.left())
        right_distance = abs(screen.right() - self.geometry().right())
        x = 5 if left_distance <= right_distance else max(5, page_width - 13)
        return QRect(x, 58, 8, max(40, self.timer_page.height() - 112))

    def _rebuild_timer_layout(self):
        return

    def _collapsed_bar_is_vertical(self) -> bool:
        return self._effective_progress_orientation() == "vertical"

    # --- Конфиг ---
    def _load_config(self) -> dict:
        if CONFIG_FILE.exists():
            try:
                return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def _save_config(self):
        base_rect = self._target_screen_rect if (self._is_animating and not self._target_screen_rect.isNull()) else self.geometry()
        save_x = base_rect.x()
        if self.view_state != self.STATE_EXPANDED:
            save_x = base_rect.x() + base_rect.width() - self.expanded_size.width()

        data = {
            "x": save_x,
            "y": self.y(),
            "width": self.expanded_size.width(),
            "height": self.expanded_size.height(),
            "opacity": round(self.bg_opacity, 2),
            "pinned": self.is_pinned,
            "theme": self.theme_key,
            "language": self.language,
            "always_on_top": self.topmost_cb.isChecked() if hasattr(self, "topmost_cb") else True,
            "progress_orientation": self.progress_orientation,
        }
        try:
            CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _apply_window_flags(self, topmost: bool):
        flags = Qt.FramelessWindowHint | Qt.Tool
        if topmost:
            flags |= Qt.WindowStaysOnTopHint
        was_visible = self.isVisible()
        self.setWindowFlags(flags)
        if was_visible:
            self.show()

    # --- Применение цветовой темы ---
    def _slider_stylesheet(self, accent: str) -> str:
        c = QColor(accent)
        return f"""
            QSlider::groove:horizontal {{
                height: 4px;
                background: rgba(255, 255, 255, 24);
                border-radius: 2px;
            }}
            QSlider::sub-page:horizontal {{
                background: rgba({c.red()}, {c.green()}, {c.blue()}, 190);
                border-radius: 2px;
            }}
            QSlider::handle:horizontal {{
                background: #FFFFFF;
                width: 12px;
                height: 12px;
                margin: -4px 0;
                border-radius: 6px;
            }}
            QSlider::handle:hover {{
                background: #F1F5F9;
            }}
        """

    def _checkbox_stylesheet(self, accent: str) -> str:
        return f"""
            QCheckBox {{
                color: rgba(255, 255, 255, 195);
                font-size: 12px;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 16px; height: 16px;
                border-radius: 5px;
                border: 1px solid rgb(116, 117, 126);
                background: rgb(37, 38, 44);
            }}
            QCheckBox::indicator:hover {{
                border-color: rgb(154, 156, 166);
                background: rgb(48, 49, 56);
            }}
            QCheckBox::indicator:checked {{
                background: {accent};
                border: 1px solid {accent};
            }}
        """

    def _apply_theme(self):
        t = self.current_theme
        self.progress_bar.set_theme(t)

        btn_text_color = "#111216" if self.theme_key == "mono" else "#FFFFFF"
        self.btn_start.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t['start']}, stop:1 {t['end']});
                color: {btn_text_color};
                border: none;
                border-radius: 10px;
                font-family: 'Segoe UI';
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t['hover_start']}, stop:1 {t['hover_end']});
            }}
        """)

        slider_css = self._slider_stylesheet(t["accent"])
        self.time_slider.setStyleSheet(slider_css)
        self.op_slider.setStyleSheet(slider_css)

        cb_css = self._checkbox_stylesheet(t["accent"])
        self.topmost_cb.setStyleSheet(cb_css)
        self.autostart_cb.setStyleSheet(cb_css)

        self.btn_pin.set_accent_color(t["accent"])
        self.btn_add_note.set_accent_color(t["accent"])

        for key, swatch in self.theme_swatches.items():
            swatch.setChecked(key == self.theme_key)
        self.theme_name_lbl.setText(LANGUAGES[self.language]["theme_names"][self.theme_key])
        self.update()

    def _select_theme(self, theme_key: str):
        if theme_key not in GRADIENT_THEMES:
            return
        self.theme_key = theme_key
        self._apply_theme()
        self._save_config()

    # --- Интерфейс ---
    def _build_ui(self):
        self.content = QWidget(self)
        self.content.setMouseTracking(True)
        self.content.setStyleSheet("background: transparent;")

        root = QVBoxLayout(self.content)
        root.setContentsMargins(18, 14, 18, 16)
        root.setSpacing(12)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)

        self.btn_tab_timer = self._make_tab_button(self.tr("timer"), True)
        self.btn_tab_notes = self._make_tab_button(self.tr("notes"), False)
        self.btn_tab_timer.clicked.connect(lambda: self._switch_page(0))
        self.btn_tab_notes.clicked.connect(lambda: self._switch_page(1))

        top_bar.addWidget(self.btn_tab_timer)
        top_bar.addWidget(self.btn_tab_notes)
        top_bar.addStretch()

        self.btn_pin = SvgIconButton("pin", size=26, icon_size=14.0, accent_color=self.current_theme["accent"])
        self.btn_pin.setChecked(self.is_pinned)
        self.btn_pin.setToolTip(self.tr("pin"))
        self.btn_pin.toggled.connect(self._on_pin_toggled)
        top_bar.addWidget(self.btn_pin)

        self.btn_settings = QPushButton("⚙")
        self.btn_settings.setFixedSize(26, 26)
        self.btn_settings.setCursor(Qt.PointingHandCursor)
        self.btn_settings.setToolTip(self.tr("settings"))
        self.btn_settings.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: rgba(255, 255, 255, 115);
                border: none;
                border-radius: 13px;
                font-size: 15px;
                padding-bottom: 1px;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 22);
                color: rgba(255, 255, 255, 230);
            }
        """)
        self.btn_settings.clicked.connect(self._toggle_settings)
        top_bar.addWidget(self.btn_settings)

        root.addLayout(top_bar)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_timer_page())
        self.stack.addWidget(self._build_notes_page())
        self.stack.addWidget(self._build_settings_page())
        root.addWidget(self.stack, 1)

    def _make_tab_button(self, text: str, active: bool) -> QPushButton:
        btn = QPushButton(text)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setCheckable(True)
        btn.setChecked(active)
        btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: rgba(255, 255, 255, 130);
                border: none;
                border-radius: 9px;
                padding: 4px 10px;
                font-family: 'Segoe UI';
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                color: rgba(255, 255, 255, 210);
                background: rgba(255, 255, 255, 12);
            }
            QPushButton:checked {
                color: #FFFFFF;
                background: rgba(255, 255, 255, 24);
            }
        """)
        return btn

    def _build_timer_page(self) -> QWidget:
        page = QWidget()
        self.timer_page = page
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 10, 0, 0)
        layout.setSpacing(12)

        self.time_label = TactileTimeLabel(self.language)
        self.time_label.delta_seconds.connect(self._adjust_time)
        layout.addWidget(self.time_label)

        self.progress_bar = SmoothProgressBar(self.current_theme)
        self.timer_layout = layout
        layout.addWidget(self.progress_bar)

        self.time_slider = QSlider(Qt.Horizontal)
        self.time_slider.setRange(1, 120)
        self.time_slider.setValue(25)
        self.time_slider.setCursor(Qt.PointingHandCursor)
        self.time_slider.valueChanged.connect(self._on_slider_changed)
        layout.addWidget(self.time_slider)

        presets_row = QHBoxLayout()
        presets_row.setSpacing(6)
        for mins in (5, 15, 25, 45, 60):
            b = QPushButton(f"{mins}{self.tr('minutes')}")
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("""
                QPushButton {
                    background: rgb(42, 43, 49);
                    color: rgb(225, 228, 235);
                    border: 1px solid rgb(70, 71, 79);
                    border-radius: 8px;
                    padding: 5px 0;
                    font-size: 11px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: rgb(52, 53, 60);
                    border-color: rgb(96, 98, 108);
                    color: #FFFFFF;
                }
            """)
            b.clicked.connect(lambda checked=False, m=mins: self._set_minutes(m))
            presets_row.addWidget(b)
        layout.addLayout(presets_row)

        layout.addStretch()

        controls = QHBoxLayout()
        controls.setSpacing(8)

        self.btn_start = QPushButton(self.tr("start"))
        self.btn_start.setCursor(Qt.PointingHandCursor)
        self.btn_start.setFixedHeight(36)
        self.btn_start.clicked.connect(self._toggle_timer)
        controls.addWidget(self.btn_start, 3)

        self.btn_reset = SvgIconButton("reset", size=36, icon_size=15.0, shape="rounded")
        self.btn_reset.setToolTip(self.tr("reset"))
        self.btn_reset.clicked.connect(self._reset_timer)
        controls.addWidget(self.btn_reset)

        layout.addLayout(controls)
        return page

    def _build_notes_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 8, 0, 0)
        layout.setSpacing(10)

        header = QHBoxLayout()
        self.notes_header_lbl = QLabel(self.tr("notes_folder"))
        lbl = self.notes_header_lbl
        lbl.setStyleSheet("color: rgba(255, 255, 255, 165); font-size: 11px;")
        header.addWidget(lbl)
        header.addStretch()

        self.btn_add_note = SvgIconButton("plus", size=22, icon_size=12.0, accent_color=self.current_theme["accent"])
        self.btn_add_note.setToolTip(self.tr("add_note"))
        self.btn_add_note.clicked.connect(self._add_note)
        header.addWidget(self.btn_add_note)
        layout.addLayout(header)

        self.notes_scroll = QScrollArea()
        self.notes_scroll.setWidgetResizable(True)
        self.notes_scroll.setFrameShape(QFrame.NoFrame)
        self.notes_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.notes_scroll.setStyleSheet(self._scroll_stylesheet())

        self.notes_container = QWidget()
        self.notes_container.setStyleSheet("background: transparent;")
        self.notes_layout = QVBoxLayout(self.notes_container)
        self.notes_layout.setContentsMargins(0, 0, 6, 0)
        self.notes_layout.setSpacing(8)
        self.notes_layout.setAlignment(Qt.AlignTop)

        self.notes_scroll.setWidget(self.notes_container)
        layout.addWidget(self.notes_scroll, 1)
        return page

    def _scroll_stylesheet(self) -> str:
        return """
            QScrollArea { background: transparent; }
            QScrollBar:vertical {
                background: transparent;
                width: 5px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 45);
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """

    def _settings_combo_stylesheet(self) -> str:
        return """
            QComboBox {
                background-color: rgb(42, 43, 49);
                color: rgb(236, 238, 242);
                border: 1px solid rgb(70, 71, 79);
                border-radius: 9px;
                padding: 0 24px 0 10px;
                min-height: 30px;
                font-size: 12px;
                font-weight: 500;
            }
            QComboBox:hover { border-color: rgb(115, 117, 130); }
            QComboBox:focus { border-color: rgb(130, 144, 255); }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 30px;
                border: none;
                background: transparent;
            }
            QComboBox::down-arrow {
                image: none;
                width: 7px;
                height: 7px;
                border-right: 1px solid rgb(190, 194, 205);
                border-bottom: 1px solid rgb(190, 194, 205);
            }
            QComboBox QAbstractItemView {
                background-color: rgb(42, 43, 49);
                color: rgb(236, 238, 242);
                border: 1px solid rgb(70, 71, 79);
                selection-background-color: rgb(70, 71, 79);
                padding: 4px;
                outline: none;
            }
        """

    def _build_settings_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(self._scroll_stylesheet())

        page = QWidget()
        page.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(6, 10, 18, 6)
        layout.setSpacing(14)

        op_row = QHBoxLayout()
        self.op_lbl = QLabel(self.tr("opacity"))
        op_lbl = self.op_lbl
        op_lbl.setStyleSheet("color: rgba(255, 255, 255, 205); font-size: 12px;")
        self.op_val_lbl = QLabel(f"{int(self.bg_opacity * 100)}%")
        self.op_val_lbl.setStyleSheet("color: rgba(255, 255, 255, 165); font-size: 12px;")
        op_row.addWidget(op_lbl)
        op_row.addStretch()
        op_row.addWidget(self.op_val_lbl)
        layout.addLayout(op_row)

        self.op_slider = QSlider(Qt.Horizontal)
        self.op_slider.setRange(25, 100)
        self.op_slider.setValue(int(self.bg_opacity * 100))
        self.op_slider.setCursor(Qt.PointingHandCursor)
        self.op_slider.valueChanged.connect(self._on_opacity_changed)
        layout.addWidget(self.op_slider)

        theme_row = QHBoxLayout()
        self.theme_lbl = QLabel(self.tr("gradient"))
        theme_lbl = self.theme_lbl
        theme_lbl.setStyleSheet("color: rgba(255, 255, 255, 205); font-size: 12px;")
        self.theme_name_lbl = QLabel(LANGUAGES[self.language]["theme_names"][self.theme_key])
        self.theme_name_lbl.setStyleSheet("color: rgba(255, 255, 255, 165); font-size: 11px;")
        theme_row.addWidget(theme_lbl)
        theme_row.addStretch()
        theme_row.addWidget(self.theme_name_lbl)
        layout.addLayout(theme_row)

        swatches_row = QHBoxLayout()
        swatches_row.setSpacing(8)
        self.theme_swatches: dict[str, ThemeSwatchButton] = {}
        for key, data in GRADIENT_THEMES.items():
            swatch = ThemeSwatchButton(key, data)
            swatch.setChecked(key == self.theme_key)
            swatch.clicked.connect(lambda checked=False, k=key: self._select_theme(k))
            self.theme_swatches[key] = swatch
            swatches_row.addWidget(swatch)
        swatches_row.addStretch()
        layout.addLayout(swatches_row)

        self.language_combo = QComboBox()
        self.language_combo.addItem("Русский", "ru")
        self.language_combo.addItem("English", "en")
        self.language_combo.setCurrentIndex(0 if self.language == "ru" else 1)
        self.language_combo.setToolTip("Русский / English")
        self.language_combo.currentIndexChanged.connect(
            lambda index: self._set_language(self.language_combo.itemData(index))
        )
        self.language_combo.setFixedHeight(30)
        self.language_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.language_combo.setStyleSheet(self._settings_combo_stylesheet())

        language_row = QVBoxLayout()
        language_row.setSpacing(6)
        language_row.setContentsMargins(0, 0, 0, 0)
        self.language_lbl = QLabel(self.tr("language"))
        language_row.addWidget(self.language_lbl)
        language_row.addWidget(self.language_combo)
        layout.addLayout(language_row)

        orientation_row = QVBoxLayout()
        orientation_row.setSpacing(6)
        orientation_row.setContentsMargins(0, 0, 0, 0)
        self.orientation_lbl = QLabel(self.tr("orientation"))
        self.orientation_combo = QComboBox()
        self.orientation_combo.addItem(self.tr("orientation_auto"), "auto")
        self.orientation_combo.addItem(self.tr("orientation_horizontal"), "horizontal")
        self.orientation_combo.addItem(self.tr("orientation_vertical"), "vertical")
        self.orientation_combo.setCurrentIndex({"auto": 0, "horizontal": 1, "vertical": 2}[self.progress_orientation])
        self.orientation_combo.currentIndexChanged.connect(
            lambda index: self._set_progress_orientation(self.orientation_combo.itemData(index))
        )
        self.orientation_combo.setFixedHeight(30)
        self.orientation_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.orientation_combo.setStyleSheet(self._settings_combo_stylesheet())
        orientation_row.addWidget(self.orientation_lbl)
        orientation_row.addWidget(self.orientation_combo)
        layout.addLayout(orientation_row)

        self.topmost_cb = QCheckBox(self.tr("always_on_top"))
        self.topmost_cb.setChecked(self.config.get("always_on_top", True))
        self.topmost_cb.setCursor(Qt.PointingHandCursor)
        self.topmost_cb.toggled.connect(self._on_topmost_toggled)
        layout.addWidget(self.topmost_cb)

        self.autostart_cb = QCheckBox(self.tr("autostart"))
        self.autostart_cb.setChecked(is_autostart_enabled())
        self.autostart_cb.setCursor(Qt.PointingHandCursor)
        self.autostart_cb.toggled.connect(set_autostart)
        layout.addWidget(self.autostart_cb)

        self.btn_folder = QPushButton(self.tr("open_notes"))
        btn_folder = self.btn_folder
        btn_folder.setCursor(Qt.PointingHandCursor)
        btn_folder.setFixedHeight(30)
        btn_folder.setStyleSheet("""
            QPushButton {
                background: rgb(42, 43, 49);
                color: rgb(236, 238, 242);
                border: 1px solid rgb(70, 71, 79);
                border-radius: 8px;
                font-size: 12px;
            }
            QPushButton:hover {
                background: rgb(52, 53, 60);
                border-color: rgb(96, 98, 108);
            }
        """)
        btn_folder.clicked.connect(self._open_notes_folder)
        layout.addWidget(btn_folder)

        layout.addSpacing(4)
        layout.addStretch()

        self.btn_quit = QPushButton(self.tr("close_widget"))
        btn_quit = self.btn_quit
        btn_quit.setCursor(Qt.PointingHandCursor)
        btn_quit.setFixedHeight(28)
        btn_quit.setStyleSheet("""
            QPushButton {
                background: rgba(244, 63, 94, 40);
                color: #FDA4AF;
                border: none;
                border-radius: 9px;
                font-size: 12px;
            }
            QPushButton:hover {
                background: rgba(244, 63, 94, 95);
                color: #FFFFFF;
            }
        """)
        btn_quit.clicked.connect(self._quit_app)
        layout.addWidget(btn_quit)

        scroll.setWidget(page)
        return scroll

    def _set_language(self, language: str):
        if language not in LANGUAGES or language == self.language:
            return
        self.language = language
        self._apply_language()
        self._save_config()

    def _set_progress_orientation(self, orientation: str):
        if orientation not in ("auto", "horizontal", "vertical"):
            return
        self.progress_orientation = orientation
        self._update_progress_orientation()
        self._save_config()

    def _apply_language(self):
        self.setWindowTitle("Focus Widget")
        self.btn_tab_timer.setText(self.tr("timer"))
        self.btn_tab_notes.setText(self.tr("notes"))
        self.btn_pin.setToolTip(self.tr("pin"))
        self.btn_settings.setToolTip(self.tr("settings"))
        self.time_label.setToolTip(self.tr("time_hint"))
        self.btn_start.setText(self.tr("pause") if self.is_running else self.tr("start"))
        self.btn_reset.setToolTip(self.tr("reset"))
        self.notes_header_lbl.setText(self.tr("notes_folder"))
        self.btn_add_note.setToolTip(self.tr("add_note"))
        self.op_lbl.setText(self.tr("opacity"))
        self.theme_name_lbl.setText(LANGUAGES[self.language]["theme_names"][self.theme_key])
        self.language_lbl.setText(self.tr("language"))
        self.language_combo.setItemText(0, "Русский")
        self.language_combo.setItemText(1, "English")
        self.orientation_lbl.setText(self.tr("orientation"))
        self.orientation_combo.setItemText(0, self.tr("orientation_auto"))
        self.orientation_combo.setItemText(1, self.tr("orientation_horizontal"))
        self.orientation_combo.setItemText(2, self.tr("orientation_vertical"))
        self.topmost_cb.setText(self.tr("always_on_top"))
        self.autostart_cb.setText(self.tr("autostart"))
        self.btn_folder.setText(self.tr("open_notes"))
        self.btn_quit.setText(self.tr("close_widget"))
        self.act_show.setText(self.tr("show"))
        self.act_hide.setText(self.tr("hide"))
        self.act_quit.setText(self.tr("quit"))
        for card in self.note_cards:
            card.editor.setPlaceholderText(self.tr("new_note"))
            card.btn_up.setToolTip(self.tr("move_up"))
            card.btn_down.setToolTip(self.tr("move_down"))
            card.del_btn.setToolTip(self.tr("delete_note"))

    # --- Навигация и закрепление ---
    def _switch_page(self, idx: int):
        self.stack.setCurrentIndex(idx)
        self.btn_tab_timer.setChecked(idx == 0)
        self.btn_tab_notes.setChecked(idx == 1)

    def _toggle_settings(self):
        if self.stack.currentIndex() == 2:
            self._switch_page(0)
        else:
            self.stack.setCurrentIndex(2)
            self.btn_tab_timer.setChecked(False)
            self.btn_tab_notes.setChecked(False)

    def _on_pin_toggled(self, checked: bool):
        self.is_pinned = checked
        if checked:
            self.collapse_timer.stop()
            if self.view_state != self.STATE_EXPANDED:
                self._morph_to(self.STATE_EXPANDED)
        self._save_config()

    # --- Логика таймера ---
    def _set_minutes(self, mins: int):
        self.is_running = False
        self.tick_timer.stop()
        self.total_seconds = max(60, mins * 60)
        self.remaining_seconds = float(self.total_seconds)
        self.time_slider.blockSignals(True)
        self.time_slider.setValue(min(120, mins))
        self.time_slider.blockSignals(False)
        self._sync_timer_ui()

    def _on_slider_changed(self, mins: int):
        if self.is_running:
            self.is_running = False
            self.tick_timer.stop()
        self.total_seconds = mins * 60
        self.remaining_seconds = float(self.total_seconds)
        self._sync_timer_ui()

    def _adjust_time(self, delta_sec: int):
        if self.is_running:
            self.remaining_seconds = max(0.0, self.remaining_seconds + delta_sec)
            if self.remaining_seconds > self.total_seconds:
                self.total_seconds = int(self.remaining_seconds)
        else:
            new_total = max(15, min(180 * 60, int(self.remaining_seconds) + delta_sec))
            self.total_seconds = new_total
            self.remaining_seconds = float(new_total)
            self.time_slider.blockSignals(True)
            self.time_slider.setValue(max(1, min(120, new_total // 60)))
            self.time_slider.blockSignals(False)
        self._sync_timer_ui()

    def _toggle_timer(self):
        if self.remaining_seconds <= 0:
            self.remaining_seconds = float(self.total_seconds)
        self.is_running = not self.is_running
        if self.is_running:
            self._last_tick_time = time.monotonic()
            self.tick_timer.start()
        else:
            self.tick_timer.stop()
        self._sync_timer_ui()

    def _reset_timer(self):
        self.is_running = False
        self.tick_timer.stop()
        self.remaining_seconds = float(self.total_seconds)
        self._sync_timer_ui()

    def _on_tick(self):
        now = time.monotonic()
        dt = now - (self._last_tick_time or now)
        self._last_tick_time = now
        self.remaining_seconds = max(0.0, self.remaining_seconds - dt)

        if self.remaining_seconds <= 0.0:
            self.is_running = False
            self.tick_timer.stop()
            if winsound:
                try:
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                except Exception:
                    pass
            if self.view_state == self.STATE_BAR:
                self._morph_to(self.STATE_EXPANDED)

        self._sync_timer_ui()
        if self.view_state != self.STATE_EXPANDED:
            self.update()

    def _sync_timer_ui(self):
        rem = int(self.remaining_seconds + 0.999) if self.remaining_seconds > 0 else 0
        mins, secs = divmod(rem, 60)
        self.time_label.setText(f"{mins:02d}:{secs:02d}")
        progress = self.remaining_seconds / self.total_seconds if self.total_seconds > 0 else 0.0
        self.progress_bar.set_progress(progress)
        self.btn_start.setText(self.tr("pause") if self.is_running else self.tr("start"))

    # --- Логика заметок ---
    def _load_notes(self):
        self.note_cards: list[NoteCard] = []
        for item in NotesStorage.load():
            self._insert_note_card(item["text"], item["timestamp"], focus=False)

    def _add_note(self):
        ts = datetime.now().strftime("%d.%m.%Y %H:%M")
        self._insert_note_card("", ts, focus=True, prepend=True)
        self._save_notes()

    def _insert_note_card(self, text: str, timestamp: str, focus: bool = False, prepend: bool = False):
        card = NoteCard(text, timestamp, self.language)
        card.changed.connect(self._save_notes)
        card.deleted.connect(self._delete_note_card)
        card.move_up.connect(lambda c: self._move_note_card(c, -1))
        card.move_down.connect(lambda c: self._move_note_card(c, 1))

        if prepend:
            self.notes_layout.insertWidget(0, card)
            self.note_cards.insert(0, card)
        else:
            self.notes_layout.addWidget(card)
            self.note_cards.append(card)

        if focus:
            card.editor.setFocus()

    def _move_note_card(self, card: NoteCard, direction: int):
        if card not in self.note_cards:
            return
        idx = self.note_cards.index(card)
        new_idx = idx + direction
        if new_idx < 0 or new_idx >= len(self.note_cards):
            return

        self.note_cards.pop(idx)
        self.note_cards.insert(new_idx, card)
        self.notes_layout.removeWidget(card)
        self.notes_layout.insertWidget(new_idx, card)
        self._save_notes()

    def _delete_note_card(self, card: NoteCard):
        if card in self.note_cards:
            self.note_cards.remove(card)
        card.setParent(None)
        card.deleteLater()
        self._save_notes()

    def _save_notes(self):
        NotesStorage.save([c.to_dict() for c in self.note_cards])

    # --- Настройки ---
    def _on_opacity_changed(self, value: int):
        self.bg_opacity = value / 100.0
        self.op_val_lbl.setText(f"{value}%")
        self.update()
        self._save_config()

    def _on_topmost_toggled(self, checked: bool):
        self._apply_window_flags(checked)
        self._save_config()

    def _open_notes_folder(self):
        NotesStorage.ensure_dir()
        os.startfile(str(NOTES_DIR))

    def _quit_app(self):
        self._save_notes()
        self._save_config()
        if hasattr(self, "tray_icon"):
            self.tray_icon.hide()
        QApplication.quit()

    # --- Морфинг при наведении / уходе курсора ---
    def _is_editing_text(self) -> bool:
        fw = QApplication.focusWidget()
        return isinstance(fw, QPlainTextEdit) and self.isAncestorOf(fw)

    def enterEvent(self, event):
        self.collapse_timer.stop()
        if self.view_state != self.STATE_EXPANDED:
            self._morph_to(self.STATE_EXPANDED)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if not self.is_pinned and not self._drag_pos and not self._resize_mode:
            self.collapse_timer.start()
        super().leaveEvent(event)

    def _try_collapse(self):
        if self.is_pinned or self._drag_pos or self._resize_mode:
            return
        if self.rect().contains(self.mapFromGlobal(QCursor.pos())):
            return
        if self._is_editing_text():
            return
        target = self.STATE_BAR if self.is_running else self.STATE_DOT
        self._morph_to(target)

    def _current_visual_screen_rect(self) -> QRectF:
        if self._is_animating and not self._anim_rect.isNull():
            return QRectF(
                self.x() + self._anim_rect.x(),
                self.y() + self._anim_rect.y(),
                self._anim_rect.width(),
                self._anim_rect.height(),
            )
        g = self.geometry()
        return QRectF(g.x(), g.y(), g.width(), g.height())

    def _morph_to(self, target_state: str):
        if self.view_state == target_state and self.anim.state() != QVariantAnimation.Running:
            return

        current_visual = self._current_visual_screen_rect()
        self.anim.stop()
        self.view_state = target_state

        if target_state != self.STATE_EXPANDED:
            self.content.hide()

        if target_state == self.STATE_EXPANDED:
            target_size = self.expanded_size
        elif target_state == self.STATE_BAR:
            if self._collapsed_bar_is_vertical():
                target_size = QSize(self.bar_size.height(), max(180, min(self.expanded_size.height(), 360)))
            else:
                target_size = QSize(max(180, min(self.expanded_size.width(), 280)), self.bar_size.height())
        else:
            target_size = self.dot_size

        # Keep the collapsed indicator attached to the nearest work-area edge.
        screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        if target_state == self.STATE_BAR and self._collapsed_bar_is_vertical():
            left_distance = abs(current_visual.x() - screen.left())
            right_distance = abs(screen.right() - (current_visual.x() + current_visual.width()))
            x = screen.left() + 8 if left_distance <= right_distance else screen.right() - target_size.width() - 8
            y = round(current_visual.y())
        else:
            # Фиксируем правый край: сворачиваемся вправо, раскрываемся влево
            right_edge = round(current_visual.x() + current_visual.width())
            x = right_edge - target_size.width()
            y = round(current_visual.y())

        screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        min_x = screen.x() + 8
        max_x = screen.x() + screen.width() - target_size.width() - 8
        min_y = screen.y() + 8
        max_y = screen.y() + screen.height() - target_size.height() - 8

        x = max(min_x, min(x, max_x))
        y = max(min_y, min(y, max_y))

        target_rect = QRect(x, y, target_size.width(), target_size.height())
        self._target_screen_rect = target_rect

        # Расширяем холст окна ОДИН раз до объединения начального и конечного прямоугольников,
        # чтобы окно Windows не двигалось попиксельно во время анимации (без дёргания).
        canvas_rect = current_visual.toAlignedRect().united(target_rect)
        start_local = QRectF(
            current_visual.x() - canvas_rect.x(),
            current_visual.y() - canvas_rect.y(),
            current_visual.width(),
            current_visual.height(),
        )
        end_local = QRectF(
            target_rect.x() - canvas_rect.x(),
            target_rect.y() - canvas_rect.y(),
            target_rect.width(),
            target_rect.height(),
        )

        self._anim_rect = start_local
        self._is_animating = True
        if self.geometry() != canvas_rect:
            self.setGeometry(canvas_rect)

        self.anim.setStartValue(start_local)
        self.anim.setEndValue(end_local)
        self.anim.start()
        self.update()

    def _on_anim_value_changed(self, value):
        self._anim_rect = QRectF(value)
        self.update()

    def _on_anim_finished(self):
        self._is_animating = False
        if not self._target_screen_rect.isNull() and self.geometry() != self._target_screen_rect:
            self.setGeometry(self._target_screen_rect)
        if self.view_state == self.STATE_EXPANDED:
            self.content.setGeometry(self.rect())
            self.content.show()
        self.update()

    # --- Отрисовка фона, полоски и свёрнутого индикатора ---
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        if self._is_animating and not self._anim_rect.isNull():
            rect = self._anim_rect.adjusted(0.5, 0.5, -0.5, -0.5)
        else:
            rect = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        alpha = int(self.bg_opacity * 255)
        t = self.current_theme

        if self.view_state == self.STATE_BAR:
            vertical = self._collapsed_bar_is_vertical()
            radius = rect.width() / 2.0 if vertical else rect.height() / 2.0
            p.setPen(QPen(QColor(255, 255, 255, 40), 1))
            p.setBrush(QColor(18, 19, 24, max(120, alpha)))
            p.drawRoundedRect(rect, radius, radius)

            progress = self.remaining_seconds / self.total_seconds if self.total_seconds > 0 else 0.0
            inner = rect.adjusted(2, 2, -2, -2)
            if vertical:
                fill_h = inner.height() * max(0.0, min(1.0, progress))
                fill_rect = QRectF(inner.x(), inner.bottom() - fill_h, inner.width(), fill_h)
                grad = QLinearGradient(0, inner.bottom(), 0, inner.top())
            else:
                fill_w = inner.width() * max(0.0, min(1.0, progress))
                fill_rect = QRectF(inner.x(), inner.y(), fill_w, inner.height())
                grad = QLinearGradient(inner.left(), 0, inner.right(), 0)

            fill_size = fill_rect.height() if vertical else fill_rect.width()
            if fill_size > 2:
                if progress > 0.25:
                    grad.setColorAt(0.0, QColor(t["start"]))
                    grad.setColorAt(1.0, QColor(t["end"]))
                else:
                    grad.setColorAt(0.0, QColor(t["warn_start"]))
                    grad.setColorAt(1.0, QColor(t["warn_end"]))
                p.setPen(Qt.NoPen)
                p.setBrush(grad)
                p.drawRoundedRect(fill_rect, min(fill_rect.width(), fill_rect.height()) / 2, min(fill_rect.width(), fill_rect.height()) / 2)
            return

        if self.view_state == self.STATE_DOT:
            radius = 11.0
            p.setPen(QPen(QColor(255, 255, 255, 45), 1))
            p.setBrush(QColor(22, 23, 29, max(130, alpha)))
            p.drawRoundedRect(rect, radius, radius)

            dot_r = 4.5
            cx, cy = rect.center().x(), rect.center().y()
            dot_color = QColor(t["accent"])
            dot_color.setAlpha(230)
            p.setPen(Qt.NoPen)
            p.setBrush(dot_color)
            p.drawEllipse(QRectF(cx - dot_r, cy - dot_r, dot_r * 2, dot_r * 2))
            return

        radius = min(20.0, rect.width() / 2.0, rect.height() / 2.0)
        p.setPen(QPen(QColor(255, 255, 255, 34), 1))
        p.setBrush(QColor(20, 21, 27, alpha))
        p.drawRoundedRect(rect, radius, radius)

        if not self._is_animating:
            grip_pen = QPen(QColor(255, 255, 255, 55), 1.3, Qt.SolidLine, Qt.RoundCap)
            p.setPen(grip_pen)
            w, h = self.width(), self.height()
            # Правый нижний уголок
            p.drawLine(w - 13, h - 6, w - 6, h - 13)
            p.drawLine(w - 9, h - 6, w - 6, h - 9)
            # Левый нижний уголок
            p.drawLine(13, h - 6, 6, h - 13)
            p.drawLine(9, h - 6, 6, h - 9)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "progress_is_vertical") and self.progress_is_vertical and hasattr(self, "progress_bar"):
            self.progress_bar.setGeometry(self._progress_bar_geometry())
        if self.view_state == self.STATE_EXPANDED and not self._is_animating:
            self.content.setGeometry(self.rect())

    # --- Перетаскивание и изменение размера мышкой ---
    def _detect_resize_edge(self, pos: QPoint) -> str | None:
        if self.view_state != self.STATE_EXPANDED:
            return None
        m = self.resize_margin + 4
        on_left = pos.x() <= m
        on_right = pos.x() >= self.width() - m
        on_bottom = pos.y() >= self.height() - m
        if on_left and on_bottom:
            return "bl"
        if on_right and on_bottom:
            return "br"
        if on_left:
            return "l"
        if on_right:
            return "r"
        if on_bottom:
            return "b"
        return None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self._is_editing_text():
                QApplication.focusWidget().clearFocus()

            local_pos = event.position().toPoint()
            edge = self._detect_resize_edge(local_pos)
            if edge:
                self._resize_mode = edge
                self._resize_start_pos = event.globalPosition().toPoint()
                self._resize_start_geom = self.geometry()
            else:
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._resize_mode and self._resize_start_geom:
            delta = event.globalPosition().toPoint() - self._resize_start_pos
            orig = self._resize_start_geom
            new_x, new_y = orig.x(), orig.y()
            new_w, new_h = orig.width(), orig.height()

            if "l" in self._resize_mode:
                new_w = max(self.MIN_WIDTH, min(620, orig.width() - delta.x()))
                new_x = (orig.x() + orig.width()) - new_w
            elif "r" in self._resize_mode:
                new_w = max(self.MIN_WIDTH, min(620, orig.width() + delta.x()))

            if "b" in self._resize_mode:
                new_h = max(self.MIN_HEIGHT, min(720, orig.height() + delta.y()))

            self.setGeometry(new_x, new_y, new_w, new_h)
            self.expanded_size = QSize(new_w, new_h)
            event.accept()
            return

        if self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            self._update_progress_orientation()
            event.accept()
            return

        edge = self._detect_resize_edge(event.position().toPoint())
        if edge == "br":
            self.setCursor(Qt.SizeFDiagCursor)
        elif edge == "bl":
            self.setCursor(Qt.SizeBDiagCursor)
        elif edge in ("l", "r"):
            self.setCursor(Qt.SizeHorCursor)
        elif edge == "b":
            self.setCursor(Qt.SizeVerCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self._drag_pos is not None or self._resize_mode is not None:
                self._drag_pos = None
                self._resize_mode = None
                self._save_config()
            event.accept()
            return
        super().mouseReleaseEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    widget = FocusWidget()
    widget.show()
    sys.exit(app.exec())
