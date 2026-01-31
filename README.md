# Guinevere - Local AI Voice Assistant 🎙️

> **A completely free, offline AI assistant that runs on YOUR computer. No internet required after setup. No subscriptions. Your data never leaves your PC.**

Talk to your computer like you would to Siri or Alexa, but everything stays 100% private and local!

## 🎯 What Can It Do?

**Talk to your PC naturally:**
- "Open YouTube" → Opens YouTube in your browser
- "Open Spotify" → Launches Spotify
- "Create a note saying buy milk" → Saves to a text file
- "What is Python?" → Answers your question (all offline!)

**Perfect for:**
- People who want privacy (no data sent to cloud)
- Students learning AI and automation
- Anyone wanting a free alternative to Alexa/Siri
- Tech enthusiasts building local AI projects

## 💻 What You Need (Minimum Requirements)

**Don't worry if you don't understand these terms - we'll explain everything!**

| Component | Minimum | Recommended | What is it? |
|-----------|---------|-------------|-------------|
| **GPU** | NVIDIA GPU with 4GB VRAM | RTX 3050 or better | Graphics card (makes AI faster) |
| **RAM** | 12 GB | 16 GB | Computer memory |
| **CPU** | Any modern processor | Ryzen 5 / Intel i5 or better | Computer brain |
| **Storage** | 10 GB free | 20 GB free | Hard drive space |
| **OS** | Windows 10/11 | Windows 11 | Your Windows version |

**Don't have an NVIDIA GPU?** The AI will run slower on CPU, but still work!

## 🔒 Privacy First

```
Your Voice → Your Computer → Response
     ↓
   NOTHING goes to the internet (after setup)
   NOTHING is saved by anyone else
   100% PRIVATE
```

**Internet needed ONLY for:**
- Initial downloads (Python packages, AI models)
- Updates (optional)

**After setup:** 100% offline. No accounts. No sign-ups. No tracking. No costs.

---

---

## 🚀 Installation Guide (Step-by-Step for Beginners)

**Time needed:** 30-45 minutes (mostly download time)

### Step 1: Install Python (The Programming Language)

**What is Python?** It's the language Guinevere is written in. Think of it like Microsoft Word needs to be installed to open .doc files.

1. Go to: https://www.python.org/downloads/
2. Click the big yellow **"Download Python"** button
3. Run the installer
4. ⚠️ **IMPORTANT:** Check the box that says **"Add Python to PATH"** at the bottom!
5. Click "Install Now"
6. Wait for it to finish
7. Click "Close"

**How to check it worked:**
- Open PowerShell (search for "PowerShell" in Windows)
- Type: `python --version`
- You should see something like: `Python 3.12.0`

---

### Step 2: Check GPU Support (Optional - For NVIDIA GPU Users)

**What is GPU acceleration?** It makes AI run 5-10x faster using your graphics card.

**⚠️ You can skip this entire step!** PyTorch (installed later) includes everything needed for GPU support. No separate CUDA installation required!

**To check if you have an NVIDIA GPU:**

1. Open PowerShell
2. Type: `nvidia-smi`
3. If you see GPU info → You have NVIDIA GPU ✅
4. If you see an error → No NVIDIA GPU (will use CPU)

**That's it!** The PyTorch installation in Step 6 will automatically enable GPU support if you have an NVIDIA card.

**Note:** If you want to install CUDA Toolkit separately (advanced users only):
- Download from: https://developer.nvidia.com/cuda-11-8-0-download-archive
- Not required - PyTorch bundles CUDA runtime already!

---

### Step 3: Install LM Studio (The AI Brain)

**What is LM Studio?** It's a free app that runs AI models on your computer. Think of it like a local ChatGPT that runs offline.

#### 3.1 Download and Install LM Studio

1. Go to: https://lmstudio.ai/
2. Click **"Download for Windows"**
3. Run the installer (LMStudio-Setup.exe)
4. Follow the installation wizard
5. Open LM Studio

#### 3.2 Download an AI Model

**What is a model?** It's the AI's "brain" - the downloaded data it uses to think and respond.

**In LM Studio:**

1. Click the **Search icon** (🔍) on the left side
2. In the search box, type: **`phi-3-mini`**
3. Look for: **`Phi-3-mini-4k-instruct-Q4_K_M`**
   - Size: ~2.3 GB (good for 4GB VRAM GPUs)
   - If you have more VRAM (8GB+), you can download Q5 version
4. Click the **Download** button
5. Wait for download (~5-15 minutes depending on internet)

**Other good models to try:**
- **TinyLlama-1.1B** (~600MB) - Faster but less smart, good for older PCs
- **Llama-3.2-3B** (~2GB) - Great balance
- **Phi-3.5-mini** (~2.3GB) - Newer version, slightly better

#### 3.3 Load the Model

1. Click the **Chat icon** (💬) on the left
2. At the top, click **"Select a model to load"**
3. Find your downloaded Phi-3-mini model
4. Click **"Load"**
5. Wait for "Model loaded" message

#### 3.4 Start the Server

1. Click the **Developer icon** (⚙️) at the bottom left
2. Click the big **"Start Server"** button
3. You should see: **"Server running on http://localhost:1234"**
4. ✅ **Keep LM Studio open and running!**

**Tip:** You can minimize LM Studio, but don't close it while using Guinevere.

---

### Step 4: Download Guinevere

**What are we doing?** Getting the Guinevere code onto your computer.

#### Option A: Using Git (Recommended if you know it)
```powershell
git clone https://github.com/YOUR_USERNAME/guinevere.git
cd guinevere
```

#### Option B: Direct Download (Easier for beginners)
1. Go to the GitHub page
2. Click the green **"Code"** button
3. Click **"Download ZIP"**
4. Extract the ZIP file to a folder (like `Documents\guinevere`)
5. Remember where you put it!

---

### Step 5: Set Up Guinevere

**What is a virtual environment?** Think of it like a separate folder for Guinevere's dependencies so they don't mess with other Python programs.

1. **Open PowerShell** (search "PowerShell" in Windows start menu)

2. **Navigate to Guinevere folder** (replace path with yours):
   ```powershell
   cd "C:\Users\YourName\Documents\guinevere"
   ```

3. **Create virtual environment:**
   ```powershell
   python -m venv venv
   ```
   *(Takes 30 seconds, creates a "venv" folder)*

4. **Activate it:**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

**Got an error?** Run this first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try step 4 again.

**Success?** Your prompt should now start with `(venv)` like:
```
(venv) PS C:\Users\YourName\Documents\guinevere>
```

---

### Step 6: Install Required Packages

**What are we doing?** Installing all the helper libraries Guinevere needs.

**Make sure `(venv)` is showing in your PowerShell!**

1. **Upgrade pip** (the package installer):
   ```powershell
   python -m pip install --upgrade pip
   ```

2. **Install PyTorch FIRST** (AI framework - this is BIG):
   
   **If you have NVIDIA GPU:**
   ```powershell
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```
   
   **If you DON'T have NVIDIA GPU (CPU only):**
   ```powershell
   pip install torch torchvision torchaudio
   ```
   
   ⏱️ **This downloads ~2.8 GB (GPU) or ~200 MB (CPU) and takes 5-15 minutes**
   
   **⚠️ IMPORTANT:** PyTorch must be installed BEFORE other packages!

3. **Install other dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
   ⏱️ Takes 2-5 minutes

4. **Install PyAudio** (for microphone):
   ```powershell
   pip install pipwin
   pipwin install pyaudio
   ```

**If PyAudio fails:** Download manually from https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio

---

### Step 7: Create Configuration File

**What is this?** A settings file where you can customize Guinevere.

```powershell
# Copy the example config
copy .env.example .env
```

**Want to customize?** Open the file:
```powershell
notepad .env
---

## 🎉 Using Guinevere

### First Time? Try Text Mode

**Text mode lets you type commands instead of speaking** - great for testing!

**Before you start:**
1. Make sure **LM Studio is open** with server running
2. PowerShell should show `(venv)` in the prompt
3. You're in the guinevere folder

**Start Guinevere:**
```powershell
python main.py
```

**Try these commands:**

```
You: Open YouTube
Guinevere: Opening YouTube for you
[Action: Opened youtube in Chrome]

You: Create a note saying buy groceries tomorrow
Guinevere: I've saved that note
[Action: Note saved and opened in Notepad]

You: Open Spotify
Guinevere: Opening Spotify for you
[Action: Opened Spotify]

You: What is Python?
Guinevere: Python is a high-level programming language...

You: quit
Guinevere: Goodbye!
```

Type **`quit`**
Checking LM Studio...
✓ LM Studio is running
  Available models:
    - phi-3-mini-4k-instruct-q4

Checking microphone...
✓ Found 1 input device(s)
  Default: Microphone (Realtek Audio)

✅ Ready to run Guinevere!
```

**Got errors?** See the Troubleshooting section below.

---

## 🎯 Using Guinevere

### Text Mode (Recommended for first try)

```powershell
# Make sure LM Studio server is running!
python main.py
```

**Try these commands:**
```
You: Open YouTube
Guinevere: Opening YouTube for you
[Action: Opened youtube in Chrome]

You: Create a note saying buy groceries tomorrow
Guinevere: I've saved that note
[Action: Note saved and opened in Notepad]

You: Open Spotify
Guinevere: Opening Spotify for you
[Action: Opened Spotify]

You: What is Python?
Guinevere: Python is a high-level programming language...
```

Type `quit` to exit.

### Voice Mode (Full experience)

**Prerequisites:**
- Microphone connected and working
- LM Studio running with server started

```powershell
python voice_agent.py
```

**How it works:**
1. Wait for "🎤 Listening..."
2. Speak your command (5-second window)
3. Wait for "🔄 Processing..."
4. Guinevere responds and executes action
5. Say "goodbye" to exit

---

## 📋 Supported Commands

### Websites (Opens in Chrome)
- "Open YouTube"
- "Open Google"
- "Open GitHub"
- "Open Gmail"
- "Open Reddit"
- "Open Twitter"

### Applications
- "Open Notepad"
- "Open Spotify"
- "Open Chrome"

### Notes (Saves to `Documents/guinevere_notes.txt`)
- "Create a note saying [your note]"
- "Save note [your note]"
- "Open notes" (opens the notes file)

### General Chat
- "What is [topic]?"
- "Tell me about [topic]"
- "How do I [question]?"

---

## ⚙️ Configuration

Edit `.env` file to customize:

```bash
# LM Studio settings (default: localhost:1234)
LM_STUDIO_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=local-model

# Whisper model size (tiny, base, small, medium)
# Larger = better accuracy but slower
WHISPER_MODEL=base

# Where to save notes
NOTES_FILE=C:\Users\Arghya\Documents\guinevere_notes.txt
```

---

## 🔧 Troubleshooting

### "Cannot connect to LM Studio"
**Fix:**
1. Open LM Studio
2. Make sure model is loaded (Chat tab)
3. Developer tab → Click "Start Server"
4. Check green indicator: "Server running"

### "CUDA out of memory" or "GPU out of VRAM"
**Fix:**
```powershell
# Option 1: Use smaller LM Studio model
# In LM Studio, download TinyLlama (600MB) instead of Phi-3

# Option 2: Reduce Whisper accuracy (uses RAM not VRAM, but helps overall)
notepad .env
# Change: WHISPER_MODEL=tiny

# Option 3: Close other GPU-using programs
# Check GPU usage: nvidia-smi
```

### "Microphone not working"
**Fix:**
1. Windows Settings → Privacy → Microphone
2. Enable "Allow apps to access microphone"
3. Test: `python -c "import sounddevice; print(sounddevice.query_devices())"`

### "Chrome not found"
**Fix:** Install Google Chrome, or the code will use your default browser

### "PyAudio installation failed"
**Fix:**
```powershell
pip install pipwin
---

## 🔄 Daily Usage (Quick Start)

**Every time you want to use Guinevere:**

1. **Open LM Studio**
   - Model should load automatically
   - Go to Developer tab → Click "Start Server" if not running

2. **Open PowerShell** in guinevere folder:
   ```powershell
   cd "C:\path\to\your\guinevere"
   .\venv\Scripts\Activate.ps1
   python main.py
   ```

3. **Use Guinevere!**

4. **Done?** Type `quit`

**Pro tip:** Create a shortcut:
1. Right-click desktop → New → Shortcut
2. Target: `powershell.exe -NoExit -Command "cd C:\path\to\guinevere; .\venv\Scripts\Activate.ps1; python main.py"`
3. Name it "Guinevere"
4. Double-click to start!
| Phi-3-mini (LM Studio) | ~2.3 GB | 20-40 tokens/s |
| Whisper (base) | ~500 MB | Real-time |
| **Total** | **~2.8 GB** | **Good** |

Your RTX 3050 has 4GB VRAM = **Perfect fit!** ✅
---

## ❓ Frequently Asked Questions

### General Questions

**Q: Do I need internet to use this?**  
A: Yes, for initial setup only:
- Downloading Python packages (~3-4 GB)
- Downloading AI models in LM Studio (~2-3 GB)
- Downloading Whisper models (~150 MB)

After initial setup completes, Guinevere works 100% offline!

**Q: Does this use ChatGPT or Claude?**  
A: No! Everything runs on YOUR computer. No cloud services.

**Q: How much does it cost?**  
A: $0. Completely free. Forever. No subscriptions, no trials.

**Q: Is my data private?**  
A: 100% private. Nothing leaves your PC. No telemetry, no tracking.

**Q: Will this slow down my PC?**  
A: Only when actively using it. Close Guinevere and LM Studio when not needed.

### Technical Questions

**Q: I don't have an NVIDIA GPU. Can I still use this?**  
A: Yes! It will run on CPU, just slower. Follow the same steps but skip CUDA installation.

**Q: My GPU only has 2GB VRAM. Will it work?**  
A: Try TinyLlama model (600MB) in LM Studio instead of Phi-3. It's smaller but still good!

**Q: Can I use a different AI model?**  
A: Absolutely! Download any model in LM Studio (Llama, Mistral, etc.). Guinevere will use whatever you load.

**Q: How do I update Guinevere?**  
A: `git pull` if you used git, or download the new version and replace files.

**Q: Can I use this on Mac or Linux?**  
A: Not yet - currently Windows only. Linux support coming soon!

### Customization

**Q: Can I add more commands?**  
A: Yes! Edit `automation.py` - it's well-commented and beginner-friendly.

**Q: Can I change Guinevere's personality?**  
A: Yes! Edit the `system_prompt` in `main.py` or `voice_agent.py`.

**Q: Can I make it open other apps like VS Code?**  
A: Yes! See the Customization section above.

### Troubleshooting

**Q: Why is it so slow?**  
A: Either running on CPU (no CUDA), or model is too large. Try TinyLlama model.

**Q: Microphone not working?**  
## 🤝 Contributing

This is an open-source project! Contributions welcome:

- 🐛 **Found a bug?** Open an issue
- 💡 **Have an idea?** Suggest a feature
- 🔧 **Want to help?** Submit a pull request
- 📖 **Improve docs?** Documentation PRs are always welcome!

## 📜 License

MIT License - Free for personal and commercial use!

## ⭐ Support

If you find this helpful:
- ⭐ Star this repo
- 🐦 Share it with friends
- 🍕 Buy me a coffee (optional, never required!)

---

## 🙏 Credits

Built with:
- [LM Studio](https://lmstudio.ai/) - Local LLM serving
- [faster-whisper](https://github.com/guillaumekln/faster-whisper) - Speech recognition
- [Pipecat](https://github.com/pipecat-ai/pipecat) - Voice agent framework

**Made with ❤️ by the community, for the community**

---

🎉 **Ready to start? Follow Step 1 above!** 🎉

**Questions?** Open an issue on GitHub or check the FAQ section.
A: Make sure a model is loaded first (Chat tab). Port 1234 must be free.

**Q: Installation failed?**  
A: Run `python test_setup.py` to see exactly what's failing
}
```

### Add More Applications

Edit `automation.py`:
```python
elif app_name == "vscode":
    subprocess.Popen(["code"])
    return "Opened VS Code"
```

### Change AI Personality

Edit `main.py` or `voice_agent.py`, find `self.system_prompt`:
```python
self.system_prompt = """You are Guinevere, a [your custom personality]..."""
```

---

## 🔄 Daily Usage Workflow

1. **Open LM Studio** → Model loads automatically
2. **Click "Start Server"** in Developer tab
3. **Open PowerShell** in project folder:
   ```powershell
   cd "C:\Users\Arghya\OneDrive\Desktop\python projects\guinevere"
   .\venv\Scripts\Activate.ps1
   python main.py  # or python voice_agent.py
   ```
4. **Use Guinevere!**
5. **Done?** Type `quit` or say "goodbye"

---

## 📁 Project Files

```
guinevere/
├── main.py              # Text mode entry point
├── voice_agent.py       # Voice mode with STT/TTS
├── automation.py        # Desktop automation logic
├── test_setup.py        # Verify installation
├── requirements.txt     # Python dependencies
├── .env.example         # Configuration template
├── .env                 # Your settings (created by you)
└── README.md           # This file
```

---

## ❓ FAQ

**Q: Does this use ChatGPT or Claude?**  
A: No! Everything runs on YOUR computer. No internet needed.

**Q: How much does it cost?**  
A: $0. Completely free. No subscriptions.

**Q: Is my data private?**  
A: 100% private. Nothing leaves your PC.

**Q: Can I use a different AI model?**  
A: Yes! Download any model in LM Studio (Llama, Mistral, etc.)

**Q: Will this slow down my PC?**  
A: Only when actively using it. Close when not needed.

**Q: Can I add more features?**  
A: Yes! Edit `automation.py` to add custom commands.

---

## 🆘 Still Need Help?

1. Run: `python test_setup.py` - Check what's failing
2. Check your terminal for error messages
3. Make sure LM Studio is running
4. Verify CUDA is installed: `nvcc --version`
5. Check GPU is detected: `nvidia-smi`

---

## 📝 Quick Command Reference

```powershell
# Setup
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
pipwin install pyaudio

# Test
python test_setup.py

# Run
python main.py          # Text mode
python voice_agent.py   # Voice mode

# Monitor GPU
nvidia-smi
```

---

**Made with ❤️ for local AI enthusiasts**

🎉 **You're all set! Start LM Studio and run Guinevere!** 🎉
