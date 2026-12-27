#!/usr/bin/env python3
"""
Lazy Mouse Copy-Paste (Linux / evdev)
- 2x Right Click -> Paste (Shift + Insert)
- 3x Right Click -> Copy  (Ctrl + Insert)
Works across GUI apps and terminals, with auto-reconnect for wireless mice.
"""
import time
import selectors
import evdev
from evdev import ecodes, UInput

# --- Configuration ---
CLICK_WINDOW = 0.38  # seconds between clicks
PASTE_COMBO = (ecodes.KEY_LEFTSHIFT, ecodes.KEY_INSERT)
COPY_COMBO  = (ecodes.KEY_LEFTCTRL,  ecodes.KEY_INSERT)
# ---------------------

def get_mouse_devices():
    devices = []
    for path in evdev.list_devices():
        try:
            dev = evdev.InputDevice(path)
            caps = dev.capabilities()
            if ecodes.EV_KEY in caps and ecodes.BTN_RIGHT in caps[ecodes.EV_KEY]:
                devices.append(dev)
        except Exception:
            pass
    return devices

def send_combo(ui, mod_key, key):
    time.sleep(0.05)
    # Close context menu (ESC)
    ui.write(ecodes.EV_KEY, ecodes.KEY_ESC, 1)
    ui.write(ecodes.EV_KEY, ecodes.KEY_ESC, 0)
    ui.syn()
    time.sleep(0.05)
    # Send key combination
    ui.write(ecodes.EV_KEY, mod_key, 1)
    ui.write(ecodes.EV_KEY, key, 1)
    ui.syn()
    ui.write(ecodes.EV_KEY, key, 0)
    ui.write(ecodes.EV_KEY, mod_key, 0)
    ui.syn()

def main():
    capabilities = {
        ecodes.EV_KEY: [
            ecodes.KEY_ESC,
            PASTE_COMBO[0], PASTE_COMBO[1],
            COPY_COMBO[0],  COPY_COMBO[1],
        ]
    }
    ui = UInput(capabilities, name="lazy-mouse-copypaste-kbd")

    try:
        while True:
            selector = selectors.DefaultSelector()
            devices = get_mouse_devices()
            if not devices:
                time.sleep(2)
                continue

            for dev in devices:
                selector.register(dev, selectors.EVENT_READ)

            click_count = 0
            last_click = 0.0

            try:
                while True:
                    timeout = max(0.0, CLICK_WINDOW - (time.monotonic() - last_click)) if click_count > 0 else 5.0
                    events = selector.select(timeout=timeout)

                    if not events:
                        if click_count == 2:
                            send_combo(ui, *PASTE_COMBO)
                        elif click_count >= 3:
                            send_combo(ui, *COPY_COMBO)
                        click_count = 0
                        continue

                    for key, _ in events:
                        dev = key.fileobj
                        for event in dev.read():
                            if event.type == ecodes.EV_KEY and event.code == ecodes.BTN_RIGHT and event.value == 1:
                                now = time.monotonic()
                                if click_count > 0 and (now - last_click <= CLICK_WINDOW):
                                    click_count += 1
                                else:
                                    click_count = 1
                                last_click = now
            except OSError:
                time.sleep(2)
            finally:
                for dev in devices:
                    try:
                        selector.unregister(dev)
                        dev.close()
                    except Exception:
                        pass
                selector.close()
    finally:
        ui.close()

if __name__ == "__main__":
    main()
