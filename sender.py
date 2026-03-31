# ExamAI — Sender
# Author: Aine
#
# Monitors the clipboard for new screenshots, sends each one to Gemini for
# analysis, and forwards the result to the receiver over a local network socket.
# Multiple API keys are supported — if one is rate-limited the next is used
# automatically.

import time
import socket
import keyboard
import threading
import json
import hashlib
import google.generativeai as genai
from PIL import ImageGrab, Image

# ---------------------------------------------------------------------------
# Configuration — fill these in before running
# ---------------------------------------------------------------------------

API_KEYS = [
    "YOUR_GEMINI_API_KEY_1",
    # "YOUR_GEMINI_API_KEY_2",
    # "YOUR_GEMINI_API_KEY_3",
]

RECEIVER_IP   = "RECEIVER_IP_HERE"   # IP address of the machine running receiver.py
RECEIVER_PORT = 5000

# ---------------------------------------------------------------------------
# API key rotation
# ---------------------------------------------------------------------------

_key_index = 0
_key_lock  = threading.Lock()

def _get_model():
    """Returns a Gemini model configured with the current active API key."""
    with _key_lock:
        genai.configure(api_key=API_KEYS[_key_index])
        return genai.GenerativeModel("gemini-2.5-flash")

def _rotate_key(failed_index):
    """Advances to the next key if the failed key is still the active one."""
    global _key_index
    with _key_lock:
        if _key_index == failed_index:
            _key_index = (_key_index + 1) % len(API_KEYS)
            print(f"[KEY ROTATED] Now using key #{_key_index + 1} of {len(API_KEYS)}")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

screenshot_counter = 0
counter_lock       = threading.Lock()

def _image_hash(img):
    return hashlib.md5(img.tobytes()).hexdigest()

def _send(data: str):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((RECEIVER_IP, RECEIVER_PORT))
            s.sendall(data.encode("utf-8"))
    except Exception as e:
        print(f"[SEND ERROR] {e}")

# ---------------------------------------------------------------------------
# Core: process one screenshot and send the result
# ---------------------------------------------------------------------------

PROMPT = (
    "You are given a screenshot containing a question. "
    "Analyze it carefully and respond ONLY with a JSON object with exactly two keys:\n"
    "1. \"answer\": The correct answer. If it is multiple-choice, state the correct option letter "
    "(e.g. 'C') followed by a concise explanation of why it is correct.\n"
    "2. \"question_validation\": A brief description of the question type and the key visual "
    "elements you used to reach your answer.\n"
    "Be accurate and concise."
)

def process_and_send(img, shot_number):
    print(f"[#{shot_number}] Processing...")

    payload = None
    for attempt in range(len(API_KEYS)):
        with _key_lock:
            current_index = _key_index
        try:
            model    = _get_model()
            response = model.generate_content(
                [PROMPT, img],
                generation_config={"response_mime_type": "application/json"}
            )
            try:
                payload = json.loads(response.text)
            except json.JSONDecodeError:
                payload = {
                    "answer":              response.text,
                    "question_validation": "Raw response (JSON parse failed)"
                }
            break  # success

        except Exception as e:
            err = str(e).lower()
            if any(kw in err for kw in ("quota", "rate", "429", "resource exhausted", "limit")):
                print(f"[#{shot_number}] Key #{current_index + 1} rate-limited. Rotating...")
                _rotate_key(current_index)
            else:
                payload = {
                    "answer":              f"Gemini error: {e}",
                    "question_validation": "Non-rate-limit error; not retrying."
                }
                break

    if payload is None:
        payload = {
            "answer":              "All API keys are currently rate-limited. Try again shortly.",
            "question_validation": f"Exhausted all {len(API_KEYS)} key(s)."
        }

    payload["screenshot_number"] = shot_number
    print(f"[#{shot_number}] Sending to {RECEIVER_IP}:{RECEIVER_PORT}...")
    _send(json.dumps(payload))
    print(f"[#{shot_number}] Done.")

# ---------------------------------------------------------------------------
# Main loop — clipboard monitor
# ---------------------------------------------------------------------------

def start_sender():
    global screenshot_counter
    print(f"ExamAI sender started with {len(API_KEYS)} key(s). Press Shift+Esc to exit.")
    last_hash = None

    while not keyboard.is_pressed("shift+esc"):
        try:
            img = ImageGrab.grabclipboard()
            if isinstance(img, Image.Image):
                h = _image_hash(img)
                if h != last_hash:
                    last_hash = h
                    with counter_lock:
                        screenshot_counter += 1
                        shot_number = screenshot_counter
                    print(f"New image detected — spawning thread for screenshot #{shot_number}...")
                    threading.Thread(
                        target=process_and_send,
                        args=(img.copy(), shot_number),
                        daemon=True
                    ).start()
            time.sleep(0.5)
        except Exception as e:
            print(f"[LOOP ERROR] {e}")
            time.sleep(1)

    print("Exiting.")

# ---------------------------------------------------------------------------

if __name__ == "__main__":
    missing = [k for k in API_KEYS if k.startswith("YOUR_GEMINI")]
    if len(missing) == len(API_KEYS):
        print("ERROR: No API keys configured. Edit API_KEYS in sender.py before running.")
    elif RECEIVER_IP == "RECEIVER_IP_HERE":
        print("ERROR: Set RECEIVER_IP to the IP address of the machine running receiver.py.")
    else:
        start_sender()
