# Hand Gesture Control

Control your Mac's cursor, scroll, clicks, zoom, and window switches with your hand — no mouse required. A floating terminal-green HUD shows the webcam feed with a glowing hand skeleton, scroll-zone guides, scan sweep, and live telemetry.

Built with Python, OpenCV, MediaPipe Hands, and PyAutoGUI.

## Gestures

The **primary hand** drives the controls. If MediaPipe classifies a hand as "Right", that hand is primary; otherwise the hand closest to the right edge of the frame is used.

| Gesture | Action |
| --- | --- |
| Move index finger (index + middle apart) | Move cursor |
| Bring index + middle fingers close together (`SCROLL`) | Scroll — raise hand above center to scroll up, lower below center to scroll down; farther from center = faster |
| Pinch thumb + index (`CLICK`) | Left click |
| Pinch thumb + middle (`RIGHT CLICK`) | Right click |
| Pinch thumb + ring (`DRAG`) | Hold and drag (release by opening the hand) |
| Make a fist, then swipe wrist left / right | Switch macOS Spaces (`Ctrl+Left` / `Ctrl+Right`), or Windows virtual desktops (`Ctrl+Win+Left` / `Ctrl+Right`) |
| Make a fist, then swipe wrist down | Minimize window (`Cmd+M` on macOS, `Win+Down` on Windows) |
| Pinch thumb + index with **both** hands, then move hands apart / together (`ZOOM`) | Zoom in / out (`Cmd+=` / `Cmd+-` on macOS, `Ctrl+=` / `Ctrl+-` on Windows) |
| No hand visible | Scrolling and cursor movement stop |

## HUD controls

| Key / action | Effect |
| --- | --- |
| `V` | Show / hide the HUD window |
| `Q` or `Esc` | Quit |
| Click + drag the HUD | Move the HUD to a different position |

The HUD floats above other windows and joins all Spaces on macOS (via PyObjC `AppKit`; falls back to a topmost window if unavailable).

## Quick start (run from source)

Requires **Python 3.10–3.12** (3.11 recommended — MediaPipe 0.10.14 does not support Python 3.13+).

1. Clone or download this repository and open a terminal in the project folder.
2. Double-click `launch.command` (macOS), or run manually:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

On first run `launch.command` creates `venv/` and installs dependencies automatically.

## Build a standalone macOS app

Double-click `build_app.command` (or run `./build_app.command` in a terminal). It creates an isolated `build_venv/`, installs dependencies plus PyInstaller, bundles `main.py` into `Hand Scroll Controller.app`, adds the camera permission description to `Info.plist`, and copies the app to your Desktop. Drag it to **Applications** to install.

To build directly with the included PyInstaller spec instead:

```bash
python3 -m venv build_venv
source build_venv/bin/activate
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm HandGestureControl.spec
```

## Permissions (macOS)

- **Camera**: allow the app / Terminal when macOS prompts on first launch. If denied, enable it under *System Settings → Privacy & Security → Camera*.
- **Accessibility**: because the app sends keystrokes and mouse events via PyAutoGUI, grant Accessibility access under *System Settings → Privacy & Security → Accessibility* for the app (or Terminal if running from source).

## Configuration

`main.py` contains the tunable constants near the top and in the tracking thread:

- `IS_MAC = True` — set to `False` for Windows keybindings.
- `smoothing = 4.5`, `sensitivity = 1.9` — cursor filtering and speed.
- `cv2.VideoCapture(0)` — change the index if you use an external webcam.
- `config.json` is included for future use; runtime settings are currently read from `main.py`.

## Troubleshooting

- **Camera won't open**: close other apps using the webcam (Zoom, FaceTime, etc.) and check Camera permissions.
- **Hand not detected**: improve lighting, keep your full hand in frame, spread fingers slightly.
- **Gestures too sensitive / jumpy**: increase `smoothing` or lower `sensitivity` in `main.py`; move your hand more slowly.
- **Keystrokes / mouse events ignored**: grant Accessibility permission to the app or Terminal.
- **App won't launch after building**: try running `build_app.command` again with Python 3.10–3.12.

## Project layout

```
main.py                  Application entry point (tracking + HUD)
launch.command           Run from source (auto-installs dependencies)
build_app.command        Build the macOS .app bundle
HandGestureControl.spec  Portable PyInstaller spec
requirements.txt         Python dependencies
Info.plist               Reference bundle metadata (camera usage description)
config.json              Reserved for runtime configuration
README.md / README.txt   Documentation
```

## License

MIT — see [LICENSE](LICENSE).
