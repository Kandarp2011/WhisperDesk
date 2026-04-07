"""
AIProcessor - cleans transcribed text and optionally summarises.
Uses local LLM via NVIDIA NIM free API (Qwen2.5).
Falls back to rule-based cleaning if API unavailable.
"""

import re
import os

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


# ── Config ────────────────────────────────────────────────────────────────────
# Set your NVIDIA NIM API key in env: NVIDIA_API_KEY=your_key
# Get a free key at: https://build.nvidia.com
NVIDIA_API_KEY = os.environ.get("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL = "qwen/qwen2.5-72b-instruct"  # Free on NVIDIA NIM

CLEAN_SYSTEM_PROMPT = """You are a transcription polisher. Your job:
1. Remove filler words: um, uh, like, you know, so, basically, literally, right
2. Fix backtracking: "meet Tuesday — wait, Wednesday" → "meet Wednesday"
3. Fix grammar and punctuation
4. Keep the meaning EXACTLY the same — do NOT add, remove, or reword ideas
5. Return ONLY the cleaned text. No explanation. No quotes."""

SUMMARISE_SYSTEM_PROMPT = """You are a summariser. Given a transcription, produce:
- A 1-sentence TL;DR
- 3-5 bullet point key points
Return in this exact format:
SUMMARY: <one sentence>
• <point>
• <point>
• <point>"""


class AIProcessor:
    def __init__(self):
        self.api_available = bool(NVIDIA_API_KEY) and REQUESTS_AVAILABLE

        if not self.api_available:
            print("[WhisperDesk] No NVIDIA_API_KEY found. Using rule-based cleaning.")
            print("[WhisperDesk] Set env var NVIDIA_API_KEY for AI-powered polishing.")

    def clean(self, text):
        """Remove filler words and polish the transcription."""
        if not text.strip():
            return text

        if self.api_available:
            result = self._call_llm(CLEAN_SYSTEM_PROMPT, text)
            if result:
                return result

        # Fallback: rule-based filler removal
        return self._rule_based_clean(text)

    def summarise(self, text):
        """Generate a summary of the transcription."""
        if not text.strip() or len(text.split()) < 30:
            return None

        if self.api_available:
            result = self._call_llm(SUMMARISE_SYSTEM_PROMPT, text)
            return result

        return None

    def _call_llm(self, system_prompt, user_text):
        """Call NVIDIA NIM API."""
        try:
            response = requests.post(
                NVIDIA_BASE_URL,
                headers={
                    "Authorization": f"Bearer {NVIDIA_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": MODEL,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_text}
                    ],
                    "max_tokens": 1024,
                    "temperature": 0.1
                },
                timeout=15
            )
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print(f"[WhisperDesk] LLM call failed: {e}")
            return None

    def _rule_based_clean(self, text):
        """Fast regex-based filler word removal."""
        fillers = [
            r'\bum+\b', r'\buh+\b', r'\bumm+\b', r'\bahh?\b',
            r'\blike\b(?=\s+\w)',       # "like" used as filler (before words)
            r'\byou know\b',
            r'\bbasically\b',
            r'\bliterally\b',
            r'\bactually\b',
            r'\bso\b(?=\s+I\b)',        # "so I" → "I"
            r'\bright\?\s*',
            r'\bokay so\b',
        ]

        result = text
        for pattern in fillers:
            result = re.sub(pattern, '', result, flags=re.IGNORECASE)

        # Fix multiple spaces
        result = re.sub(r' +', ' ', result)
        # Fix space before punctuation
        result = re.sub(r' ([.,!?])', r'\1', result)
        # Capitalize first letter
        result = result.strip()
        if result:
            result = result[0].upper() + result[1:]

        return result
