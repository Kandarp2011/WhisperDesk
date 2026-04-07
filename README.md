# 🎙️ WhisperDesk

> **Free. Local. Private. Types directly into any app.**  
> The open-source alternative to WisprFlow — with AI summarisation built in.

WisprFlow costs **$15/month** and sends your voice to the cloud.  
WhisperDesk is **free forever**, runs entirely on your machine, and types directly into any active window — Gmail, VS Code, WhatsApp, Notepad, anything.

---

## ✨ Features

| Feature | WhisperDesk | WisprFlow |
|---|---|---|
| 💰 Price | **Free** | $15/month |
| 🔒 Privacy | **100% local** | Cloud only |
| 📡 Internet required | **No** | Yes |
| 🤖 AI text cleanup | ✅ | ✅ |
| 📝 AI summarisation | ✅ | ❌ |
| ⌨️ Types into any app | ✅ | ✅ |
| 🌍 Open source | ✅ | ❌ |

---

## 🚀 How It Works

1. Press **`Alt+Space`** from **anywhere** — browser, editor, chat app, anything
2. A floating bubble appears — speak naturally
3. Press **`Alt+Space`** again to stop
4. WhisperDesk transcribes your speech, removes filler words, and **types the polished text directly into your active window**

No switching apps. No copy-paste. It just types where your cursor is.

---

## ⚡ Quick Start

```bash
# 1. Clone
git clone https://github.com/yourusername/whisperdesk
cd whisperdesk

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Add your NVIDIA NIM key for AI-powered polishing
# Get a free key at: https://build.nvidia.com
set NVIDIA_API_KEY=your_key_here   # Windows
export NVIDIA_API_KEY=your_key_here  # Linux/Mac

# 4. Run
python main.py
```

> **Note:** On Windows, run as Administrator for global hotkey support.  
> On Linux: `sudo python main.py` or configure udev rules.

---

## 🧠 AI Features

### Filler Word Removal
"Um, so I was thinking like, you know, we should uh meet on Tuesday"  
→ **"I was thinking we should meet on Tuesday."**

### Smart Cleanup (with NVIDIA NIM key)
Powered by **Qwen2.5 72B** (free via NVIDIA NIM). Handles:
- Backtracking correction ("meet Tuesday — wait, Wednesday" → "meet Wednesday")
- Grammar and punctuation
- Context-aware formatting

### Summarisation
Long recordings get auto-summarised into bullet points. Saved in session history.

---

## 🔧 Configuration

| Setting | Default | Description |
|---|---|---|
| Hotkey | `Alt+Space` | Change in `hotkey_manager.py` |
| Whisper model | `base` | `tiny` (fastest) → `medium` (most accurate) |
| AI cleaning | Rule-based | Set `NVIDIA_API_KEY` for LLM-powered |
| Typing method | Clipboard | Fastest; preserves unicode |

### Model Size Guide (CPU)
| Model | Speed | Accuracy | RAM |
|---|---|---|---|
| `tiny` | ⚡⚡⚡ | Good | ~150MB |
| `base` | ⚡⚡ | **Great** ← recommended | ~300MB |
| `small` | ⚡ | Excellent | ~500MB |
| `medium` | 🐢 | Best | ~1.5GB |

---

## 📁 Project Structure

```
whisperdesk/
├── main.py           # Entry point + orchestration
├── overlay.py        # Floating bubble UI (always-on-top)
├── transcriber.py    # faster-whisper audio capture + transcription
├── hotkey_manager.py # Global Alt+Space hotkey listener
├── typer.py          # Types text into active window
├── ai_processor.py   # Filler removal + AI cleanup + summarisation
├── session_store.py  # SQLite session history
└── requirements.txt
```

---

## 🔒 Privacy

- **No audio ever leaves your machine** (unless you opt into NVIDIA NIM for AI cleanup)
- **No account required**
- **No telemetry**
- All session history stored locally in `sessions.db`

---

## 🛣️ Roadmap

- [ ] System audio capture (transcribe YouTube/meetings)
- [ ] Speaker diarization ("Speaker 1:", "Speaker 2:")  
- [ ] Custom dictionary (teach it your name, jargon)
- [ ] Export to Obsidian / Notion
- [ ] Tray icon mode
- [ ] Whisper mode (works when whispering softly)
- [ ] Windows installer (.exe)

---

## 📄 License

MIT — free to use, modify, distribute.

---

*Built as a free, privacy-first alternative to WisprFlow.*  
*Star ⭐ if this saved you $15/month.*
