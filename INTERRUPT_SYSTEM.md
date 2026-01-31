# Voice Interruption System

## Overview
The interrupt monitor is a separate module that runs alongside Guinevere to enable voice-controlled interruption while she's speaking.

## How It Works

**Two Processes:**
1. **Main Voice Agent** (`voice_agent.py`) - Handles commands and responses
2. **Interrupt Monitor** (`interrupt_monitor.py`) - Listens for stop commands

**Communication:**
- Interrupt monitor continuously listens for stop words
- When detected, creates a signal file: `guinevere_stop_signal.txt`
- Main agent checks for this file every 0.1 seconds while speaking
- If found, stops speech immediately and deletes the file

## Usage

### Option 1: With Voice Interruption (Recommended)
```batch
start_guinevere_with_interrupt.bat
```
This starts both the interrupt monitor and main agent.

**Features:**
- Say "stop", "quiet", or "silence" to interrupt Guinevere
- Works while she's speaking
- ~1-2 second detection latency

### Option 2: Without Interruption (Simpler)
```batch
start_guinevere.bat
```
or
```bash
python main.py
```
Standard mode without interrupt detection.

## Stop Commands
The interrupt monitor detects these phrases:
- **"stop"**
- **"quiet"**
- **"silence"**
- **"shut up"**
- **"be quiet"**
- **"stop talking"**

## Requirements
- Same as main Guinevere (no additional packages)
- Uses Whisper for fast transcription
- Minimal CPU usage (~5-10% on most systems)

## Architecture

```
┌─────────────────────────┐
│  Main Voice Agent       │
│  (voice_agent.py)       │
│                         │
│  - Records commands     │
│  - Gets LLM responses   │
│  - Speaks responses     │
│  - Checks signal file   │
└───────────┬─────────────┘
            │
            │ Signal File
            │ (guinevere_stop_signal.txt)
            │
┌───────────▼─────────────┐
│  Interrupt Monitor      │
│  (interrupt_monitor.py) │
│                         │
│  - Always listening     │
│  - Detects stop words   │
│  - Creates signal file  │
└─────────────────────────┘
```

## Benefits of Separate Module

✅ **Clean Code**: Main agent stays simple
✅ **Optional**: Can run with or without interruption
✅ **No Conflicts**: Separate audio streams
✅ **Easy Debug**: Each component isolated
✅ **Performance**: Interrupt detection doesn't slow main agent

## Troubleshooting

**Interrupt not working:**
- Check if interrupt monitor window is still open
- Verify signal file is being created (check project folder)
- Speak louder or closer to microphone
- Try different stop word ("stop" vs "quiet")

**High CPU usage:**
- Normal during detection (~5-10%)
- Reduce if needed by editing chunk_limit in interrupt_monitor.py

**Multiple detections:**
- Brief cooldown (0.5s) after each detection
- Prevents multiple stops from one command

## Customization

Edit `interrupt_monitor.py` to customize:
- Stop words (line 65-70)
- Detection sensitivity (chunk_limit on line 146)
- Whisper model size (default: "base", can use "tiny" for faster)

## Performance

- **Detection Latency**: ~1-2 seconds
- **CPU Usage**: 5-10% (base model)
- **Memory**: ~500MB (shared with main agent)
- **Works while speaking**: Yes

---

**Created for Guinevere AI Assistant v1.0**
