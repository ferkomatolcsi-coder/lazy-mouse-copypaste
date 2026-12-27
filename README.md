# lazy-mouse-copypaste

Lightweight Linux `evdev` daemon for lazy developers: copy and paste anywhere using only your right mouse button.

- **2x Right Click** → **Paste** (`Shift + Insert`)
- **3x Right Click** → **Copy** (`Ctrl + Insert`)

Works in both GUI apps (browsers, editors) and terminals without sending `SIGINT` (`Ctrl + C`), and automatically reconnects if your wireless mouse sleeps or switches channels.

## Requirements
```bash
sudo apt install python3-evdev
```

## Quick Install
```bash
sudo cp lazy_mouse.py /usr/local/bin/
sudo chmod +x /usr/local/bin/lazy_mouse.py
sudo cp lazy-mouse.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now lazy-mouse.service
```

## Customization
Edit `CLICK_WINDOW`, `PASTE_COMBO`, or `COPY_COMBO` at the top of `lazy_mouse.py` if you prefer different shortcuts.
