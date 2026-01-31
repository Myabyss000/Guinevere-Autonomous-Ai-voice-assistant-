"""
Guinevere Web Server
WebSocket server for web interface integration
"""

import asyncio
import json
import base64
import logging
import io
import wave
from pathlib import Path
import numpy as np
import re

import websockets
from voice_agent import GuinevereVoiceAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


import psutil

class GuinevereWebServer:
    """WebSocket server for Guinevere web interface"""
    
    def __init__(self):
        self.voice_agent = GuinevereVoiceAgent()
        self.clients = set()
        self.signal_file = Path("guinevere_stop_signal.txt")
        self.monitor_task = None
        self.stats_task = None
        
        # Bind autonomous speech callback
        self.voice_agent.speak_callback = self.handle_autonomous_speech

    async def broadcast_stats(self):
        """Broadcast system stats to all clients periodically"""
        while True:
            try:
                if self.clients:
                    cpu = psutil.cpu_percent(interval=None)
                    ram = psutil.virtual_memory()
                    
                    stats = {
                        'type': 'stats',
                        'cpu': cpu,
                        'ram_used': round(ram.used / (1024**3), 1),
                        'ram_total': round(ram.total / (1024**3), 1),
                        'ram_percent': ram.percent
                    }
                    await self.broadcast(stats)
                await asyncio.sleep(2)  # Update every 2 seconds
            except Exception as e:
                logger.error(f"Error broadcasting stats: {e}")
                await asyncio.sleep(5)

    async def handle_autonomous_speech(self, text: str):
        """Handle speech request from autonomous agent"""
        logger.info(f"Broadcasting autonomous speech: {text}")
        
        # 1. Send text to UI
        await self.broadcast({
            'type': 'response',
            'text': f"🤖 {text}"
        })
        
        # 2. Generate and send audio
        speech_text = self.clean_text_for_speech(text)
        wav_bytes = await asyncio.to_thread(
            self.voice_agent.synthesize_to_wav_bytes,
            speech_text
        )
        
        if wav_bytes:
            audio_base64 = base64.b64encode(wav_bytes).decode()
            await self.broadcast({
                'type': 'audio',
                'audio': audio_base64
            })
            # We don't wait for completion here as this is background speech
    
    async def monitor_interrupt_signal(self):
        """Monitor for interrupt signal from interrupt_monitor.py"""
        while True:
            try:
                if self.signal_file.exists():
                    logger.info("Stop signal detected, stopping audio")
                    await self.broadcast({'type': 'stopAudio'})
                    self.signal_file.unlink()  # Clear signal
                await asyncio.sleep(0.1)  # Check every 100ms
            except Exception as e:
                logger.error(f"Error monitoring signal: {e}")
                await asyncio.sleep(0.1)
    
    async def broadcast(self, message):
        """Send message to all connected clients"""
        if self.clients:
            await asyncio.gather(
                *[client.send(json.dumps(message)) for client in self.clients],
                return_exceptions=True
            )
    
    async def send_status(self, state, message):
        """Update client status"""
        await self.broadcast({
            'type': 'status',
            'state': state,
            'message': message
        })
    
    def clean_text_for_speech(self, text: str) -> str:
        """Remove markdown and clean text for TTS"""
        # Remove markdown bold/italic
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'__(.+?)__', r'\1', text)
        text = re.sub(r'_(.+?)_', r'\1', text)
        # Remove markdown headers
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        # Remove code blocks
        text = re.sub(r'```[^`]*```', '', text, flags=re.DOTALL)
        text = re.sub(r'`([^`]+)`', r'\1', text)
        # Remove URLs
        text = re.sub(r'http[s]?://\S+', '', text)
        # Clean extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    async def handle_client(self, websocket):
        """Handle individual client connection"""
        self.clients.add(websocket)
        logger.info(f"Client connected. Total clients: {len(self.clients)}")
        
        try:
            await self.send_status('idle', 'Connected and ready')
            
            async for message in websocket:
                try:
                    data = json.loads(message)
                    
                    if data['type'] == 'audio':
                        await self.process_audio(data['data'])
                    elif data['type'] == 'text':
                        await self.process_text(data['data'])
                    elif data['type'] == 'audioComplete':
                        # Client finished playing audio - return to idle
                        await self.send_status('idle', 'Ready')
                    elif data['type'] == 'stop':
                        # Client requests to stop audio
                        await self.broadcast({'type': 'stopAudio'})
                        await self.send_status('idle', 'Stopped')
                    elif data['type'] == 'stop':
                        # Client requests to stop audio
                        await self.broadcast({'type': 'stopAudio'})
                        await self.send_status('idle', 'Stopped')
                    
                except Exception as e:
                    logger.error(f"Error processing message: {e}", exc_info=True)
                    await websocket.send(json.dumps({
                        'type': 'error',
                        'message': str(e)
                    }))
        
        except websockets.exceptions.ConnectionClosed:
            logger.info("Client disconnected")
        finally:
            self.clients.remove(websocket)
    
    async def process_audio(self, base64_audio):
        """Process audio from web client"""
        temp_wav = Path("temp_recording.wav")
        try:
            await self.send_status('thinking', 'Processing...')
            
            # Decode base64 audio
            audio_data = base64.b64decode(base64_audio)
            
            # Save temporary WAV file (input audio only)
            with open(temp_wav, "wb") as f:
                f.write(audio_data)
            
            # Read WAV file and convert to numpy array
            with wave.open(str(temp_wav), 'rb') as wav_file:
                # Get audio parameters
                sample_rate = wav_file.getframerate()
                n_channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                n_frames = wav_file.getnframes()
                
                # Read audio data
                audio_bytes = wav_file.readframes(n_frames)
                
                # Convert to numpy array
                if sample_width == 1:  # 8-bit
                    audio_array = np.frombuffer(audio_bytes, dtype=np.uint8)
                    audio_array = (audio_array.astype(np.float32) - 128) / 128.0
                elif sample_width == 2:  # 16-bit
                    audio_array = np.frombuffer(audio_bytes, dtype=np.int16)
                    audio_array = audio_array.astype(np.float32) / 32768.0
                elif sample_width == 4:  # 32-bit
                    audio_array = np.frombuffer(audio_bytes, dtype=np.int32)
                    audio_array = audio_array.astype(np.float32) / 2147483648.0
                else:
                    audio_array = np.frombuffer(audio_bytes, dtype=np.float32)
                
                # If stereo, convert to mono by averaging channels
                if n_channels == 2:
                    audio_array = audio_array.reshape(-1, 2).mean(axis=1)
            
            # Transcribe with Whisper
            text = await self.voice_agent.transcribe_audio(audio_array)
            
            if text:
                await self.broadcast({
                    'type': 'transcript',
                    'text': text
                })
                
                logger.info(f"Transcribed: {text}")
                
                # Check for exit commands
                if any(cmd in text.lower() for cmd in ["quit", "exit", "goodbye", "bye"]):
                    response = "Goodbye! Closing Guinevere."
                else:
                    # Execute automation FIRST (with smart interpretation)
                    logger.info(f"Checking automation for: '{text}'")
                    automation_result, needs_clarification, clarification_q = self.voice_agent.execute_automation_smart(text)
                    logger.info(f"Automation result: {automation_result}, needs_clarification: {needs_clarification}")
                    
                    if needs_clarification:
                        # Ask clarifying question instead of executing
                        response = clarification_q
                    elif automation_result:
                        logger.info(f"Automation executed: {automation_result}")
                        response = automation_result
                    else:
                        # Get LLM response only if no automation
                        logger.info("No automation match, calling LLM")
                        response = await self.voice_agent.get_llm_response(text)
                
                await self.broadcast({
                    'type': 'response',
                    'text': response
                })
                
                # Check for autonomy request
                if isinstance(response, str) and response.startswith("AUTONOMY_request:"):
                    goal = response.replace("AUTONOMY_request:", "").strip()
                    start_msg = await self.voice_agent.autonomous_agent.start_goal(goal)
                    # The start_msg is already spoken by the agent via callback if successful
                    # asking for confirmation
                    return
                
                # Generate TTS - clean markdown from text first
                await self.send_status('speaking', 'Speaking...')
                speech_text = self.clean_text_for_speech(response)
                
                # Clear any existing stop signals before generating new audio
                signal_file = Path("guinevere_stop_signal.txt")
                if signal_file.exists():
                    signal_file.unlink()
                
                # Run TTS in executor to avoid blocking event loop
                wav_bytes = await asyncio.to_thread(
                    self.voice_agent.synthesize_to_wav_bytes,
                    speech_text
                )
                
                if wav_bytes:
                    # Send WAV audio directly to client (base64 encoded)
                    audio_base64 = base64.b64encode(wav_bytes).decode()
                    await self.broadcast({
                        'type': 'audio',
                        'audio': audio_base64
                    })
                    # Note: Don't send 'idle' here - wait for client's audioComplete message
            else:
                await self.broadcast({
                    'type': 'response',
                    'text': "I didn't catch that. Please try again."
                })
                await self.send_status('idle', 'Ready')
            
        except Exception as e:
            logger.error(f"Error processing audio: {e}", exc_info=True)
            await self.broadcast({
                'type': 'error',
                'message': f"Error: {str(e)}"
            })
            await self.send_status('idle', 'Ready')
        finally:
            # Always cleanup temp input file
            temp_wav.unlink(missing_ok=True)
    
    async def process_text(self, text):
        """Process text input from web client"""
        try:
            await self.send_status('thinking', 'Processing...')
            
            logger.info(f"Text input: {text}")
            
            # Check for exit commands
            if any(cmd in text.lower() for cmd in ["quit", "exit", "goodbye", "bye"]):
                response = "Goodbye! Closing Guinevere."
            else:
                # Execute automation FIRST (with smart interpretation)
                logger.info(f"Checking automation for: '{text}'")
                automation_result, needs_clarification, clarification_q = self.voice_agent.execute_automation_smart(text)
                logger.info(f"Automation result: {automation_result}, needs_clarification: {needs_clarification}")
                
                # Handle clarification
                if needs_clarification:
                    response = clarification_q
                elif automation_result:
                    response = automation_result
                    logger.info(f"Automation executed: {automation_result}")
                else:
                    # Get LLM response only if no automation
                    logger.info("No automation match, calling LLM")
                    response = await self.voice_agent.get_llm_response(text)
            
            # Send full response to display
            await self.broadcast({
                'type': 'response',
                'text': response
            })
            
            # Check for autonomy request
            if isinstance(response, str) and response.startswith("AUTONOMY_request:"):
                goal = response.replace("AUTONOMY_request:", "").strip()
                await self.voice_agent.autonomous_agent.start_goal(goal)
                return
            
            # Clean text for TTS (remove markdown)
            speech_text = self.clean_text_for_speech(response)
            
            # Generate TTS with cleaned text (non-blocking)
            await self.send_status('speaking', 'Speaking...')
            
            wav_bytes = await asyncio.to_thread(
                self.voice_agent.synthesize_to_wav_bytes,
                speech_text
            )
            
            if wav_bytes:
                # Send WAV audio directly to client
                audio_base64 = base64.b64encode(wav_bytes).decode()
                await self.broadcast({
                    'type': 'audio',
                    'audio': audio_base64
                })
                # Note: Don't send 'idle' - wait for client's audioComplete
            
        except Exception as e:
            logger.error(f"Error processing text: {e}", exc_info=True)
            await self.broadcast({
                'type': 'error',
                'message': f"Error: {str(e)}"
            })
            await self.send_status('idle', 'Ready')
    
    async def start(self, host='localhost', port=8765):
        """Start WebSocket server"""
        logger.info(f"Starting Guinevere Web Server on ws://{host}:{port}")
        logger.info(f"Open index.html in your browser to use Guinevere")
        
        # Start interrupt signal monitor
        self.monitor_task = asyncio.create_task(self.monitor_interrupt_signal())
        self.stats_task = asyncio.create_task(self.broadcast_stats())
        logger.info("Interrupt signal monitor & Stats broadcaster started")
        
        async with websockets.serve(self.handle_client, host, port):
            await asyncio.Future()  # Run forever


if __name__ == "__main__":
    server = GuinevereWebServer()
    asyncio.run(server.start())
