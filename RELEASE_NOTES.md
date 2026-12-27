# Hand Gesture Control v1.0.0

First public source release of the macOS hand-gesture controller.

Control your cursor, scroll, clicks, drag, zoom, and Spaces with your webcam. A floating terminal-green HUD displays the camera feed with a glowing hand skeleton, scroll-zone guides, scan sweep, and live telemetry.

## What's included

- `main.py` — hand tracking, gesture recognition, and HUD
- `launch.command` — run from source (auto-creates `venv` and installs dependencies)
- `build_app.command` — build a standalone `Hand Scroll Controller.app` on macOS
- `HandGestureControl.spec` — portable PyInstaller spec
- `requirements.txt`, `Info.plist`, `config.json`
- `README.md`, `README.txt`, `CHANGELOG.md`, `LICENSE`

## Requirements

- macOS (Windows keybindings are supported by setting `IS_MAC = False` in `main.py`)
- Python 3.10–3.12 (**3.11 recommended**; MediaPipe 0.10.14 does not support Python 3.13+)
- Webcam
- Camera permission and macOS Accessibility permission (for sending mouse/keyboard events)

## Getting started

```bash
# From the extracted release folder:
./launch.command
```

Or build the standalone app:

```bash
./build_app.command
```

See `README.md` for the full gesture list, HUD controls, and troubleshooting.

## Gestures at a glance

- Index + middle apart → move cursor
- Index + middle close together → scroll (up above center, down below center; farther = faster)
- Thumb + index → left click · Thumb + middle → right click · Thumb + ring → drag
- Fist + wrist swipe left/right → switch Spaces · Fist + swipe down → minimize window
- Both hands pinching (thumb + index) + spread/close → zoom
- `V` toggles HUD · `Q` or `Esc` quits

## Known notes

- `config.json` is reserved for future use; tuning constants (`IS_MAC`, `smoothing`, `sensitivity`, camera index) are set in `main.py`.
- This release contains **source only**; no prebuilt `.app` binary is attached. Run `build_app.command` to produce one locally.

## Checksums

See `SHA256SUMS.txt` in the `release/` folder for the source archive checksums.

---

Full changelog: [CHANGELOG.md](CHANGELOG.md) · License: MIT ([LICENSE](LICENSE))
