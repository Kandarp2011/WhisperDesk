"""
Transcriber - captures mic audio and transcribes with faster-whisper.
Uses a queue-based approach for low-latency streaming.
"""

import numpy as np
import queue
import threading
import time

try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False

try:
    from faster_whisper import WhisperModel
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False


SAMPLE_RATE = 16000
CHUNK_DURATION = 0.5  # seconds per audio chunk
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_DURATION)


class Transcriber:
    def __init__(self, model_size="base"):
        """
        model_size options: tiny, base, small, medium
        'base' is the sweet spot for CPU — fast and accurate.
        """
        self.model_size = model_size
        self.model = None
        self._audio_queue = queue.Queue()
        self._recording = False
        self._audio_buffer = []
        self._stream = None

        # Load model in background so startup is instant
        threading.Thread(target=self._load_model, daemon=True).start()

    def _load_model(self):
        """Load Whisper model (runs once at startup)."""
        if not WHISPER_AVAILABLE:
            print("[WhisperDesk] faster-whisper not installed. Run: pip install faster-whisper")
            return
        print(f"[WhisperDesk] Loading Whisper '{self.model_size}' model...")
        self.model = WhisperModel(
            self.model_size,
            device="cpu",
            compute_type="int8"  # int8 is much faster on CPU
        )
        print("[WhisperDesk] Model loaded. Ready.")

    def start(self):
        """Start recording from microphone."""
        if not SOUNDDEVICE_AVAILABLE:
            print("[WhisperDesk] sounddevice not installed. Run: pip install sounddevice")
            return

        self._audio_buffer = []
        self._recording = True

        def audio_callback(indata, frames, time_info, status):
            if self._recording:
                self._audio_buffer.append(indata.copy())

        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=CHUNK_SAMPLES,
            callback=audio_callback
        )
        self._stream.start()
        print("[WhisperDesk] Recording started.")

    def stop(self):
        """Stop recording and return transcribed text."""
        self._recording = False

        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        if not self._audio_buffer:
            return ""

        if not WHISPER_AVAILABLE or self.model is None:
            return "[Whisper model not loaded. Install faster-whisper]"

        # Combine all audio chunks
        audio_data = np.concatenate(self._audio_buffer, axis=0).flatten()

        # Transcribe
        print("[WhisperDesk] Transcribing...")
        segments, info = self.model.transcribe(
            audio_data,
            language=None,           # Auto-detect language
            vad_filter=True,         # Remove silence automatically
            vad_parameters={
                "min_silence_duration_ms": 300
            }
        )

        text = " ".join(seg.text.strip() for seg in segments)
        print(f"[WhisperDesk] Raw transcript: {text}")
        return text.strip()
