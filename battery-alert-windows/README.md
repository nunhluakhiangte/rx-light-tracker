# Battery Alert (Windows)

A tiny background app for Windows laptops that:

- 🔊 Plays a sound when the battery is **Full** (charged & plugged in)
- 🔊 Plays a sound when the battery is **Low** (unplugged and below a threshold)
- 🖱️ Lets you **click the popup to stop the sound and dismiss it**
- 🚀 **Starts automatically** every time you log in to Windows

No paid dependencies and no audio files needed — the alert tones are
synthesized in code. Only [Python](https://python.org) is required.

## Requirements

- Windows 10/11
- [Python 3.9+](https://www.python.org/downloads/) installed with **"Add python.exe to PATH"** checked during setup

## Install

1. Copy this `battery-alert-windows` folder anywhere on your laptop.
2. Double-click **`install.bat`**.
   - It installs the small set of Python packages needed (`psutil`, `pystray`, `Pillow`).
   - It creates a shortcut in your Windows **Startup** folder so the app launches automatically every time you log in.
   - It starts the app immediately (no reboot needed).

That's it — it now runs quietly in the background and in your system tray
(look for a small battery icon near the clock; click the arrow "▲" to show
hidden icons if you don't see it).

## How it works

- Checks your battery every 20 seconds.
- **Low alert**: triggers when unplugged and battery ≤ 20% (repeats every 10
  minutes if you keep ignoring it while still low).
- **Full alert**: triggers once when plugged in and battery reaches 100%.
- Either alert shows a small popup window and loops a sound.
- **Click anywhere on the popup** (or the "Dismiss" button, or press `Esc`)
  to stop the sound and close it.

## Configuration

Open `battery_alert.py` and edit the constants near the top:

```python
LOW_THRESHOLD = 20        # % battery -- alert when at/below this while unplugged
FULL_THRESHOLD = 100      # % battery -- alert when at/above this while plugged in
CHECK_INTERVAL = 20       # seconds between battery checks
LOW_REPEAT_SECONDS = 600  # re-remind every 10 min while still critically low
```

If your laptop's battery health settings cap charging below 100% (common on
many laptops to preserve battery lifespan), lower `FULL_THRESHOLD` to match
(e.g. `95`).

Changes take effect the next time the app starts (right-click the tray icon
→ **Quit**, then run `python battery_alert.py` again, or log out/in).

## Stopping / Uninstalling

- **Quit for now**: right-click the tray icon → **Quit**.
- **Remove auto-start permanently**: double-click **`uninstall.bat`**. This
  removes the Startup shortcut; if the app is currently running, quit it via
  the tray icon too.

## Troubleshooting

- **"pythonw was not found on PATH"** when running `install.bat`: reinstall
  Python from python.org and make sure "Add python.exe to PATH" is checked,
  then run `install.bat` again.
- **No tray icon appears**: the app still works (alerts + sounds), it just
  won't show a tray icon. Run `pip install pystray Pillow` manually and
  restart the app to enable it.
- **No sound**: check Windows isn't muted for the "System sounds" volume mixer entry (the app uses `winsound`, Windows' built-in sound API).
