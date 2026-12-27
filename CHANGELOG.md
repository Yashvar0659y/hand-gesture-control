# Changelog

All notable changes to this project are documented here. Versions follow [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-27

### Added
- Hand tracking via MediaPipe Hands with a terminal-green floating HUD (hand skeleton, scroll-zone guides, scan sweep, FPS/hand telemetry).
- Gesture controls for cursor movement, scrolling, left/right click, click-and-drag, fist swipes ( Spaces / minimize ), and two-hand pinch zoom.
- Draggable HUD with `V` to toggle visibility and `Q` / `Esc` to quit.
- `launch.command` for one-click run from source and `build_app.command` for building a standalone macOS `.app`.
- Portable PyInstaller spec (`HandGestureControl.spec`) with bundled bundle metadata.
- Documentation (`README.md`, `README.txt`), MIT `LICENSE`, and release notes.

### Notes
- Requires Python 3.10–3.12 (3.11 recommended).
- `config.json` is reserved for future configuration; runtime tuning lives in `main.py`.
- Camera and macOS Accessibility permissions are required.
