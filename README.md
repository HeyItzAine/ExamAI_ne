# ExamAI

A two-machine tool that captures clipboard screenshots, sends them to Google Gemini for analysis, and displays the answer in real time on a second machine over a local network.

**Author:** Aine

---

## How it works

1. **sender.py** — runs on your main machine. It watches the clipboard for new images. When you copy a screenshot, it sends it to Gemini and forwards the answer over the network.
2. **receiver.py** — runs on your second machine. It listens for incoming answers and displays them in a GUI window, numbered by screenshot so you always know which answer belongs to which question.

Multiple Gemini API keys are supported. If one key gets rate-limited, the next one is used automatically.

---

## Setup

### Requirements

```
pip install google-generativeai pillow keyboard
```

> `tkinter` is included with standard Python on Windows. On Linux: `sudo apt install python3-tk`

### 1. Configure sender.py

Open `sender.py` and fill in:

```python
API_KEYS = [
    "YOUR_GEMINI_API_KEY_1",
    "YOUR_GEMINI_API_KEY_2",   # optional extras for rate-limit rotation
]

RECEIVER_IP = "192.168.x.x"   # local IP of the machine running receiver.py
```

Get a free Gemini API key at [aistudio.google.com](https://aistudio.google.com).

### 2. Run receiver first

On the second machine:

```
python receiver.py
```

The window will open and start listening on port `5000`.

### 3. Run sender

On your main machine:

```
python sender.py
```

---

## Usage

1. Copy any screenshot to your clipboard (e.g. `Win + Shift + S` on Windows, then copy).
2. The sender detects it automatically and sends it to Gemini.
3. The answer appears in the receiver window within a few seconds, labelled with its screenshot number.
4. Press **Shift+Esc** on the sender machine to stop.

Multiple screenshots taken back-to-back are all processed in parallel — they won't queue.

---

## Notes

- Both machines must be on the same local network.
- Port `5000` must not be blocked by a firewall on the receiver machine.
- The sender requires administrator/root privileges on some systems for the `keyboard` library to work.
