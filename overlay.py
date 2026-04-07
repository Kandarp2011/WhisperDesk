"""
WhisperDesk Overlay - Floating bubble UI
Always on top, never steals focus from active app.
"""

import tkinter as tk
from tkinter import font as tkfont
import math
import time
import threading


class WhisperDeskOverlay:
    def __init__(self, root, toggle_callback):
        self.root = root
        self.toggle_callback = toggle_callback
        self.state = "idle"
        self._anim_angle = 0
        self._anim_running = False
        self._canvas_arc = None

        self._build_window()
        self._build_ui()
        self._start_idle_pulse()

    def _build_window(self):
        """Configure the always-on-top floating window."""
        self.root.title("WhisperDesk")
        self.root.overrideredirect(True)          # No title bar
        self.root.attributes("-topmost", True)    # Always on top
        self.root.attributes("-alpha", 0.93)      # Slight transparency
        self.root.configure(bg="#0a0a0f")
        self.root.resizable(False, False)

        # Position: bottom-right corner
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"260x110+{sw - 280}+{sh - 140}")

        # Allow dragging
        self.root.bind("<ButtonPress-1>", self._drag_start)
        self.root.bind("<B1-Motion>", self._drag_motion)
        self._drag_x = 0
        self._drag_y = 0

    def _build_ui(self):
        """Build the overlay UI components."""
        # Outer frame
        self.frame = tk.Frame(
            self.root,
            bg="#0a0a0f",
            highlightbackground="#1e1e2e",
            highlightthickness=1
        )
        self.frame.pack(fill="both", expand=True, padx=0, pady=0)

        # Top row: mic button + status
        top = tk.Frame(self.frame, bg="#0a0a0f")
        top.pack(fill="x", padx=12, pady=(10, 4))

        # Animated canvas for mic button
        self.canvas = tk.Canvas(
            top, width=44, height=44,
            bg="#0a0a0f", highlightthickness=0
        )
        self.canvas.pack(side="left")
        self._draw_mic_button()

        self.canvas.bind("<Button-1>", lambda e: self.toggle_callback())

        # Status + hotkey label
        right = tk.Frame(top, bg="#0a0a0f")
        right.pack(side="left", padx=(10, 0), fill="y")

        self.status_label = tk.Label(
            right,
            text="READY",
            font=("Courier New", 9, "bold"),
            fg="#4ade80",
            bg="#0a0a0f",
            anchor="w"
        )
        self.status_label.pack(anchor="w")

        self.hotkey_label = tk.Label(
            right,
            text="Alt+Space to dictate",
            font=("Courier New", 7),
            fg="#3d3d5c",
            bg="#0a0a0f",
            anchor="w"
        )
        self.hotkey_label.pack(anchor="w")

        # Close button
        close_btn = tk.Label(
            top,
            text="×",
            font=("Courier New", 14),
            fg="#3d3d5c",
            bg="#0a0a0f",
            cursor="hand2"
        )
        close_btn.pack(side="right", anchor="n")
        close_btn.bind("<Button-1>", lambda e: self.root.destroy())
        close_btn.bind("<Enter>", lambda e: close_btn.config(fg="#ff4444"))
        close_btn.bind("<Leave>", lambda e: close_btn.config(fg="#3d3d5c"))

        # Divider
        div = tk.Frame(self.frame, bg="#1e1e2e", height=1)
        div.pack(fill="x", padx=8)

        # Last text display
        self.text_label = tk.Label(
            self.frame,
            text="Speak anything, anywhere...",
            font=("Courier New", 7),
            fg="#2a2a4a",
            bg="#0a0a0f",
            wraplength=236,
            justify="left",
            anchor="w"
        )
        self.text_label.pack(fill="x", padx=12, pady=(5, 8))

    def _draw_mic_button(self, pulse=0.0):
        """Draw the animated mic button on canvas."""
        self.canvas.delete("all")
        cx, cy = 22, 22
        r = 18

        # Outer glow ring (animated)
        if self.state == "recording":
            glow_r = r + 4 + pulse * 3
            self.canvas.create_oval(
                cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r,
                outline="#ff4444", width=1.5
            )
            bg_color = "#2a0a0a"
            icon_color = "#ff6666"
        elif self.state == "processing" or self.state == "cleaning":
            bg_color = "#0a1a2a"
            icon_color = "#60a5fa"
        elif self.state == "typing":
            bg_color = "#0a1a0a"
            icon_color = "#4ade80"
        else:
            bg_color = "#12121f"
            icon_color = "#4a4a7a"
            if pulse > 0:
                glow_r = r + pulse * 2
                self.canvas.create_oval(
                    cx - glow_r, cy - glow_r, cx + glow_r, cy + glow_r,
                    outline="#2a2a5a", width=1
                )

        # Main circle
        self.canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=bg_color, outline=icon_color, width=1.5
        )

        # Mic icon
        self.canvas.create_rectangle(
            cx - 5, cy - 9, cx + 5, cy + 3,
            fill=icon_color, outline="", width=0
        )
        self.canvas.create_arc(
            cx - 8, cy - 6, cx + 8, cy + 10,
            start=0, extent=-180,
            style="arc", outline=icon_color, width=2
        )
        self.canvas.create_line(cx, cy + 10, cx, cy + 14, fill=icon_color, width=2)
        self.canvas.create_line(cx - 4, cy + 14, cx + 4, cy + 14, fill=icon_color, width=2)

    def _start_idle_pulse(self):
        """Gentle pulse animation in idle state."""
        self._pulse_angle = 0

        def pulse_loop():
            while True:
                self._pulse_angle += 0.08
                pulse = (math.sin(self._pulse_angle) + 1) / 2
                self.root.after(0, lambda p=pulse: self._draw_mic_button(p))
                time.sleep(0.05)

        t = threading.Thread(target=pulse_loop, daemon=True)
        t.start()

    def set_state(self, state):
        """Update overlay state: idle | recording | processing | cleaning | typing"""
        self.state = state
        labels = {
            "idle":       ("READY",      "#4ade80"),
            "recording":  ("● REC",      "#ff4444"),
            "processing": ("PROCESSING", "#60a5fa"),
            "cleaning":   ("POLISHING",  "#f59e0b"),
            "typing":     ("TYPING...",  "#4ade80"),
        }
        text, color = labels.get(state, ("READY", "#4ade80"))
        self.root.after(0, lambda: self.status_label.config(text=text, fg=color))

    def set_last_text(self, text):
        """Show last transcription snippet in overlay."""
        snippet = text[:60] + "..." if len(text) > 60 else text
        self.text_label.config(text=f'"{snippet}"', fg="#4a4a8a")

    def _drag_start(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _drag_motion(self, event):
        x = self.root.winfo_x() + event.x - self._drag_x
        y = self.root.winfo_y() + event.y - self._drag_y
        self.root.geometry(f"+{x}+{y}")
