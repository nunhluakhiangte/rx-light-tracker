"""
Battery Alert for Windows
==========================
Plays a sound when your laptop battery is FULL (charged & plugged in) or
LOW (unplugged and below a threshold). A popup appears with the alert;
click anywhere on it (or the Dismiss button) to stop the sound and close it.

Runs quietly in the system tray (if pystray/Pillow are installed) so you can
confirm it's running or quit it. See install.bat to make this start
automatically every time you log in to Windows.
"""

import io
import math
import struct
import threading
import time
import wave

import psutil
import winsound

try:
    import pystray
    from PIL import Image, ImageDraw
    HAS_TRAY = True
except ImportError:
    HAS_TRAY = False

import tkinter as tk

# ---------------------------- Configuration ----------------------------
LOW_THRESHOLD = 20        # % battery -- alert when at/below this while unplugged
FULL_THRESHOLD = 100      # % battery -- alert when at/above this while plugged in
CHECK_INTERVAL = 20       # seconds between battery checks
LOW_REPEAT_SECONDS = 600  # re-remind every 10 min while still critically low
# -------------------------------------------------------------------------

_app_running = threading.Event()
_app_running.set()


def _tone(freq, duration, volume=0.5, sample_rate=44100):
    n = int(sample_rate * duration)
    return [int(volume * 32767 * math.sin(2 * math.pi * freq * t / sample_rate)) for t in range(n)]


def _make_wav(samples, sample_rate=44100):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<%dh" % len(samples), *samples))
    return buf.getvalue()


def _build_sounds():
    # Low battery: urgent low double-beep
    silence = [0] * int(44100 * 0.08)
    low_samples = _tone(440, 0.18) + silence + _tone(440, 0.18)
    # Full battery: pleasant ascending chime
    full_samples = _tone(660, 0.15) + _tone(880, 0.15) + _tone(1108, 0.2)
    return _make_wav(low_samples), _make_wav(full_samples)


LOW_WAV, FULL_WAV = _build_sounds()


def play_loop(wav_bytes):
    winsound.PlaySound(wav_bytes, winsound.SND_MEMORY | winsound.SND_ASYNC | winsound.SND_LOOP)


def stop_sound():
    winsound.PlaySound(None, winsound.SND_PURGE)


def show_alert(title, message, wav_bytes):
    """Show a topmost popup and loop a sound until the user clicks/dismisses it."""
    play_loop(wav_bytes)

    root = tk.Tk()
    root.title(title)
    root.attributes("-topmost", True)
    root.resizable(False, False)

    w, h = 360, 160
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

    def dismiss(event=None):
        stop_sound()
        root.destroy()

    frame = tk.Frame(root, bg="#1e1e1e")
    frame.pack(fill="both", expand=True)
    label = tk.Label(frame, text=message, fg="white", bg="#1e1e1e",
                      font=("Segoe UI", 13), wraplength=320, justify="center")
    label.pack(expand=True, pady=(20, 10))
    btn = tk.Button(frame, text="Dismiss", command=dismiss, font=("Segoe UI", 10),
                     padx=16, pady=6)
    btn.pack(pady=(0, 16))

    # Clicking anywhere on the popup dismisses it, not just the button
    frame.bind("<Button-1>", dismiss)
    label.bind("<Button-1>", dismiss)
    root.bind("<Escape>", dismiss)
    root.protocol("WM_DELETE_WINDOW", dismiss)

    root.mainloop()
    stop_sound()  # safety net in case the window was destroyed another way


def monitor_loop():
    state = "normal"  # normal | low_alerted | full_alerted
    last_low_alert = 0.0

    while _app_running.is_set():
        battery = psutil.sensors_battery()
        if battery is not None:
            percent = battery.percent
            plugged = battery.power_plugged
            now = time.time()

            if not plugged and percent <= LOW_THRESHOLD:
                if state != "low_alerted" or (now - last_low_alert) >= LOW_REPEAT_SECONDS:
                    state = "low_alerted"
                    last_low_alert = now
                    show_alert("Battery Low",
                               f"Battery is at {percent}%.\nPlug in your charger.",
                               LOW_WAV)
            elif plugged and percent >= FULL_THRESHOLD:
                if state != "full_alerted":
                    state = "full_alerted"
                    show_alert("Battery Full",
                               f"Battery is fully charged ({percent}%).\nYou can unplug now.",
                               FULL_WAV)
            else:
                state = "normal"

        time.sleep(CHECK_INTERVAL)


def make_tray_icon():
    image = Image.new("RGB", (64, 64), "black")
    d = ImageDraw.Draw(image)
    d.rectangle((16, 20, 48, 44), outline="white", width=3)
    d.rectangle((46, 28, 50, 36), fill="white")
    d.rectangle((20, 24, 44, 40), fill="lime")

    def on_quit(icon, item):
        _app_running.clear()
        icon.stop()

    def on_status(icon, item):
        battery = psutil.sensors_battery()
        if battery:
            msg = f"{battery.percent}% - {'Plugged in' if battery.power_plugged else 'On battery'}"
        else:
            msg = "Battery info unavailable"
        icon.notify(msg, "Battery Alert")

    menu = pystray.Menu(
        pystray.MenuItem("Battery Alert - running", on_status, default=True),
        pystray.MenuItem("Quit", on_quit),
    )
    return pystray.Icon("battery_alert", image, "Battery Alert", menu)


def main():
    if HAS_TRAY:
        icon = make_tray_icon()
        threading.Thread(target=icon.run, daemon=True).start()

    monitor_loop()  # blocks on the main thread; opens tkinter popups as needed


if __name__ == "__main__":
    main()
