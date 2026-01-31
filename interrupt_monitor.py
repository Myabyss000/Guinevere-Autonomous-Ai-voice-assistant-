"""
Guinevere Interrupt Monitor
Separate module that listens for stop commands and signals the main application
Run this alongside the main voice agent to enable voice interruption
"""

import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel
import logging
import queue
import time
import re
import os
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InterruptMonitor:
    """Monitor for voice interruption commands"""
    
    def __init__(self, whisper_model: str = "base", sample_rate: int = 16000):
        """
        Initialize interrupt monitor
        
        Args:
            whisper_model: Whisper model size (tiny, base, small, medium, large)
            sample_rate: Audio sample rate
        """
        self.sample_rate = sample_rate
        self.audio_queue = queue.Queue()
        self.signal_file = Path("guinevere_stop_signal.txt")
        
        # Initialize Whisper
        logger.info(f"Loading Whisper model: {whisper_model}")
        self.whisper = WhisperModel(
            whisper_model,
            device="cpu",
            compute_type="int8"
        )
        logger.info("Whisper model loaded")
        
    def audio_callback(self, indata, frames, time, status):
        """Callback for audio input"""
        if status:
            logger.warning(f"Audio status: {status}")
        self.audio_queue.put(indata.copy())
    
    def detect_stop_command(self, audio_data: np.ndarray) -> bool:
        """
        Check if audio contains stop command
        
        Args:
            audio_data: Audio samples
            
        Returns:
            True if stop command detected
        """
        try:
            # Transcribe audio
            audio_float = audio_data.flatten().astype(np.float32)
            segments, _ = self.whisper.transcribe(
                audio_float,
                language="en",
                beam_size=1,
                best_of=1,
                vad_filter=True,
                without_timestamps=True
            )
            
            text = " ".join([segment.text for segment in segments]).strip()
            
            if text:
                logger.debug(f"Detected: {text}")
                # Clean and check for stop patterns
                text_clean = re.sub(r'[^\w\s]', '', text.lower())
                stop_patterns = [
                    r'\bstop\b', 
                    r'\bquiet\b', 
                    r'\bsilence\b',
                    r'\bshut up\b', 
                    r'\bbe quiet\b',
                    r'\bstop talking\b',
                    r'\bhalt\b',
                    r'\bpause\b',
                    r'\bexit\b',
                    r'\benough\b'
                ]
                
                for pattern in stop_patterns:
                    if re.search(pattern, text_clean):
                        logger.info(f"🛑 STOP command detected: {text}")
                        return True
            
            return False
            
        except Exception as e:
            logger.debug(f"Detection error: {e}")
            return False
    
    def send_stop_signal(self):
        """Create signal file to tell main app to stop"""
        try:
            with open(self.signal_file, 'w') as f:
                f.write(str(time.time()))
            logger.info("Stop signal sent")
        except Exception as e:
            logger.error(f"Error sending signal: {e}")
    
    def clear_signal(self):
        """Clear the signal file"""
        try:
            if self.signal_file.exists():
                self.signal_file.unlink()
        except:
            pass
    
    def run(self):
        """Main monitoring loop"""
        logger.info("="*60)
        logger.info("Guinevere Interrupt Monitor Started")
        logger.info("="*60)
        logger.info("Listening for stop commands:")
        logger.info("  - 'stop'")
        logger.info("  - 'quiet'")
        logger.info("  - 'silence'")
        logger.info("  - 'shut up'")
        logger.info("  - 'be quiet'")
        logger.info("  - 'stop talking'")
        logger.info("="*60)
        logger.info("Keep this window open. Close to disable interruption.\n")
        
        # Clear any old signals
        self.clear_signal()
        
        try:
            with sd.InputStream(
                channels=1,
                samplerate=self.sample_rate,
                callback=self.audio_callback,
                dtype=np.float32,
                blocksize=1024
            ):
                audio_chunks = []
                chunk_limit = 10  # Reduced to ~0.5 seconds for faster response
                
                logger.info("Listening... (Say 'STOP' to interrupt)")
                
                while True:
                    try:
                        # Collect audio chunks
                        while not self.audio_queue.empty() and len(audio_chunks) < chunk_limit:
                            audio_chunks.append(self.audio_queue.get_nowait())
                        
                        # Process when we have enough
                        if len(audio_chunks) >= chunk_limit:
                            audio_data = np.concatenate(audio_chunks, axis=0)
                            audio_chunks = []  # Clear buffer immediately
                            
                            # Check for stop command
                            if self.detect_stop_command(audio_data):
                                self.send_stop_signal()
                                # Clear queue to prevent backlog
                                with self.audio_queue.mutex:
                                    self.audio_queue.queue.clear()
                                # Brief pause after detection to prevent double-firing
                                time.sleep(1.0)
                        
                        time.sleep(0.01)  # Faster polling (10ms)
                        
                    except KeyboardInterrupt:
                        raise
                    except Exception as e:
                        logger.error(f"Processing error: {e}")
                        time.sleep(0.1)
                        
        except KeyboardInterrupt:
            logger.info("\n👋 Interrupt monitor stopped")
            self.clear_signal()
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            self.clear_signal()


def main():
    """Entry point"""
    # Get Whisper model from environment or use default
    whisper_model = os.getenv("WHISPER_MODEL", "base")
    
    monitor = InterruptMonitor(whisper_model=whisper_model)
    monitor.run()


if __name__ == "__main__":
    main()
