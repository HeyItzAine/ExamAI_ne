# ExamAI

A two-machine tool that captures clipboard screenshots, sends them to Google Gemini for analysis, and displays the AI-generated answer in real time on a second machine over a local network.

**Author:** Aine

---

## What it does

You take a screenshot of any question, copy it to your clipboard, and within seconds the answer appears on a separate machine's screen — fully analyzed by Gemini AI, with the correct answer and a brief explanation.

---

## Use Cases

- **Practice and self-study** — Screenshot textbook questions or practice exam PDFs and get instant AI explanations to check your understanding.
- **Tutoring assistance** — Use alongside a tutor session to quickly get a second opinion on questions you're struggling with.
- **Accessibility** — Helps users who need an alternative way to process written questions (e.g. those with reading difficulties who benefit from rephrased or explained content).
- **Study group tool** — One person runs the sender on their screen-sharing machine; answers appear on a separate display for the group to review together.
- **Remote review sessions** — Quiz yourself using past papers while a study partner monitors answers on their own machine across the same network.
- **Language learners** — Screenshot questions written in a language you're learning and get clear, structured explanations to build comprehension.

---

## When to use it

| Situation | Works well? |
|---|---|
| Practicing with past papers solo | Yes |
| Study group going through question banks | Yes |
| Self-checking answers after attempting a question | Yes |
| Reviewing visual/diagram-based questions | Yes |
| Multiple-choice and written questions | Yes |
| Both machines on the same Wi-Fi / LAN | Yes |
| Machines on different networks (no VPN) | No |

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

## Answer format

Each answer block in the receiver window shows:

- **Screenshot number** and timestamp
- **ANSWER** — the correct option (for multiple choice) or a direct answer, with a concise explanation
- **QUESTION SEEN** — a brief description of the question type and the visual elements Gemini used to reach the answer

---

## Notes

- Both machines must be on the same local network.
- Port `5000` must not be blocked by a firewall on the receiver machine.
- The sender requires administrator/root privileges on some systems for the `keyboard` library to work.
- Gemini 2.5 Flash is used by default — fast and capable for most question types including diagrams, graphs, and text.
