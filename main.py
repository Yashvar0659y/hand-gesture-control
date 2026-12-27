import cv2
import mediapipe as mp
import pyautogui
import math
import time
import threading
import tkinter as tk
from PIL import Image, ImageTk

# Set OS Mode (True for macOS, False for Windows)
IS_MAC = True

# PyAutoGUI setup
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

screen_width, screen_height = pyautogui.size()

# Shared Global variables
current_frame = None
is_running = True
show_popup = True

# Tracking & Cursor tuning
smoothing = 4.5   
sensitivity = 1.9

# Terminal-green palette (BGR)
TERM_PRIMARY = (80, 255, 90)
TERM_BRIGHT = (170, 255, 180)
TERM_DIM = (25, 95, 40)
TERM_FAINT = (10, 45, 20)
TERM_AMBER = (0, 190, 255)
TERM_RED = (40, 50, 220)
BLACK = (0, 0, 0)

def draw_text_with_outline(frame, text, position, font_scale=0.75, color=TERM_PRIMARY, thickness=1):
    """Draws phosphor-style text with a dark outline for readability."""
    x, y = position
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, text, (x, y), font, font_scale, BLACK, thickness + 2, cv2.LINE_AA)
    cv2.putText(frame, text, (x, y), font, font_scale, color, thickness, cv2.LINE_AA)

def draw_terminal_background(frame):
    """Adds subtle scanlines and a grid while keeping the camera feed visible."""
    h, w, _ = frame.shape
    for y in range(0, h, 4):
        cv2.line(frame, (0, y), (w, y), TERM_FAINT, 1)
    for x in range(0, w, 40):
        cv2.line(frame, (x, 0), (x, h), TERM_FAINT, 1)

def draw_zone_guides(frame):
    """Shows the scroll region boundaries without covering the camera feed."""
    h, w, _ = frame.shape
    mid = h // 2

    cv2.line(frame, (0, mid), (w, mid), TERM_DIM, 1)

    for y in (int(h * 0.34), int(h * 0.66)):
        for x in range(0, w, 16):
            cv2.line(frame, (x, y), (x + 8, y), TERM_FAINT, 1)

    draw_text_with_outline(frame, "SCROLL UP", (8, int(h * 0.22)), 0.55, TERM_PRIMARY, 1)
    draw_text_with_outline(frame, "DEAD ZONE", (8, mid - 4), 0.55, TERM_DIM, 1)
    draw_text_with_outline(frame, "SCROLL DOWN", (8, int(h * 0.86)), 0.55, TERM_PRIMARY, 1)

def draw_scan_sweep(frame, curr_time):
    """Bright scanning line with a short fade trail."""
    h, w, _ = frame.shape
    y = int((curr_time % 4.0) / 4.0 * h)
    for offset, color, thickness in ((8, TERM_FAINT, 1), (4, TERM_DIM, 1), (0, TERM_PRIMARY, 2)):
        sy = y - offset
        if 0 <= sy < h:
            cv2.line(frame, (0, sy), (w, sy), color, thickness)

def draw_hud_chrome(frame, curr_time, hand_count, fps):
    """Sci-fi frame: corner brackets, side ticks, header, and telemetry."""
    h, w, _ = frame.shape
    left, right, top, bottom = 10, w - 10, 10, h - 10
    arm = 24

    draw_scan_sweep(frame, curr_time)

    for x1, y1, x2, y2 in (
        (left, top, left + arm, top),
        (left, top, left, top + arm),
        (right - arm, top, right, top),
        (right, top, right, top + arm),
        (left, bottom - arm, left, bottom),
        (left, bottom, left + arm, bottom),
        (right - arm, bottom, right, bottom),
        (right, bottom - arm, right, bottom),
    ):
        cv2.line(frame, (x1, y1), (x2, y2), TERM_PRIMARY, 2)

    for i, y in enumerate(range(top + 46, bottom - 46, 24)):
        length = 9 if i % 2 == 0 else 5
        cv2.line(frame, (left, y), (left + length, y), TERM_DIM, 1)
        cv2.line(frame, (right - length, y), (right, y), TERM_DIM, 1)

    draw_text_with_outline(
        frame,
        "SYS: ONLINE // GESTURE TERMINAL",
        (16, 30),
        font_scale=0.75,
        color=TERM_PRIMARY,
        thickness=2
    )
    cv2.line(frame, (10, 40), (w - 10, 40), TERM_DIM, 1)

    if int(curr_time * 3) % 2 == 0:
        cv2.circle(frame, (w - 24, 22), 4, TERM_PRIMARY, -1)

    cv2.line(frame, (10, h - 40), (w - 10, h - 40), TERM_DIM, 1)
    telemetry = f"HANDS:{hand_count:02d}  FPS:{fps:04.1f}  {time.strftime('%H:%M:%S')}"
    draw_text_with_outline(frame, telemetry, (14, h - 14), 0.5, TERM_BRIGHT, 1)
    if int(curr_time * 2) % 2 == 0:
        cv2.circle(frame, (w - 24, h - 22), 4, TERM_PRIMARY, -1)

def hand_status(landmarks, is_primary, num_hands, w, h):
    """Returns a short status string for the current hand pose."""
    def pt(idx):
        return (int(landmarks[idx].x * w), int(landmarks[idx].y * h))

    thumb, index, middle, ring = pt(4), pt(8), pt(12), pt(16)
    dist_left = math.hypot(index[0] - thumb[0], index[1] - thumb[1])
    dist_right = math.hypot(middle[0] - thumb[0], middle[1] - thumb[1])
    dist_drag = math.hypot(ring[0] - thumb[0], ring[1] - thumb[1])
    fingers_dist = math.hypot(index[0] - middle[0], index[1] - middle[1])

    if not is_primary:
        return "ZOOM" if num_hands == 2 and dist_left < 35 else "AUX"

    is_fist = (
        landmarks[8].y > landmarks[6].y and
        landmarks[12].y > landmarks[10].y and
        landmarks[16].y > landmarks[14].y and
        landmarks[20].y > landmarks[18].y
    )

    if is_fist:
        return "FIST"
    if num_hands == 2 and dist_left < 35:
        return "ZOOM"
    if fingers_dist < 25 and num_hands == 1:
        return "SCROLL"
    if dist_drag < 30:
        return "DRAG"
    if dist_left < 28:
        return "CLICK"
    if dist_right < 28:
        return "RIGHT CLICK"
    return "CURSOR"

def draw_hybrid_interface(frame, hand_landmarks, hand_name, is_primary, num_hands):
    """Draws a clean terminal-style hand skeleton and status label."""
    h, w, _ = frame.shape
    pts = [(int(lm.x * w), int(lm.y * h)) for lm in hand_landmarks.landmark]
    color = TERM_PRIMARY if is_primary else TERM_DIM
    dot_color = TERM_BRIGHT if is_primary else TERM_DIM

    for start, end in mp_hands.HAND_CONNECTIONS:
        cv2.line(frame, pts[start], pts[end], TERM_FAINT, 4, cv2.LINE_AA)
        cv2.line(frame, pts[start], pts[end], color, 1, cv2.LINE_AA)

    pulse = 1 + int(2 * (0.5 + 0.5 * math.sin(time.time() * 6)))
    for idx in [4, 8, 12, 16, 20]:
        cv2.circle(frame, pts[idx], 6, TERM_FAINT, -1, cv2.LINE_AA)
        cv2.circle(frame, pts[idx], 3, dot_color, -1, cv2.LINE_AA)
        if is_primary:
            cv2.circle(frame, pts[idx], 6 + pulse, TERM_DIM, 1, cv2.LINE_AA)

    status = hand_status(hand_landmarks.landmark, is_primary, num_hands, w, h)
    label = f"{hand_name}: {status}"
    label_x = max(6, min(w - 150, pts[9][0] - 45))
    label_y = max(18, min(h - 8, pts[9][1] + 32))
    draw_text_with_outline(frame, label, (label_x, label_y), 0.6, dot_color, 1)

def tracking_thread():
    global current_frame, is_running

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        print("Error: Could not open camera.")
        is_running = False
        return

    prev_x, prev_y = 0, 0
    last_click_time = 0
    click_cooldown = 0.25

    is_dragging = False
    drag_buffer = 0

    prev_zoom_distance = None
    last_zoom_time = 0
    zoom_cooldown = 0.15

    swipe_start_x = None
    swipe_start_y = None
    swipe_start_time = 0
    swipe_cooldown = 0.6
    last_swipe_trigger = 0

    fps = 0.0
    fps_frames = 0
    fps_start = time.time()

    while is_running and cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        curr_time = time.time()

        fps_frames += 1
        if curr_time - fps_start >= 0.5:
            fps = fps_frames / (curr_time - fps_start)
            fps_frames = 0
            fps_start = curr_time

        frame[:, :, 2] = cv2.add(frame[:, :, 2], 15)

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        num_hands = len(results.multi_hand_landmarks) if results.multi_hand_landmarks else 0

        draw_terminal_background(frame)
        draw_zone_guides(frame)
        draw_hud_chrome(frame, curr_time, num_hands, fps)

        if results.multi_hand_landmarks:
            primary_idx = -1
            if results.multi_handedness:
                for idx, hand_class in enumerate(results.multi_handedness):
                    if hand_class.classification[0].label == "Right":
                        primary_idx = idx
                        break

            if primary_idx == -1:
                max_x = -1.0
                for idx, h_landmarks in enumerate(results.multi_hand_landmarks):
                    wrist_x_val = h_landmarks.landmark[0].x
                    if wrist_x_val > max_x:
                        max_x = wrist_x_val
                        primary_idx = idx

            for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
                draw_hybrid_interface(
                    frame,
                    hand_landmarks,
                    f"H{i+1}",
                    i == primary_idx,
                    num_hands
                )

            if num_hands == 2:
                hand1 = results.multi_hand_landmarks[0]
                hand2 = results.multi_hand_landmarks[1]

                h1_index = (int(hand1.landmark[8].x * w), int(hand1.landmark[8].y * h))
                h1_thumb = (int(hand1.landmark[4].x * w), int(hand1.landmark[4].y * h))
                h2_index = (int(hand2.landmark[8].x * w), int(hand2.landmark[8].y * h))
                h2_thumb = (int(hand2.landmark[4].x * w), int(hand2.landmark[4].y * h))

                p1_dist = math.hypot(h1_index[0] - h1_thumb[0], h1_index[1] - h1_thumb[1])
                p2_dist = math.hypot(h2_index[0] - h2_thumb[0], h2_index[1] - h2_thumb[1])

                if p1_dist < 35 and p2_dist < 35:
                    cv2.line(frame, h1_index, h2_index, TERM_DIM, 4)
                    cv2.line(frame, h1_index, h2_index, TERM_BRIGHT, 1)
                    cv2.circle(frame, h1_index, 8, TERM_PRIMARY, -1)
                    cv2.circle(frame, h2_index, 8, TERM_PRIMARY, -1)

                    curr_zoom_dist = math.hypot(h1_index[0] - h2_index[0], h1_index[1] - h2_index[1])

                    if prev_zoom_distance is not None and (curr_time - last_zoom_time) > zoom_cooldown:
                        diff = curr_zoom_dist - prev_zoom_distance
                        if diff > 20:
                            pyautogui.hotkey('command' if IS_MAC else 'ctrl', '=')
                            last_zoom_time = curr_time
                            prev_zoom_distance = curr_zoom_dist
                        elif diff < -20:
                            pyautogui.hotkey('command' if IS_MAC else 'ctrl', '-')
                            last_zoom_time = curr_time
                            prev_zoom_distance = curr_zoom_dist
                    else:
                        if prev_zoom_distance is None:
                            prev_zoom_distance = curr_zoom_dist
                else:
                    prev_zoom_distance = None

            primary_hand = results.multi_hand_landmarks[primary_idx]
            landmarks = primary_hand.landmark

            is_fist = (
                landmarks[8].y > landmarks[6].y and
                landmarks[12].y > landmarks[10].y and
                landmarks[16].y > landmarks[14].y and
                landmarks[20].y > landmarks[18].y
            )

            wrist_x = landmarks[0].x * screen_width
            wrist_y = landmarks[0].y * screen_height

            if is_fist:
                draw_text_with_outline(
                    frame,
                    "FIST: SWIPE ARMED",
                    (25, 68),
                    font_scale=0.7,
                    color=TERM_AMBER,
                    thickness=1
                )

                if swipe_start_x is None:
                    swipe_start_x = wrist_x
                    swipe_start_y = wrist_y
                    swipe_start_time = curr_time
                else:
                    dt = curr_time - swipe_start_time
                    dx = wrist_x - swipe_start_x
                    dy = wrist_y - swipe_start_y

                    if dt > 0.4:
                        swipe_start_x = wrist_x
                        swipe_start_y = wrist_y
                        swipe_start_time = curr_time

                    if dt <= 0.4 and (curr_time - last_swipe_trigger) > swipe_cooldown:
                        if abs(dx) > 180 and abs(dx) > abs(dy):
                            if dx > 0:
                                draw_text_with_outline(frame, "SWIPE >> NEXT SPACE", (25, 88), 0.7, TERM_BRIGHT, 1)
                                if IS_MAC:
                                    pyautogui.hotkey('ctrl', 'right')
                                else:
                                    pyautogui.hotkey('ctrl', 'win', 'right')
                            else:
                                draw_text_with_outline(frame, "PREV SPACE << SWIPE", (25, 88), 0.7, TERM_BRIGHT, 1)
                                if IS_MAC:
                                    pyautogui.hotkey('ctrl', 'left')
                                else:
                                    pyautogui.hotkey('ctrl', 'win', 'left')

                            last_swipe_trigger = curr_time
                            swipe_start_x = None

                        elif dy > 150 and abs(dy) > abs(dx):
                            draw_text_with_outline(frame, "MINIMIZE WINDOW", (25, 88), 0.7, TERM_RED, 1)
                            if IS_MAC:
                                pyautogui.hotkey('command', 'm')
                            else:
                                pyautogui.hotkey('win', 'down')

                            last_swipe_trigger = curr_time
                            swipe_start_x = None
            else:
                swipe_start_x = None
                swipe_start_y = None

            if not is_fist:
                thumb = landmarks[4]
                index = landmarks[8]
                middle = landmarks[12]
                ring = landmarks[16]

                raw_x = index.x * screen_width
                raw_y = index.y * screen_height
                target_x = screen_width / 2 + (raw_x - screen_width / 2) * sensitivity
                target_y = screen_height / 2 + (raw_y - screen_height / 2) * sensitivity

                curr_x = prev_x + (target_x - prev_x) / smoothing
                curr_y = prev_y + (target_y - prev_y) / smoothing

                thumb_pt = (int(thumb.x * w), int(thumb.y * h))
                index_pt = (int(index.x * w), int(index.y * h))
                middle_pt = (int(middle.x * w), int(middle.y * h))
                ring_pt = (int(ring.x * w), int(ring.y * h))

                dist_left = math.hypot(index_pt[0] - thumb_pt[0], index_pt[1] - thumb_pt[1])
                dist_right = math.hypot(middle_pt[0] - thumb_pt[0], middle_pt[1] - thumb_pt[1])
                dist_drag = math.hypot(ring_pt[0] - thumb_pt[0], ring_pt[1] - thumb_pt[1])

                fingers_dist = math.hypot(index_pt[0] - middle_pt[0], index_pt[1] - middle_pt[1])

                if fingers_dist < 25 and num_hands == 1:
                    scroll_speed = int((index_pt[1] - h / 2) / 15)
                    pyautogui.scroll(-scroll_speed)
                    cv2.line(frame, index_pt, middle_pt, TERM_BRIGHT, 3)
                else:
                    pyautogui.moveTo(curr_x, curr_y)

                    if dist_drag < 30:
                        cv2.line(frame, ring_pt, thumb_pt, TERM_PRIMARY, 3)
                        drag_buffer = 5
                        if not is_dragging:
                            pyautogui.mouseDown(button='left')
                            is_dragging = True
                    else:
                        if is_dragging:
                            if drag_buffer > 0:
                                drag_buffer -= 1
                            else:
                                pyautogui.mouseUp(button='left')
                                is_dragging = False

                    if dist_left < 28:
                        cv2.circle(frame, index_pt, 14, TERM_BRIGHT, -1)
                        if (curr_time - last_click_time) > click_cooldown and not is_dragging:
                            pyautogui.click()
                            last_click_time = curr_time

                    if dist_right < 28:
                        cv2.circle(frame, middle_pt, 14, TERM_AMBER, -1)
                        if (curr_time - last_click_time) > click_cooldown and not is_dragging:
                            pyautogui.rightClick()
                            last_click_time = curr_time

                prev_x, prev_y = curr_x, curr_y

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(frame_rgb, (320, 240))
        current_frame = resized

    cap.release()

root = tk.Tk()
root.title("Gesture Terminal HUD")
root.geometry(f"320x240+{screen_width - 340}+40")
root.resizable(False, False)
root.overrideredirect(True)

try:
    from AppKit import NSApp, NSWindowCollectionBehaviorCanJoinAllSpaces, NSFloatingWindowLevel
    root.update()
    ns_win = NSApp.windows()[-1]
    ns_win.setLevel_(NSFloatingWindowLevel)
    ns_win.setCollectionBehavior_(NSWindowCollectionBehaviorCanJoinAllSpaces)
except Exception:
    root.attributes('-topmost', True)

lbl_video = tk.Label(root, bg="black")
lbl_video.pack(fill="both", expand=True)

offset_x = 0
offset_y = 0

def start_move(event):
    global offset_x, offset_y
    offset_x = event.x
    offset_y = event.y

def do_move(event):
    x = root.winfo_x() + (event.x - offset_x)
    y = root.winfo_y() + (event.y - offset_y)
    root.geometry(f"+{x}+{y}")

lbl_video.bind("<Button-1>", start_move)
lbl_video.bind("<B1-Motion>", do_move)

t = threading.Thread(target=tracking_thread, daemon=True)
t.start()

def update_gui():
    global current_frame, is_running, show_popup
    if not is_running:
        root.destroy()
        return

    if show_popup:
        root.deiconify()
        if current_frame is not None:
            img = Image.fromarray(current_frame)
            imgtk = ImageTk.PhotoImage(image=img)
            lbl_video.imgtk = imgtk
            lbl_video.configure(image=imgtk)
    else:
        root.withdraw()

    root.after(20, update_gui)

def handle_key(event):
    global is_running, show_popup
    key = event.char.lower() if event.char else ""
    if key == 'v':
        show_popup = not show_popup
    elif key == 'q' or event.keysym == 'Escape':
        is_running = False
        root.destroy()

root.bind('<Key>', handle_key)

update_gui()
root.mainloop()
