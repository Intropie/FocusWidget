<div align="center">

# FocusWidget

**Minimalist translucent focus timer & local Markdown notes widget for Windows**

[English](#english) • [Русский](#русский) • [Download Latest Release](https://github.com/Intropie/FocusWidget/releases)

<!-- Раскомментируй блок ниже, когда добавишь скриншоты в папку assets/
<br>
<p align="center">
  <img src="assets/timer.png" width="250" alt="Timer" />
  &nbsp;&nbsp;&nbsp;
  <img src="assets/notes.png" width="250" alt="Notes" />
  &nbsp;&nbsp;&nbsp;
  <img src="assets/settings.png" width="250" alt="Settings" />
</p>
-->

</div>

---

## English

**FocusWidget** is a lightweight, translucent desktop overlay for Windows built with Python and PySide6. It stays out of your way while keeping track of your current task and quick notes in plain Markdown.

### Features

* **Smart Window Morphing** — expands smoothly on hover into a rounded translucent card. When your cursor leaves, it collapses into a slim gradient progress bar (while the timer is running) or a compact indicator (when paused).
* **Pin Mode** — click the pin icon in the top corner to keep the window expanded whenever you want to see the exact countdown.
* **Tactile Time Input** — adjust duration effortlessly by scrolling the mouse wheel over the digits (hold `Shift` for 15-second steps), dragging the numbers up/down, sliding the bar, or picking quick presets (`5m`, `15m`, `25m`, `45m`, `60m`).
* **Local Markdown Notes** — built-in notes tab that auto-saves everything to a human-readable `notes/notes.md` file with creation timestamps, auto-expanding text cards, and up/down priority reordering.
* **Customization & Settings** — adjust background opacity in real time, switch between 5 gradient themes (*Indigo*, *Sunset*, *Emerald*, *Neon*, *Monochrome*), toggle *Always on Top*, enable *Start with Windows*, and open the notes folder in one click.
* **System Tray & HiDPI Ready** — crisp vector SVG icons tailored for 4K displays, tray icon with quick *Show / Hide / Exit* controls, plus full drag-and-resize support with state persistence (`config.json`).

### Quick Start (Portable `.exe`)

1. Download `FocusWidget.exe` from the [Releases](https://github.com/Intropie/FocusWidget/releases) page.
2. Place it in any folder (e.g., `C:\Tools\FocusWidget\`) and run it.
3. `config.json` and `notes/notes.md` will be created automatically next to the executable.

### Run from Source

```bash
git clone [https://github.com/Intropie/FocusWidget.git](https://github.com/Intropie/FocusWidget.git)
cd FocusWidget
pip install -r requirements.txt
python focus_widget.py