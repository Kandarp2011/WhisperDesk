"""
WhisperDesk - System-wide voice transcription
Press Alt+Space anywhere to start/stop recording.
Transcribed text types directly into the active window.
"""

import threading
import sys
from overlay import WhisperDeskOverlay
from hotkey_manager import HotkeyManager
from transcriber import Transcriber
from typer import TextTyper
from ai_processor import AIProcessor
import tkinter as tk


class WhisperDesk:
    def __init__(self):
        self.recording = False
        self.transcriber = Transcriber()
        self.typer = TextTyper()
        self.ai_processor = AIProcessor()

        # Build GUI
        self.root = tk.Tk()
        self.overlay = WhisperDeskOverlay(self.root, self.on_toggle)

        # Hotkey manager (runs in background thread)
        self.hotkey_mgr = HotkeyManager(trigger_callback=self.on_toggle)

    def on_toggle(self):
        """Called when hotkey or button is pressed."""
        if not self.recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        self.recording = True
        self.overlay.set_state("recording")
        self.transcriber.start()

    def stop_recording(self):
        self.recording = False
        self.overlay.set_state("processing")

        def process():
            # Get raw transcript
            raw_text = self.transcriber.stop()

            if raw_text and raw_text.strip():
                # Clean up filler words + polish
                self.overlay.set_state("cleaning")
                cleaned = self.ai_processor.clean(raw_text)

                # Type into active window
                self.overlay.set_state("typing")
                self.typer.type_text(cleaned)

                # Show last transcript in overlay
                self.root.after(0, lambda: self.overlay.set_last_text(cleaned))

            self.root.after(0, lambda: self.overlay.set_state("idle"))

        threading.Thread(target=process, daemon=True).start()

    def run(self):
        # Start hotkey listener in background
        hotkey_thread = threading.Thread(
            target=self.hotkey_mgr.listen, daemon=True
        )
        hotkey_thread.start()

        print("WhisperDesk running. Press Alt+Space to start/stop recording.")
        self.root.mainloop()


if __name__ == "__main__":
    app = WhisperDesk()
    app.run()
