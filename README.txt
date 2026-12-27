================================================
  Hand Gesture Control — Mac
  Control your Mac with hand gestures
================================================

WHAT IT DOES
------------
Open the app and hold your hand in front of your
webcam. A floating terminal-green HUD shows the
camera feed with a glowing hand skeleton, scroll
zone guides, scan sweep, and live telemetry.

GESTURES
--------
  Move index finger (index + middle apart)  → move cursor
  Index + middle fingers close together     → scroll up / down
    (hand above center = up, below = down;
     farther from center = faster)
  Pinch thumb + index                       → left click
  Pinch thumb + middle                      → right click
  Pinch thumb + ring                        → drag
  Fist + quick wrist swipe left / right     → switch Spaces
  Fist + quick wrist swipe down             → minimize window
  Pinch thumb + index with BOTH hands,
    then spread / close hands               → zoom in / out
  No hand visible                           → scrolling stops

HUD CONTROLS
------------
  V            → show / hide the HUD
  Q or Esc     → quit
  Drag the HUD → move it

The HUD floats above other windows and works across
all Spaces on macOS.

OPTION A — Quick start (no build)
---------------------------------
Requires Python 3.10–3.12 (3.11 recommended).

1. Install Python 3: https://python.org
2. Double-click:  launch.command
   If macOS says it can't be opened:
   → Right-click → Open → Open
3. First run creates a venv and installs dependencies
   (~1-2 min). Every launch after that is instant.

OPTION B — Build a standalone Mac app
-------------------------------------
1. Make sure Python 3.10–3.12 is installed.
2. Double-click:  build_app.command
   If macOS says it can't be opened:
   → Right-click → Open → Open
3. Wait 3-5 minutes while it builds.
   "Hand Scroll Controller.app" will appear on your
   Desktop. Drag it to your Applications folder.
4. Double-click it any time to launch.

PERMISSIONS (macOS)
-------------------
- Camera: allow access on first launch, or enable in
  System Settings → Privacy & Security → Camera.
- Accessibility: required so the app can send mouse
  and keyboard events. Enable in System Settings →
  Privacy & Security → Accessibility.

TIPS
----
- Use in a well-lit room; keep your full hand visible
- The green skeleton shows what is being tracked
- "Dead zone" (middle area) = no scroll
- Increase `smoothing` or lower `sensitivity` in
  main.py if cursor movement feels jumpy

TROUBLESHOOTING
---------------
Camera not opening?
  → Close Zoom, FaceTime, or other apps using it
  → Check System Settings → Privacy & Security → Camera

Hand not detected?
  → Improve lighting, spread fingers slightly

Mouse / keyboard actions not working?
  → Check System Settings → Privacy & Security → Accessibility

App won't launch after building?
  → Re-run build_app.command with Python 3.10–3.12

See README.md for the full documentation.
License: MIT (see LICENSE)

================================================
