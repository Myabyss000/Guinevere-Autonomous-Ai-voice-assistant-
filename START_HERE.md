# 🎯 WHICH FILE TO USE?

## Quick Guide

### Want the WEB INTERFACE? (Recommended)

**WITHOUT voice interruption:**
```
start_guinevere.bat
```
- Opens browser with futuristic UI
- Click buttons, hold SPACEBAR to talk
- Simple and clean

**WITH voice interruption:**
```
start_web_with_interrupt.bat
```
- Same web interface
- PLUS say "stop" to interrupt Guinevere
- Runs 2 extra windows (server + interrupt monitor)

### Want TERMINAL MODE ONLY?

**WITHOUT voice interruption:**
```
python main.py
```
- No browser, just terminal/console
- Press ENTER to record
- Simpler, no web UI

**WITH voice interruption:**
```
start_guinevere_with_interrupt.bat
```
- Terminal mode
- PLUS say "stop" to interrupt
- Runs 2 windows (main + interrupt monitor)

---

## 📊 Comparison Table

| Feature | start_guinevere.bat | start_web_with_interrupt.bat | main.py | start_guinevere_with_interrupt.bat |
|---------|-------------------|---------------------------|---------|----------------------------------|
| **Web UI** | ✅ Yes | ✅ Yes | ❌ No | ❌ No |
| **Voice Interrupt** | ❌ No | ✅ Yes | ❌ No | ✅ Yes |
| **Mode** | Web | Web | Terminal | Terminal |
| **Windows Open** | 1 | 3 | 1 | 2 |
| **Recommended For** | Most users | Power users | Developers | Testing |

---

## 🚀 Recommended Setup

**For regular use:**
→ Use `start_guinevere.bat` (simple, clean web UI)

**If you want to interrupt Guinevere while she talks:**
→ Use `start_web_with_interrupt.bat` (web UI + stop feature)

---

## 📂 All Files Explained

### Batch Files (Windows launchers):
- `start_guinevere.bat` - Web UI (simple)
- `start_web_with_interrupt.bat` - Web UI + interruption
- `start_guinevere_with_interrupt.bat` - Terminal + interruption

### Python Files (Main code):
- `main.py` - Terminal mode entry point
- `voice_agent.py` - Core voice agent
- `web_server.py` - Web server for UI
- `interrupt_monitor.py` - Interrupt detection module
- `automation.py` - Desktop automation
- `memory_manager.py` - Memory/database system

### Web Files:
- `index.html` - Web interface
- `README_WEB.md` - Web UI documentation

### Documentation:
- `README.md` - Main documentation
- `MEMORY_SYSTEM.md` - Memory features
- `INTERRUPT_SYSTEM.md` - Interruption system
- `TESTING_GUIDE.md` - Testing instructions
- `START_HERE.md` - This file!

---

## ❓ FAQs

**Q: Do I need to run multiple bat files?**
A: No! Pick ONE bat file based on what you want.

**Q: What's the difference between web and terminal?**
A: Web has a nice UI in browser. Terminal is just text in console.

**Q: Does interruption work in web mode?**
A: Yes! Use `start_web_with_interrupt.bat`

**Q: Why are there multiple windows?**
A: With interruption enabled:
  - Window 1: Main Guinevere (web server or voice agent)
  - Window 2: Interrupt Monitor (listens for "stop")
  - Window 3: Your control window (this bat file)

**Q: Can I close the extra windows?**
A: No - keep them all open. Close the main control window to stop everything.

---

## 🎮 Quick Start (Copy-Paste)

1. **Start LM Studio** with a model loaded
2. Double-click: `start_guinevere.bat`
3. Wait for browser to open
4. Hold SPACEBAR and talk!

That's it! 🎉

---

**Created**: January 2026  
**Version**: 1.0
