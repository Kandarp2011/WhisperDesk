"""
TextTyper - types text into the currently active/focused window.
No copy-paste. No focus switching. Just types directly.
"""

import time

try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False


class TextTyper:
    def __init__(self, method="clipboard"):
        """
        method options:
          'clipboard' - pastes via Ctrl+V (fastest, handles unicode perfectly)
          'keyboard'  - types char by char (slower but works in more apps)
        """
        self.method = method

    def type_text(self, text):
        """Type text into the currently active window."""
        if not text or not text.strip():
            return

        # Small delay to let overlay processing state show
        time.sleep(0.15)

        if self.method == "clipboard" and CLIPBOARD_AVAILABLE and KEYBOARD_AVAILABLE:
            self._type_via_clipboard(text)
        elif KEYBOARD_AVAILABLE:
            self._type_via_keyboard(text)
        else:
            print(f"[WhisperDesk] Would type: {text}")
            print("[WhisperDesk] Install 'keyboard' and 'pyperclip': pip install keyboard pyperclip")

    def _type_via_clipboard(self, text):
        """
        Fastest method: save text to clipboard, then paste with Ctrl+V.
        Preserves unicode, emojis, special characters.
        Restores previous clipboard content after pasting.
        """
        # Save current clipboard
        try:
            previous = pyperclip.paste()
        except Exception:
            previous = ""

        # Set new text and paste
        pyperclip.copy(text)
        time.sleep(0.05)
        keyboard.send("ctrl+v")
        time.sleep(0.1)

        # Restore previous clipboard
        try:
            pyperclip.copy(previous)
        except Exception:
            pass

        print(f"[WhisperDesk] Typed via clipboard: {text[:50]}...")

    def _type_via_keyboard(self, text):
        """
        Fallback: simulate keystrokes.
        Slower but doesn't touch clipboard.
        """
        keyboard.write(text, delay=0.01)
        print(f"[WhisperDesk] Typed via keyboard: {text[:50]}...")
