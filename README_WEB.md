# Guinevere Web Interface

Beautiful web-based AI voice assistant with animated UI.

## 🚀 Quick Start

### 1. Install WebSocket library
```bash
pip install websockets
```

### 2. Start the server
```bash
python web_server.py
```

### 3. Open the web interface
Open `index.html` in your browser (Chrome recommended)

## ✨ Features

### Visual Animations
- **Idle**: Pulsing cyan circle
- **Listening**: Green expanding sound waves
- **Thinking**: Rotating orange dots
- **Speaking**: Pink audio visualization bars

### Controls
- **Hold Mouse Button**: Press and hold the button to talk
- **Hold SPACE**: Press and hold spacebar to talk
- **ESC**: Clear conversation

### Automatic Features
- Real-time speech-to-text transcription
- AI responses with all 40+ automation features
- Natural voice synthesis with audio playback
- Particle background effects
- Connection status indicator

## 🎨 Interface Elements

1. **Title**: "GUINEVERE" with glowing effect
2. **Avatar**: 400x400px animated canvas
3. **Status Display**: Shows current state
4. **Talk Button**: Hold to record voice
5. **Response Box**: Shows your speech and AI responses
6. **Particle Effects**: Floating background animation

## 📡 Technical Details

- **WebSocket**: Real-time bidirectional communication
- **Web Audio API**: Browser-based audio recording
- **Canvas API**: Smooth 60fps animations
- **Responsive Design**: Centered layout with glass-morphism

## 🔧 Requirements

- Python 3.8+
- Modern browser (Chrome/Edge recommended)
- Microphone access permission
- LM Studio running on localhost:1234
- All voice_agent.py dependencies

## 🎯 Usage

1. Make sure LM Studio is running
2. Start web server: `python web_server.py`
3. Open `index.html` in browser
4. Allow microphone access when prompted
5. Hold the button or SPACE key and speak
6. Release to process

All 40+ automation features work through the web interface!
