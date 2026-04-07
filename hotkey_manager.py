"""
HotkeyManager - listens for Alt+Space globally, even when app is not focused.
Works system-wide on Windows, Linux, macOS.
"""

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False


class HotkeyManager:
    def __init__(self, trigger_callback, hotkey="alt+space"):
        self.trigger_callback = trigger_callback
        self.hotkey = hotkey
        self._active = False

    def listen(self):
        """Start listening for the global hotkey. Blocking call — run in thread."""
        if not KEYBOARD_AVAILABLE:
            print("[WhisperDesk] 'keyboard' library not installed. Run: pip install keyboard")
            print("[WhisperDesk] You can still use the on-screen button.")
            return

        print(f"[WhisperDesk] Global hotkey registered: {self.hotkey}")

        keyboard.add_hotkey(
            self.hotkey,
            self._on_hotkey_pressed,
            suppress=True  # Prevent Alt+Space from doing anything else
        )
        keyboard.wait()  # Block until keyboard.unhook_all() is called

    def _on_hotkey_pressed(self):
        """Called when hotkey fires."""
        self.trigger_callback()

    def stop(self):
        if KEYBOARD_AVAILABLE:
            keyboard.unhook_all()
