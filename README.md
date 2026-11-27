<div align="center">

<img src="assets/logo.png" width="76" alt="FocusWidget Logo" />

# FocusWidget

Minimalist focus timer & local Markdown notes widget for Windows.

[English](#english) • [Русский](#русский) • [Releases](https://github.com/Intropie/FocusWidget/releases)

<br>

| Timer (RU) | Timer (EN) |
| :---: | :---: |
| <img src="assets/timer.png" width="280" alt="Timer RU" /> | <img src="assets/timerEN.png" width="280" alt="Timer EN" /> |

| Notes (`.md`) | Settings |
| :---: | :---: |
| <img src="assets/notes.png" width="280" alt="Notes" /> | <img src="assets/settings.png" width="280" alt="Settings" /> |

<br>

<img src="assets/bar.png" width="320" alt="Collapsed Bar" />

</div>

---

## English

A compact desktop overlay for Windows combining a countdown timer and local Markdown notes.

### Features

* **Auto-collapse:** expands on hover; collapses into a progress bar while running or a compact dot when paused.
* **Pin mode:** locks the window open.
* **Time controls:** mouse wheel (`Shift` for 15s step), vertical drag on digits, slider, and presets (`5m`, `15m`, `25m`, `45m`, `60m`).
* **Local notes:** auto-saved to `notes/notes.md` with timestamps and up/down priority reordering.
* **Settings:** opacity, 5 gradient themes, EN/RU language, always on top, Windows autostart, system tray.

### Portable `.exe`

Download `FocusWidget.exe` from [Releases](https://github.com/Intropie/FocusWidget/releases) and run. `config.json` and `notes/notes.md` are created next to the file.

### Run from source

```bash
git clone [https://github.com/Intropie/FocusWidget.git](https://github.com/Intropie/FocusWidget.git)
cd FocusWidget
pip install -r requirements.txt
python focus_widget.py
```

### Build `.exe`

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --icon=logo.ico --add-data "logo.ico;." --name FocusWidget focus_widget.py
```

---

## Русский

Компактный десктопный виджет для Windows: таймер обратного отсчёта и локальные заметки в Markdown.

### Возможности

* **Автосворачивание:** раскрывается по наведению; сворачивается в полосу прогресса при работе или в компактный индикатор на паузе.
* **Закрепление:** фиксирует окно в развёрнутом виде.
* **Управление временем:** колесо мыши (`Shift` — шаг 15 сек), перетягивание цифр вверх/вниз, слайдер и пресеты (`5м`, `15м`, `25м`, `45м`, `60м`).
* **Локальные заметки:** автосохранение в `notes/notes.md`, дата создания и сортировка приоритета (вверх/вниз).
* **Настройки:** прозрачность, 5 цветовых тем, язык RU/EN, поверх всех окон, автозагрузка Windows, системный трей.

### Портативный `.exe`

Скачай `FocusWidget.exe` в разделе [Releases](https://github.com/Intropie/FocusWidget/releases) и запусти. `config.json` и `notes/notes.md` создадутся рядом с файлом.

### Запуск из кода

```bash
git clone [https://github.com/Intropie/FocusWidget.git](https://github.com/Intropie/FocusWidget.git)
cd FocusWidget
pip install -r requirements.txt
python focus_widget.py
```

### Сборка `.exe`

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --icon=logo.ico --add-data "logo.ico;." --name FocusWidget focus_widget.py
```
