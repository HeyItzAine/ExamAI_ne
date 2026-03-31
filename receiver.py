# ExamAI — Receiver
# Author: Aine
#
# Listens for incoming results from sender.py and displays them in a
# scrollable GUI window. Each answer is shown with its screenshot number
# so you always know which question it belongs to.
# Concurrent results are handled in separate threads — answers appear as
# soon as they arrive, regardless of order.

import socket
import threading
import json
import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

HOST = "0.0.0.0"   # Listen on all interfaces
PORT = 5000

# ---------------------------------------------------------------------------

def start_receiver():

    def update_gui(data: str):
        try:
            payload   = json.loads(data)
            answer    = payload.get("answer",              "No answer received.")
            validation= payload.get("question_validation", "No validation received.")
            shot_num  = payload.get("screenshot_number",   "?")
        except json.JSONDecodeError:
            answer     = data
            validation = "Raw data (could not parse JSON)."
            shot_num   = "?"

        timestamp = datetime.now().strftime("%H:%M:%S")

        def append():
            results_box.config(state=tk.NORMAL)
            results_box.insert(tk.END, f"\n{'=' * 62}\n",    "sep")
            results_box.insert(tk.END, f"  Screenshot #{shot_num}  |  {timestamp}\n", "header")
            results_box.insert(tk.END, f"{'=' * 62}\n",    "sep")
            results_box.insert(tk.END, "ANSWER:\n",          "lbl_answer")
            results_box.insert(tk.END, f"{answer}\n\n",      "answer")
            results_box.insert(tk.END, "QUESTION SEEN:\n",   "lbl_validation")
            results_box.insert(tk.END, f"{validation}\n",    "validation")
            results_box.see(tk.END)
            results_box.config(state=tk.DISABLED)
            status.config(
                text=f"Last received: Screenshot #{shot_num} at {timestamp}  |  Listening on {HOST}:{PORT}..."
            )

        root.after(0, append)

    def handle_connection(conn):
        with conn:
            chunks = []
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                chunks.append(chunk)
            data = b"".join(chunks).decode("utf-8")
            if data:
                update_gui(data)

    def socket_listener():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((HOST, PORT))
            s.listen()
            print(f"ExamAI receiver listening on {HOST}:{PORT}...")
            while True:
                conn, _ = s.accept()
                threading.Thread(
                    target=handle_connection,
                    args=(conn,),
                    daemon=True
                ).start()

    # -----------------------------------------------------------------------
    # GUI
    # -----------------------------------------------------------------------

    root = tk.Tk()
    root.title("ExamAI — Receiver")
    root.geometry("860x750")
    root.configure(bg="#f0f0f0")

    main = tk.Frame(root, bg="#f0f0f0")
    main.pack(expand=True, fill=tk.BOTH, padx=20, pady=(20, 5))

    # Title row
    title_row = tk.Frame(main, bg="#f0f0f0")
    title_row.pack(fill=tk.X, pady=(0, 6))

    tk.Label(
        title_row, text="ExamAI Answers",
        font=("Segoe UI", 12, "bold"), bg="#f0f0f0", fg="#2c3e50"
    ).pack(side=tk.LEFT)

    tk.Label(
        title_row, text="newest at bottom — each block shows its screenshot number",
        font=("Segoe UI", 9), bg="#f0f0f0", fg="#7f8c8d"
    ).pack(side=tk.LEFT, padx=8, pady=(3, 0))

    def clear():
        results_box.config(state=tk.NORMAL)
        results_box.delete("1.0", tk.END)
        results_box.config(state=tk.DISABLED)
        status.config(text=f"Cleared.  |  Listening on {HOST}:{PORT}...")

    tk.Button(
        title_row, text="Clear", command=clear,
        font=("Segoe UI", 9), padx=8
    ).pack(side=tk.RIGHT)

    # Results box
    results_box = scrolledtext.ScrolledText(
        main, height=38, width=90,
        font=("Segoe UI", 11), wrap=tk.WORD,
        borderwidth=2, relief="groove", state=tk.DISABLED
    )
    results_box.pack(expand=True, fill=tk.BOTH)

    results_box.tag_config("sep",            foreground="#95a5a6")
    results_box.tag_config("header",         font=("Segoe UI", 11, "bold"),
                                             foreground="#2980b9", background="#eaf4fb")
    results_box.tag_config("lbl_answer",     font=("Segoe UI", 10, "bold"), foreground="#27ae60")
    results_box.tag_config("answer",         font=("Segoe UI", 11),         foreground="#1a1a1a")
    results_box.tag_config("lbl_validation", font=("Segoe UI", 10, "bold"), foreground="#c0392b")
    results_box.tag_config("validation",     font=("Segoe UI", 10),         foreground="#555555")

    # Status bar
    status = tk.Label(
        root, text=f"Listening on {HOST}:{PORT}...",
        bd=1, relief=tk.SUNKEN, anchor="w", padx=10
    )
    status.pack(side=tk.BOTTOM, fill=tk.X)

    threading.Thread(target=socket_listener, daemon=True).start()
    root.mainloop()

# ---------------------------------------------------------------------------

if __name__ == "__main__":
    try:
        start_receiver()
    except KeyboardInterrupt:
        print("\nReceiver stopped.")
