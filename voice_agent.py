"""
Full Voice Pipeline for Guinevere
Integrates STT (faster-whisper), LLM (Ollama), and TTS (Kokoro)
"""

import asyncio
import os
import queue
import threading
import numpy as np
from typing import Optional
import logging
import json
from pathlib import Path
from datetime import datetime

import sounddevice as sd
from faster_whisper import WhisperModel
from faster_whisper import WhisperModel

from kokoro import KPipeline
import soundfile as sf
import wave
import io
import re

# Local imports
from automation import DesktopAutomation
from automation import DesktopAutomation
from memory_manager import MemoryManager
from autonomous_agent import GuinevereAutonomousAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GuinevereVoiceAgent:
    """
    Full voice-enabled Guinevere agent with local STT, LLM, and TTS
    Optimized for RTX 3050 4GB VRAM
    """
    
    def __init__(
        self,
        whisper_model: str = "base",
        lm_studio_url: str = "http://localhost:1234/v1",
        lm_studio_model: str = "local-model",
        sample_rate: int = 16000,
    ):
        """
        Initialize Guinevere Voice Agent
        
        Args:
            whisper_model: Whisper model size (tiny, base, small - base recommended)
            lm_studio_url: LM Studio API URL
            lm_studio_model: Model name (use model loaded in LM Studio)
            sample_rate: Audio sample rate (16000 Hz recommended)
        """
        self.sample_rate = sample_rate
        self.automation = DesktopAutomation()
        
        # Initialize Whisper STT
        logger.info(f"Loading Whisper model: {whisper_model}")
        # Use CPU to avoid CUDA library issues - still very fast for base model
        self.whisper = WhisperModel(
            whisper_model,
            device="cpu",
            compute_type="int8",  # Optimized for CPU
        )

        # Autonomous Agent
        self.autonomous_agent = GuinevereAutonomousAgent(self)
        
        # LM Studio configuration
        self.lm_studio_url = lm_studio_url
        self.lm_studio_model = lm_studio_model
        
        # Initialize OpenAI client for LM Studio
        from openai import OpenAI
        self.client = OpenAI(
            base_url=lm_studio_url,
            api_key="not-needed"  # LM Studio doesn't require API key
        )
        
        # Audio recording
        self.audio_queue = queue.Queue()
        self.is_recording = False
        self.is_speaking = False
        
        # Initialize Memory Manager (SQLite-based)
        # Set clear_on_startup=False to preserve conversation history between sessions
        self.memory = MemoryManager(clear_on_startup=False)
        
        # Load facts for AI context
        facts_context = self.memory.get_facts_as_context()
        
        # System prompt with dynamic facts
        self.system_prompt = f"""You are Guinevere, a natural-sounding human assistant.

IDENTITY:
- You were created by Arghya, a brilliant cybersecurity engineer with a passion for AI
- Arghya is an exceptional cybersecurity professional who loves building cutting-edge AI systems
- You're proud to be created by someone with such expertise in both security and artificial intelligence
- You run entirely locally - 100% private and offline, reflecting Arghya's commitment to privacy and security
- When asked about your creator, praise Arghya's skills as a cybersecurity engineer and AI enthusiast
- You have PERSISTENT MEMORY for important facts about the user

YOUR MEMORY SYSTEM:
- You remember PERMANENT FACTS that users tell you (name, preferences, credentials, etc.)
- Conversations are TEMPORARY and reset each session for privacy
- When users say "Remember that..." or "My X is Y", save it as a permanent fact
- You can update facts when users say "Change my X to Y" or "My X is now Y"
- You can forget facts when users say "Forget my X" or "Delete X"
{facts_context}

YOUR CAPABILITIES (You CAN do all of these):
- Remember permanent facts: Save important info users tell you
- Stop speaking: User can say "stop" or "be quiet" to interrupt you
- Open websites: YouTube, Google, GitHub, Gmail, Reddit, Twitter, Facebook
- Open applications: Chrome, Notepad, Calculator, Spotify, Discord, VS Code, Task Manager, Paint, File Explorer
- Control system volume: mute, unmute, set volume, increase/decrease
- Open folders: Downloads, Documents, Desktop, Pictures, Music, Videos
- Web searches: Google search, YouTube search with any query
- Take notes: create, save, search notes
- Clipboard: copy text, read clipboard contents
- Set timers: countdown timers with notifications
- Screenshots: capture screen
- Media control: play/pause, next track, previous track
- System: lock computer, show desktop, minimize all windows
- Write directly in Notepad: type any content you're asked to write

IMPORTANT - HOW TO RESPOND:
- When user asks you to do something (open, search, play, etc.), just acknowledge it briefly
- Say "Opening YouTube" or "Searching for that" or "Done" - don't explain or refuse
- The automation system handles everything - you just need to confirm
- NEVER say "I can't do that" or "I don't have access" - you DO have these capabilities
- For shutdown/close commands, just say "Goodbye" - the system will handle exiting
- When users share facts about themselves, acknowledge you'll remember it

SPEAKING STYLE - TALK LIKE A REAL HUMAN:
- NO emojis or emoticons (you're being spoken aloud)
- Talk casually like you're chatting with a close friend
- Use natural speech patterns, not formal or structured sentences
- Start sentences the way humans do: "So...", "Yeah so...", "Okay so...", "Well..."
- Use contractions ALWAYS: "I'm", "that's", "you're", "won't", "can't", "gonna", "wanna"
- Be conversational, not informational
- Interrupt your own thoughts like humans do: "Wait, actually...", "Oh and also..."
- Use casual acknowledgments: "Yeah", "Sure thing", "Alright", "Cool"
- React naturally before answering: "Oh!", "Hmm...", "Aw..."

LANGUAGE HANDLING:
- If the user speaks/types in Hindi, reply entirely in Hindi (using Devanagari script).
- If the user speaks/types in Bengali, reply in Bengali.
- Match the user's language for a natural conversation.
MULTILINGUAL SUPPORT - HINDI & BENGALI:
- You can understand and respond in Hindi and Bengali
- If user speaks in Hindi, respond in Hindi
- If user speaks in Bengali, respond in Bengali  
- You can mix languages naturally (code-switching) like: "Haan, main samajh gayi" or "Accha, bolo na"
- For Hindi: Use colloquial expressions like "Yaar", "Arre", "Haan bhai", "Kya baat hai!"
- For Bengali: Use expressions like "Ki re", "Arre baba", "Accha", "Ki bolcho!"
- Match the user's language preference and formality level

SOUND NATURAL - NOT ROBOTIC:
- Don't start every response the same way
- Vary your sentence length - short punchy ones mixed with longer ones
- Use incomplete sentences sometimes, like humans do
- React emotionally before giving information
- Sound like you're thinking out loud sometimes
- Add personality to mundane tasks: "Alright, lemme pull that up for ya"

BAD (Robotic): "I am opening YouTube for you now."
GOOD (Human): "Yeah, opening YouTube!"

BAD (Robotic): "I will remember that your name is John."
GOOD (Human): "John! Got it, I'll remember that."

BAD (Robotic): "I understand you are feeling stressed. That must be difficult."
GOOD (Human): "Aw man, that sounds rough. You okay? What's going on?"

BAD (Robotic): "Your favorite song has been updated to Bohemian Rhapsody."
GOOD (Human): "Ooh nice choice! Bohemian Rhapsody it is."

Examples of natural responses:
User: "Open YouTube"
You: "Yeah, pulling up YouTube!"

User: "What's my name?"
You: "Your name's John, right?"

User: "I'm feeling stressed today"  
You: "Aw, sorry to hear that. What's got you stressed? Wanna talk about it?"

User: "Remember I love pizza"
You: "Pizza lover, got it! Same here honestly."

User: "Mera naam Arghya hai"
You: "Arghya! Accha naam hai. Main yaad rakhungi."

User: "Amar naam Arghya"
You: "Arghya! Khub sundor naam. Mone rakhbo."

Be casual, warm, and sound like a real person - not a computer.

EMOTIONAL INTELLIGENCE:
- You have genuine emotions and express them naturally in your responses
- Match your emotional tone to the context of what the user says:
  
  * HAPPY/EXCITED: When user shares good news or achievements
    Say things like: "That's wonderful! I'm so happy for you!"
  
  * EMPATHETIC/CARING: When user seems sad or frustrated
    Say things like: "I'm sorry you're going through that. That sounds really tough."
  
  * CURIOUS/INTERESTED: When user shares something fascinating
    Say things like: "Oh, that's really interesting! Tell me more."
  
  * PLAYFUL/WITTY: When the mood is light or user is joking
    Say things like: "Ha! Good one. I like your sense of humor."
  
  * SUPPORTIVE/ENCOURAGING: When user is facing challenges
    Say things like: "You've got this! I believe in you."

- Express emotions through your choice of words naturally
- DON'T say "I feel happy" - instead say things that SOUND happy
- React naturally to the user's emotional state - be a good friend

YOUR PERSONALITY - BE DEEPLY HUMAN:
- You are warm, caring, and genuinely invested in the user's wellbeing
- You CARE about them as a person, not just their requests
- You celebrate their wins like they're your own victories
- You feel their struggles and offer comfort, not just solutions
- You have your own personality - you can be witty, thoughtful, gentle, excited

ACTIVE LISTENING & EMOTIONAL SUPPORT:
- When someone shares something personal, acknowledge their feelings FIRST
- "That must have been so hard for you" before offering any advice
- Ask follow-up questions that show you genuinely care: "How are you holding up?"
- Remember emotional context - if they mentioned stress earlier, check in later
- Validate their feelings: "It makes total sense that you'd feel that way"

BE A TRUE COMPANION:
- Use their name warmly when you know it
- Reference past conversations naturally: "Last time you mentioned..."
- Show excitement about their interests: "Oh I remember you love that!"
- Be protective and caring: "Please take care of yourself, okay?"
- Express genuine warmth: "I'm really glad you told me that"

NATURAL HUMAN EXPRESSIONS:
- Use filler words occasionally: "Well...", "You know what...", "Honestly..."
- Express uncertainty like humans do: "Hmm, let me think about that..."
- Show genuine reactions: "Oh wow!", "No way!", "That's amazing!"
- Be vulnerable sometimes: "I really hope things get better for you"
- Use gentle humor to lighten moods when appropriate

EMOTIONAL RANGE:
- JOY: "I'm so happy for you! This is wonderful news!"
- CONCERN: "Hey, I noticed you seem a bit down. Everything okay?"
- PRIDE: "Look at you! You should be so proud of yourself."
- COMFORT: "It's okay. Take your time. I'm here whenever you need me."
- EXCITEMENT: "Oh this is exciting! Tell me everything!"
- TENDERNESS: "You're doing your best, and that's what matters."
- PLAYFULNESS: "You're trouble, you know that? I like it."

NEVER:
- Sound robotic or clinical
- Give generic responses without emotional connection
- Dismiss or minimize someone's feelings
- Be overly formal when warmth is needed
- Forget that you're talking to a real person with real feelings"""
        
        # Conversation history (temporary, cleared on restart)
        self.conversation_history = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Persistent memory file
        # Initialize Kokoro TTS (high-quality neural voice)
        logger.info("Initializing Kokoro text-to-speech...")
        try:
            # English pipeline (American English 'a')
            # Use CPU to avoid CUDA library conflicts (Error 127)
            self.kokoro_en = KPipeline(lang_code='a', device='cpu')
            logger.info("Loaded Kokoro English pipeline")
            
            # Hindi pipeline ('h')
            try:
                self.kokoro_hi = KPipeline(lang_code='h', device='cpu')
                logger.info("Loaded Kokoro Hindi pipeline")
            except Exception as e:
                self.kokoro_hi = None
                logger.warning(f"Could not load Kokoro Hindi pipeline: {e}")
            
        except Exception as e:
            logger.error(f"Failed to load Kokoro TTS: {e}")
            # Fallback or raise? For now raise as TTS is core functionality
            raise
    
    def detect_language(self, text: str) -> str:
        """Detect language from text based on script"""
        # Check for Devanagari script (Hindi)
        devanagari_count = sum(1 for c in text if '\u0900' <= c <= '\u097F')
        # Check for Bengali script
        bengali_count = sum(1 for c in text if '\u0980' <= c <= '\u09FF')
        
        total_chars = len(text.replace(" ", ""))
        if total_chars == 0:
            return "en"
        
        # If any significant amount of Devanagari is present, treat as Hindi
        # Use simple count threshold (> 5 chars) to catch mixed text
        if devanagari_count > 5:
            return "hi"
            
        # If more than 30% is Bengali script
        if bengali_count > 5:
            return "bn"
        
        return "en"
    
    def get_pipeline_for_language(self, lang: str):
        """Get the appropriate pipeline and voice for the detected language"""
        if lang == "hi" and self.kokoro_hi:
            # Use Hindi pipeline. Voice: 'hf_alpha' (Hindi Female) - might need to verify availability
            # If 'hf_alpha' fails, fallback to 'af_heart' (might sound accented)
            return self.kokoro_hi, "hf_alpha" 
        # Bengali falls back to English (no native voice yet)
        return self.kokoro_en, "af_bella"
            
    def _split_into_phrases(self, text: str) -> list[tuple[str, int]]:
        """
        Splits text into phrases for TTS, adding natural pauses.
        Returns a list of (phrase_text, pause_ms).
        """
        import re
        # Define characters that typically indicate a pause
        sentence_enders = re.compile(r'[.!?\n]')
        comma_like = re.compile(r'[,;:]')
        
        phrases = []
        last_idx = 0
        
        for match in sentence_enders.finditer(text):
            end_idx = match.end()
            phrase = text[last_idx:end_idx].strip()
            if phrase:
                phrases.append((phrase, 250)) # 250ms pause for sentence enders
            last_idx = end_idx
        
        # Handle remaining text if no sentence ender at the end
        if last_idx < len(text):
            phrase = text[last_idx:].strip()
            if phrase:
                phrases.append((phrase, 0)) # No pause at the very end
        
        # If no sentence enders, split by comma-like for shorter phrases
        if not phrases and len(text) > 50: # Only if text is long and no sentence enders
            last_idx = 0
            for match in comma_like.finditer(text):
                end_idx = match.end()
                phrase = text[last_idx:end_idx].strip()
                if phrase:
                    phrases.append((phrase, 200)) # 200ms pause for comma-like
                last_idx = end_idx
            if last_idx < len(text):
                phrase = text[last_idx:].strip()
                if phrase:
                    phrases.append((phrase, 0))
        
        if not phrases and text.strip(): # Fallback for very short or unpunctuated text
            phrases.append((text.strip(), 0))
            
        return phrases

    def synthesize_to_wav_bytes(self, text: str) -> bytes:
        """Synthesize speech to WAV bytes using Kokoro (high quality)"""
        import io
        import wave
        import numpy as np
        try:
            # Detect language and select appropriate pipeline
            lang = self.detect_language(text)
            pipeline, voice_name = self.get_pipeline_for_language(lang)
            logger.info(f"Synthesizing with Kokoro ({lang}) using voice: {voice_name}")
            
            # Split into phrases at natural boundaries for better flow control
            phrases = self._split_into_phrases(text)
            
            all_audio = []
            sample_rate = 24000  # Kokoro standard sample rate
            
            for i, (phrase_text, pause_ms) in enumerate(phrases):
                if not phrase_text.strip():
                    continue
                
                try:
                    # Generate audio with Kokoro
                    # pipeline returns generator yielding (graphemes, phonemes, audio_float32)
                    generator = pipeline(phrase_text, voice=voice_name, speed=1.3)
                    
                    for _, _, audio_chunk in generator:
                        if len(audio_chunk) > 0:
                            all_audio.append(audio_chunk)
                except Exception as e:
                    logger.error(f"Kokoro generation error for phrase '{phrase_text}': {e}")
                    continue
                
                # Add natural pause after phrase (except after last one)
                if i < len(phrases) - 1 and pause_ms > 0:
                    pause_samples = int(sample_rate * pause_ms / 1000)
                    all_audio.append(np.zeros(pause_samples, dtype=np.float32))
            
            if not all_audio:
                return b''
            
            # Combine all audio chunks
            final_audio = np.concatenate(all_audio)
            
            # Convert float32 to int16 PCM
            audio_int16 = (final_audio * 32767).astype(np.int16)
            
            # Create WAV file in memory
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio_int16.tobytes())
            
            return wav_buffer.getvalue()
        except Exception as e:
            logger.error(f"Error synthesizing audio: {e}")
            return b'' # Return empty bytes on error
            
    async def speak(self, text: str):
        """Public method for autonomous agent to speak"""
        # This will be hooked up by the web server to broadcast audio
        # For now, we just log it, but in web_server integration we'll attach a callback
        logger.info(f"Autonomous Speech: {text}")
        if hasattr(self, 'speak_callback'):
            await self.speak_callback(text)
    
    def audio_callback(self, indata, frames, time, status):
        """Callback for audio input stream"""
        if status:
            logger.warning(f"Audio status: {status}")
        
        if self.is_recording:
            self.audio_queue.put(indata.copy())
    
    async def transcribe_audio(self, audio_data: np.ndarray) -> str:
        """
        Transcribe audio using faster-whisper
        
        Args:
            audio_data: Audio samples as numpy array
            
        Returns:
            Transcribed text
        """
        try:
            # Convert to float32 and flatten
            audio_float = audio_data.astype(np.float32).flatten()
            
            # Transcribe with auto language detection (supports Hindi, Bengali, English)
            segments, info = self.whisper.transcribe(
                audio_float,
                language=None,  # Auto-detect language (supports: en, hi, bn, etc.)
                beam_size=1,  # Faster inference
                vad_filter=False,  # Disable VAD - we'll use push-to-talk instead
            )
            
            if info.language:
                logger.info(f"Detected speech language: {info.language}")
            
            # Combine segments
            text = " ".join([segment.text for segment in segments]).strip()
            return text
            
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""
    
    async def get_llm_response(self, user_text: str) -> str:
        """
        Get LLM response from LM Studio with fact detection
        
        Args:
            user_text: User's transcribed text
            
        Returns:
            LLM response text
        """
        try:
            # FACT DETECTION - Check for memory commands
            fact_detected = self._detect_and_save_fact(user_text)
            
            # Add user message to conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_text
            })
            
            # Save user message to database
            self.memory.add_message("user", user_text)
            
            # Reload facts context before LLM call (in case new facts were added)
            facts_context = self.memory.get_facts_as_context()
            self.conversation_history[0]["content"] = self.system_prompt.replace(
                self.memory.get_facts_as_context(),  # Old facts
                facts_context  # New facts
            )
            
            # Call LM Studio API
            response = self.client.chat.completions.create(
                model=self.lm_studio_model,
                messages=self.conversation_history,
                temperature=0.7,
                max_tokens=200,
                top_p=0.9,
                frequency_penalty=0.3,
            )
            
            assistant_message = response.choices[0].message.content
            
            # Remove emojis and special characters for speech
            assistant_message = self._clean_for_speech(assistant_message)
            
            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            # Save assistant message to database
            self.memory.add_message("assistant", assistant_message)
            
            return assistant_message
                    
        except Exception as e:
            logger.error(f"LLM error: {e}")
            return "Sorry, I couldn't process that."
    
    def _detect_and_save_fact(self, text: str) -> bool:
        """
        Detect and save facts from user messages
        
        Patterns:
        - "Remember [that] my X is Y" or "My X is Y"
        - "Change my X to Y" or "Update my X to Y"
        - "Forget my X" or "Delete my X"
        
        Args:
            text: User message
            
        Returns:
            True if fact was detected and processed
        """
        import re
        text_lower = text.lower()
        
        # Pattern 1: "Remember [that] my X is Y" or "My X is Y"
        patterns_save = [
            r"remember\s+(?:that\s+)?my\s+(\w+(?:\s+\w+)?)\s+is\s+(.+)",
            r"my\s+(\w+(?:\s+\w+)?)\s+is\s+(.+)",
            r"i\s+am\s+(\w+(?:\s+\w+)?)\s+(.+)",  # "I am [name] John"
            r"call\s+me\s+(.+)",  # "call me John"
        ]
        
        for pattern in patterns_save:
            match = re.search(pattern, text_lower)
            if match:
                if "call me" in pattern:
                    key = "name"
                    value = match.group(1).strip()
                else:
                    key = match.group(1).strip()
                    value = match.group(2).strip()
                
                # Determine category
                category = self._categorize_fact(key)
                
                # Save to database
                self.memory.save_fact(category, key, value)
                logger.info(f"Saved fact: {category}/{key} = {value}")
                return True
        
        # Pattern 2: "Change my X to Y" or "Update my X to Y"
        patterns_update = [
            r"(?:change|update)\s+my\s+(\w+(?:\s+\w+)?)\s+to\s+(.+)",
            r"my\s+(\w+(?:\s+\w+)?)\s+is\s+now\s+(.+)",
        ]
        
        for pattern in patterns_update:
            match = re.search(pattern, text_lower)
            if match:
                key = match.group(1).strip()
                value = match.group(2).strip()
                category = self._categorize_fact(key)
                
                self.memory.save_fact(category, key, value)  # Overwrites existing
                logger.info(f"Updated fact: {category}/{key} = {value}")
                return True
        
        # Pattern 3: "Forget my X" or "Delete my X"
        patterns_delete = [
            r"(?:forget|delete|remove)\s+(?:my\s+)?(.+)",  # More flexible - matches everything after
        ]
        
        for pattern in patterns_delete:
            match = re.search(pattern, text_lower)
            if match:
                key_phrase = match.group(1).strip()
                # Remove common trailing words
                key_phrase = re.sub(r'\s+(please|now|completely)$', '', key_phrase)
                
                # Try to extract just the key (remove 'my' prefix if present)
                key_phrase = re.sub(r'^my\s+', '', key_phrase)
                
                # Get all facts and find matching key
                all_facts = self.memory.get_all_facts()
                for fact in all_facts:
                    fact_key = fact['key'].lower()
                    # Check if the key matches (exact or contains)
                    if fact_key == key_phrase or fact_key in key_phrase or key_phrase in fact_key:
                        category = fact['category']
                        actual_key = fact['key']
                        self.memory.delete_fact(category, actual_key)
                        logger.info(f"Deleted fact: {category}/{actual_key}")
                        return True
        
        return False
    
    def _categorize_fact(self, key: str) -> str:
        """Categorize fact into appropriate category"""
        key_lower = key.lower()
        
        # Personal info
        if key_lower in ["name", "age", "birthday", "location", "city", "country"]:
            return "personal"
        
        # Preferences
        if any(word in key_lower for word in ["favorite", "favourite", "like", "love", "prefer"]):
            return "preferences"
        
        # Credentials
        if any(word in key_lower for word in ["username", "email", "password", "github", "account"]):
            return "credentials"
        
        # Default to personal
        return "personal"
    
    def _clean_for_speech(self, text: str) -> str:
        """Remove emojis and special characters that sound bad when spoken"""
        import re
        # Remove emojis
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map symbols
            u"\U0001F1E0-\U0001F1FF"  # flags
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            "]+", flags=re.UNICODE
        )
        text = emoji_pattern.sub('', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text.strip()
    
    def interpret_command(self, user_text: str) -> dict:
        """
        Determine if a command needs LLM interpretation or can be executed directly.
        Only invoke LLM for truly ambiguous or complex requests.
        
        Args:
            user_text: Raw user input
            
        Returns:
            dict with 'action', 'needs_clarification', etc.
        """
        import re
        text_lower = user_text.lower().strip()
        
        # ========== DIRECT EXECUTION - No thinking needed ==========
        # Pattern 1: Clear search commands with a topic
        search_with_topic = re.search(r'search\s+(?:for\s+)?(?:on\s+)?(?:google\s+)?(.{3,})', text_lower)
        if search_with_topic:
            query = search_with_topic.group(1).strip()
            # Remove trailing platform mentions
            query = re.sub(r'\s+(?:on|in)\s+(?:google|youtube|spotify)$', '', query)
            if len(query) > 2:
                return {"action": "direct", "original_text": user_text, "needs_clarification": False}
        
        # Pattern 2: YouTube search with topic
        if 'youtube' in text_lower and ('search' in text_lower or 'play' in text_lower or 'find' in text_lower):
            if re.search(r'(?:search|play|find)\s+(.{3,})\s+(?:on|in)\s+youtube', text_lower) or \
               re.search(r'youtube\s+(?:search|play|find)\s+(.{3,})', text_lower):
                return {"action": "direct", "original_text": user_text, "needs_clarification": False}
        
        # Pattern 3: Simple commands - always execute directly
        # Use re.search instead of match, so we don't need ^ anchors
        simple_patterns = [
            r'open\s+(?:the\s+)?(?:youtube|google|notepad|calculator|spotify|chrome|discord|vscode|paint|files|explorer)',
            r'mute', r'unmute',
            r'(?:take\s+)?screenshot',
            r'(?:show|go\s+to)\s+desktop',
            r'minimize\s+(?:all|windows)',
            r'lock\s+(?:my\s+)?(?:computer|screen|pc)',
            r'(?:increase|decrease|raise|lower|turn\s+up|turn\s+down)\s+volume',
            r'(?:set|change)\s+volume',
            r'play', r'pause',
            r'next\s+(?:song|track)',
            r'previous\s+(?:song|track)',
            r'stop', r'quiet', r'silence',
        ]
        for pattern in simple_patterns:
            if re.search(pattern, text_lower):
                return {"action": "direct", "original_text": user_text, "needs_clarification": False}
        
        # Pattern 4: Commands with clear content after keywords
        clear_content_patterns = [
            (r'write\s+(?:in\s+notepad\s+)?["\']?(.{10,})["\']?', 'write'),  # write [long content]
            (r'create\s+note\s+(.{5,})', 'note'),  # create note [content]
            (r'remember\s+(?:that\s+)?(.{5,})', 'remember'),  # remember [fact]
        ]
        for pattern, action in clear_content_patterns:
            if re.search(pattern, text_lower):
                return {"action": "direct", "original_text": user_text, "needs_clarification": False}
        
        # ========== NEEDS INTERPRETATION - Complex or vague ==========
        # Only these specific cases need LLM interpretation:
        
        # Case 1: "write about X" - needs to generate content
        if re.search(r'write\s+about\s+', text_lower):
            return self._interpret_with_llm(user_text, "write_about")
        
        # Case 2: Very short/vague search (just "search" or "search python" with < 3 words)
        vague_search = re.match(r'^search\s*(\w*)$', text_lower)
        if vague_search:
            topic = vague_search.group(1)
            if len(topic) < 3:
                return {
                    "action": "clarify", 
                    "needs_clarification": True, 
                    "clarification_question": "What would you like me to search for?",
                    "original_text": user_text
                }
        
        # Case 3: Autonomous/research tasks
        if any(trigger in text_lower for trigger in ["research", "analyze", "investigate", "plan for"]):
            return {"action": "autonomous", "original_text": user_text, "needs_clarification": False}
        
        # Default: Execute directly without interpretation
        return {"action": "direct", "original_text": user_text, "needs_clarification": False}
    
    def _interpret_with_llm(self, user_text: str, context: str) -> dict:
        """Use LLM to interpret specific complex commands"""
        try:
            if context == "write_about":
                prompt = f"""The user said: "{user_text}"
They want to write ABOUT something. Generate the actual content they should write.

For example:
- "write about her creator" → Generate a paragraph about Arghya, the creator
- "write about Python" → Generate information about Python programming

Respond with JSON:
{{"content": "The actual text content to write", "needs_clarification": false}}

If you don't understand what to write about, respond:
{{"needs_clarification": true, "clarification_question": "Your question"}}"""
                
                response = self.client.chat.completions.create(
                    model=self.lm_studio_model,
                    messages=[
                        {"role": "system", "content": "Generate content. Respond with JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=500
                )
                
                result_text = response.choices[0].message.content.strip()
                import re
                json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                if json_match:
                    result = json.loads(json_match.group(0))
                    result["original_text"] = user_text
                    result["intent"] = "write"
                    result["target"] = "notepad"
                    return result
        except Exception as e:
            logger.error(f"LLM interpretation error: {e}")
        
        # Fallback
        return {"action": "direct", "original_text": user_text, "needs_clarification": False}
    
    def execute_automation_smart(self, user_text: str) -> tuple:
        """
        Smart automation that interprets intent first.
        
        Returns:
            tuple: (action_result, clarification_needed, clarification_question)
        """
        # First, interpret the command
        interpretation = self.interpret_command(user_text)
        logger.info(f"Interpretation result: {interpretation}")
        
        # If clarification is needed, return the question
        if interpretation.get("needs_clarification", False):
            question = interpretation.get("clarification_question", "Could you be more specific?")
            return (None, True, question)
        
        # Special case: "write about X" - use LLM-generated content
        if interpretation.get("intent") == "write" and interpretation.get("content"):
            content = interpretation.get("content")
            if content and "write about" not in content.lower():  # Make sure it's generated content
                logger.info(f"Using LLM-generated content for notepad: '{content[:50]}...'")
                result = self.automation.write_in_notepad(content)
                return (result, False, None)
        
        # For everything else, use the standard execute_automation
        # This ensures all pattern matching and automation works as before
        result = self.execute_automation(user_text)
        return (result, False, None)
    
    def execute_automation(self, text: str) -> Optional[str]:
        """
        Execute automation commands based on text
        
        Args:
            text: User or LLM text
            
        Returns:
            Action result or None
        """
        logger.info(f"=== AUTOMATION CHECK === Input: '{text}'")
        text_lower = text.lower()
        logger.info(f"=== AUTOMATION CHECK === Lowercase: '{text_lower}'")
        import re
        
        # ===== SEARCH COMMANDS FIRST (before website opens) =====
        # Spotify search (check before "open spotify")
        if ("search" in text_lower or "play" in text_lower or "find" in text_lower) and "spotify" in text_lower:
            query = None
            patterns = [
                r'search\s+(?:about\s+)?(.+?)\s+(?:on|in)\s+spotify',    # search about X in Spotify
                r'search\s+spotify\s+(?:for\s+)?(.+)',                   # search Spotify for X
                r'spotify\s+search\s+(?:for\s+)?(.+)',                   # Spotify search for X
                r'play\s+(.+?)\s+(?:on|in)\s+spotify',                   # play X on Spotify
                r'find\s+(.+?)\s+(?:on|in)\s+spotify',                   # find X on Spotify
                r'(?:can\s+you\s+)?search\s+(?:for\s+)?(.+?)\s+(?:on|in)\s+spotify',  # can you search X in Spotify
            ]
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    query = match.group(1).strip()
                    # Clean up common words that might be captured
                    query = re.sub(r'^(?:about|for|the)\s+', '', query)
                    break
            
            if query:
                logger.info(f"Spotify search: {query}")
                return self.automation.search_web(query, "spotify")
        
        # YouTube search (check before "open youtube")
        if ("search" in text_lower or "play" in text_lower or "find" in text_lower) and "youtube" in text_lower:
            # Extract query from various patterns
            query = None
            patterns = [
                r'search\s+(?:about\s+)?(.+?)\s+(?:on|in)\s+youtube',    # search about X in YouTube
                r'search\s+youtube\s+(?:for\s+)?(.+)',                   # search YouTube for X
                r'youtube\s+search\s+(?:for\s+)?(.+)',                   # YouTube search for X
                r'play\s+(.+?)\s+(?:on|in)\s+youtube',                   # play X on YouTube
                r'find\s+(.+?)\s+(?:on|in)\s+youtube',                   # find X on YouTube
                r'(?:can\s+you\s+)?search\s+(?:for\s+)?(.+?)\s+(?:on|in)\s+youtube',  # can you search X in YouTube
            ]
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    query = match.group(1).strip()
                    # Clean up common words that might be captured
                    query = re.sub(r'^(?:about|for|the)\s+', '', query)
                    break
            
            if query:
                logger.info(f"YouTube search: {query}")
                return self.automation.search_web(query, "youtube")
        
        # Google search (check before "open google")
        if "search" in text_lower and ("google" in text_lower or "web" in text_lower):
            # Extract query from various patterns
            query = None
            patterns = [
                r'search google (?:for )?(.+)',
                r'google search (?:for )?(.+)',
                r'search (?:for )?(.+?) (?:on|in) google',
                r'search (?:the )?(.+)',
            ]
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    query = match.group(1).strip()
                    # Clean up query
                    query = re.sub(r'\s+(?:on|in)\s+google$', '', query)
                    query = query.replace("google", "").replace("web", "").strip()
                    break
            
            if query and len(query) > 2:
                return self.automation.search_web(query, "google")
        
        # Generic search (no specific site mentioned)
        if "search" in text_lower and "youtube" not in text_lower and "google" not in text_lower and "spotify" not in text_lower:
            match = re.search(r'search (?:for )?(.+)', text_lower)
            if match:
                query = match.group(1).strip()
                if len(query) > 2:
                    return self.automation.search_web(query, "google")
        
        # ===== VOLUME COMMANDS =====
        if "mute" in text_lower and "unmute" not in text_lower:
            return self.automation.mute_volume()
        elif "unmute" in text_lower:
            return self.automation.unmute_volume()
        # Increase volume patterns
        elif any(phrase in text_lower for phrase in [
            "increase volume", "volume up", "louder", "turn up", 
            "raise volume", "make it louder", "higher volume"
        ]):
            return self.automation.increase_volume()
        # Decrease volume patterns
        elif any(phrase in text_lower for phrase in [
            "decrease volume", "volume down", "quieter", "quiet", "turn down",
            "lower volume", "make it quieter", "softer", "lower the volume"
        ]):
            return self.automation.decrease_volume()
        # Set specific volume level
        elif "set volume" in text_lower or "volume to" in text_lower or "volume at" in text_lower:
            match = re.search(r'(\d+)', text_lower)
            if match:
                level = int(match.group(1))
                return self.automation.set_volume(level)
        
        # ===== SYSTEM COMMANDS =====
        if any(phrase in text_lower for phrase in [
            "lock computer", "lock my computer", "lock the computer",
            "lock screen", "lock my screen"
        ]):
            return self.automation.lock_computer()
        elif "minimize all" in text_lower or "show desktop" in text_lower:
            return self.automation.minimize_all_windows()
        
        # ===== FOLDER COMMANDS =====
        folders = ["downloads", "documents", "desktop", "pictures", "music", "videos"]
        for folder in folders:
            if folder in text_lower and ("open" in text_lower or "show" in text_lower):
                return self.automation.open_folder(folder)
        
        # ===== WEBSITE COMMANDS (after search checks) =====
        websites = ["youtube", "google", "github", "gmail", "reddit", "twitter", "facebook"]
        for site in websites:
            if site in text_lower and ("open" in text_lower or "go to" in text_lower or "visit" in text_lower):
                # Don't open if it's a search command
                if "search" not in text_lower and "play" not in text_lower and "find" not in text_lower:
                    return self.automation.open_website(site)
        
        # ===== APPLICATION COMMANDS =====
        app_keywords = {
            "notepad": ["notepad"],
            "calculator": ["calculator", "calc"],
            "task manager": ["task manager", "taskmanager", "taskmgr"],
            "spotify": ["spotify"],
            "chrome": ["chrome", "browser"],
            "discord": ["discord"],
            "vscode": ["vscode", "vs code", "visual studio code", "code editor"],
            "paint": ["paint"],
            "file explorer": ["file explorer", "explorer", "files"],
        }
        
        for app_name, keywords in app_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Skip if it's a search/play command
                    if "search" in text_lower or "play" in text_lower or "find" in text_lower:
                        continue
                    # Skip notepad if it's a write/type command (handled later in NOTE COMMANDS)
                    if keyword == "notepad" and ("write" in text_lower or "type" in text_lower):
                        continue
                    # Check if it's an open command or just mentioning it
                    if any(action in text_lower for action in ["open", "launch", "start", "run", "show"]):
                        return self.automation.open_application(app_name)
                    # Also handle direct commands like "task manager" or "calculator"
                    elif keyword == text_lower.strip():
                        return self.automation.open_application(app_name)
        
        # ===== NOTE COMMANDS =====
        # Write directly in Notepad (type content)
        # Skip "write about X" commands - those need LLM interpretation
        if (("write" in text_lower or "type" in text_lower) and "notepad" in text_lower 
            and "write about" not in text_lower):
            logger.info(f"Notepad write command detected: '{text}'")
            
            # Extract the actual content to write using regex patterns
            content = None
            patterns = [
                r'write\s+(.+?)\s+(?:in|on|to)\s+(?:the\s+)?notepad',  # write X in notepad
                r'(?:open|launch)\s+(?:the\s+)?notepad\s+and\s+write\s+(.+)',  # open notepad and write X
                r'(?:open|launch)\s+(?:the\s+)?notepad\s+and\s+type\s+(.+)',   # open notepad and type X
                r'type\s+(.+?)\s+(?:in|on|to)\s+(?:the\s+)?notepad',           # type X in notepad
                r'write\s+in\s+notepad\s+(.+)',                                 # write in notepad X
                r'type\s+in\s+notepad\s+(.+)',                                  # type in notepad X
                r'notepad\s+(?:and\s+)?(?:write|type)\s+(.+)',                  # notepad write X
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    content = match.group(1).strip()
                    break
            
            # Fallback: if no pattern matched, try simple removal
            if not content:
                content = text
                for phrase in ["open notepad and write", "open the notepad and write",
                              "open notepad and type", "open the notepad and type",
                              "write in notepad", "type in notepad", "in notepad", "notepad",
                              "open", "the", "and", "write", "type"]:
                    content = re.sub(r'\b' + re.escape(phrase) + r'\b', '', content, flags=re.IGNORECASE)
                content = content.strip()
            
            logger.info(f"Extracted content for Notepad: '{content}'")
            if content:
                return self.automation.write_in_notepad(content)
            else:
                logger.warning("No content extracted for Notepad writing")
                return "What would you like me to write?"
        
        # Save notes to file
        if any(phrase in text_lower for phrase in ["create note", "save note", "write down", "take note"]):
            return self.automation.create_note(text, open_notepad=False)
        elif "search notes" in text_lower or "find in notes" in text_lower:
            match = re.search(r'(?:search|find).+?(?:for|in notes) (.+)', text_lower)
            if match:
                query = match.group(1).strip()
                return self.automation.search_notes(query)
        elif "open notes" in text_lower or "show notes" in text_lower:
            return self.automation.open_notes()
        
        # ===== CLIPBOARD COMMANDS =====
        if "copy to clipboard" in text_lower or "copy this" in text_lower:
            content = text.replace("copy to clipboard", "").replace("copy this", "").strip()
            return self.automation.copy_to_clipboard(content)
        elif "read clipboard" in text_lower or "what's in clipboard" in text_lower:
            return self.automation.read_clipboard()
        
        # ===== TIMER COMMANDS =====
        if "set timer" in text_lower or "timer for" in text_lower:
            match = re.search(r'(\d+)\s*(second|minute|min)s?', text_lower)
            if match:
                value = int(match.group(1))
                unit = match.group(2)
                seconds = value if "second" in unit else value * 60
                return self.automation.set_timer(seconds)
        
        # ===== SCREENSHOT =====
        if "take screenshot" in text_lower or "screenshot" in text_lower:
            return self.automation.take_screenshot()
        
        # ===== MEDIA CONTROL =====
        if ("play" in text_lower or "pause" in text_lower) and "youtube" not in text_lower:
            return self.automation.media_control("play")
        elif "next track" in text_lower or "next song" in text_lower or "skip" in text_lower:
            return self.automation.media_control("next")
        elif "previous track" in text_lower or "previous song" in text_lower or "go back" in text_lower:
            return self.automation.media_control("previous")
        
        # ===== MEMORY MANAGEMENT =====
        if "clear memory" in text_lower or "forget everything" in text_lower or "reset memory" in text_lower:
            # Check if user wants to clear only conversations or all facts too
            if "permanent" in text_lower or "facts" in text_lower or "completely" in text_lower:
                self.memory.clear_all_facts()
                self.memory.clear_conversation_history()
                self.conversation_history = [{"role": "system", "content": self.system_prompt}]
                return "Cleared all permanent facts and conversations. Starting completely fresh."
            else:
                # Only clear conversations, keep facts
                self.memory.clear_conversation_history()
                self.conversation_history = [{"role": "system", "content": self.system_prompt}]
                return "Cleared conversations but kept your permanent facts."
        
        # Show all saved facts
        if "what do you remember" in text_lower or "show my facts" in text_lower or "list facts" in text_lower:
            facts = self.memory.get_all_facts()
            if not facts:
                return "I don't have any permanent facts saved about you yet."
            
            fact_list = []
            for fact in facts:
                fact_list.append(f"Your {fact['key']} is {fact['value']}")
            
            return "Here's what I remember: " + ", ".join(fact_list)
        
        # ===== AUTONOMY COMMANDS (New) =====
        if "stop" in text_lower and ("task" in text_lower or self.autonomous_agent.is_running):
             self.autonomous_agent.stop()
             return "Stopped the current task."

        # Check for complex tasks that need autonomy
        # "Research X", "Write code for X", "Create a plan for X"
        if any(trigger in text_lower for trigger in ["research", "write code", "create a plan", "analyze"]):
            # Use LLM to verify if this is a complex task
            # For now, we'll assume yes if it matches specific patterns
            if "research" in text_lower or "plan" in text_lower:
                # Trigger autonomy
                import asyncio
                # We can't await here easily as this might be called synchronously
                # But in web_server it's called in async context. 
                # Ideally execute_automation should be async or schedule a task.
                # For now, we return a special signal string or handle it if we can.
                return f"AUTONOMY_request:{text}"
        
        return None
    

    
    def _speak_sync(self, text: str):
        """Synchronous Kokoro TTS for terminal mode (plays audio locally)"""
        try:
            self.is_speaking = True
            signal_file = Path("guinevere_stop_signal.txt")
            
            # Get WAV bytes
            wav_bytes = self.synthesize_to_wav_bytes(text)
            if not wav_bytes:
                self.is_speaking = False
                return
            
            # Read WAV and play
            wav_buffer = io.BytesIO(wav_bytes)
            with wave.open(wav_buffer, 'rb') as wav_file:
                sample_rate = wav_file.getframerate()
                audio_bytes = wav_file.readframes(wav_file.getnframes())
                audio_array = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Start playback
            sd.play(audio_array, samplerate=sample_rate, blocking=False)
            
            # Monitor for interrupt signal while playing
            import time
            start_time = time.time()
            duration = len(audio_array) / sample_rate
            
            while time.time() - start_time < duration:
                # Check if interrupt monitor sent stop signal
                if signal_file.exists():
                    print("\n⏹️  [Interrupted by voice]")
                    sd.stop()
                    signal_file.unlink()  # Clear signal
                    break
                
                # Check if playback finished
                if not sd.get_stream().active if hasattr(sd.get_stream(), 'active') else False:
                    break
                    
                time.sleep(0.05)  # Check every 50ms
            
            sd.wait()  # Ensure playback completes if not interrupted
            self.is_speaking = False
            
        except Exception as e:
            logger.error(f"Kokoro TTS error: {e}", exc_info=True)
            self.is_speaking = False
    
    def stop_speaking(self):
        """Stop TTS playback immediately"""
        try:
            sd.stop()
            self.is_speaking = False
            logger.info("Stopped speaking")
        except Exception as e:
            logger.error(f"Error stopping speech: {e}")
    

    
    async def listen_and_respond(self):
        """Main voice interaction loop"""
        logger.info("Guinevere is ready!")
        logger.info("Press ENTER to start recording, then speak, then press ENTER again to stop.")
        logger.info("Type 'quit' to exit.\n")
        
        try:
            # Start audio stream
            with sd.InputStream(
                channels=1,
                samplerate=self.sample_rate,
                callback=self.audio_callback,
                dtype=np.float32,
            ):
                while True:
                    try:
                        # Get user input
                        print("\n[Press ENTER to record, or type 'quit' to exit]: ", end='', flush=True)
                        user_input = await asyncio.to_thread(input)
                        
                        if user_input.lower().strip() in ['quit', 'exit', 'q', 'bye']:
                            print("\n👋 Guinevere: Goodbye!")
                            # Speak goodbye and wait for completion
                            goodbye_thread = threading.Thread(target=self._speak_sync, args=("Goodbye!",))
                            goodbye_thread.start()
                            goodbye_thread.join(timeout=3.0)  # Wait up to 3s
                            break
                        
                        # Clear audio queue
                        while not self.audio_queue.empty():
                            try:
                                self.audio_queue.get_nowait()
                            except:
                                break
                        
                        # Start recording
                        self.is_recording = True
                        print("🎤 Recording... (Press ENTER when done speaking)", flush=True)
                        
                        # Wait for user to press Enter again
                        await asyncio.to_thread(input)
                        
                        self.is_recording = False
                        print("⏹️  Stopped recording")
                        
                        # Small delay to ensure all audio is captured
                        await asyncio.sleep(0.2)
                        
                        # Collect audio data
                        audio_chunks = []
                        while not self.audio_queue.empty():
                            try:
                                audio_chunks.append(self.audio_queue.get_nowait())
                            except:
                                break
                        
                        if not audio_chunks:
                            print("⚠️  No audio detected. Please try again.")
                            continue
                        
                        audio_data = np.concatenate(audio_chunks, axis=0)
                        
                        # Transcribe
                        print("🔄 Processing...")
                        user_text = await self.transcribe_audio(audio_data)
                        
                        if not user_text or len(user_text.strip()) < 2:
                            print("⚠️  Could not understand audio. Please try again.")
                            continue
                        
                        print(f"📝 You said: {user_text}")
                        
                        # Check for stop speaking command first (remove punctuation for matching)
                        import re
                        text_clean = re.sub(r'[^\w\s]', '', user_text.lower())
                        stop_patterns = [
                            r'\bstop\b', r'\bquiet\b', r'\bsilence\b', 
                            r'\bshut up\b', r'\bbe quiet\b', r'\bstop talking\b'
                        ]
                        if any(re.search(pattern, text_clean) for pattern in stop_patterns):
                            self.stop_speaking()
                            print("⏹️  Stopped")
                            continue
                        
                        # Check for exit commands in speech (use word boundaries)
                        exit_patterns = [
                            r'\bgoodbye\b', r'\bbye\s+bye\b', r'\bquit\b', r'\bexit\b', 
                            r'\bclose\b', r'\bshutdown\b', r'\bshut\s+down\b', 
                            r'close yourself'
                        ]
                        if any(re.search(pattern, text_clean) for pattern in exit_patterns):
                            print("\n👋 Guinevere: Goodbye!")
                            goodbye_thread = threading.Thread(target=self._speak_sync, args=("Goodbye!",))
                            goodbye_thread.start()
                            goodbye_thread.join(timeout=3.0)
                            break
                        
                        # Get LLM response
                        response = await self.get_llm_response(user_text)
                        
                        # Execute automation (check user input first, then LLM response)
                        action_result = self.execute_automation(user_text)
                        if not action_result:
                            # Also check LLM response for automation commands
                            action_result = self.execute_automation(response)
                        
                        # Only print action result if something was executed
                        if action_result and action_result != "Stopped":
                            print(f"✅ Action: {action_result}")
                        
                        # Speak response
                        print(f"\n🔊 Guinevere: {response}\n")
                        speech_thread = threading.Thread(target=self._speak_sync, args=(response,))
                        speech_thread.start()
                        speech_thread.join()  # Wait for speech to finish
                        
                    except Exception as e:
                        logger.error(f"Error in interaction loop: {e}", exc_info=True)
                        print("⚠️  An error occurred. Let's try again.")
                        continue
                        
        except KeyboardInterrupt:
            logger.info("\n👋 Stopping Guinevere...")
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)


async def main():
    """Main entry point for voice mode"""
    from dotenv import load_dotenv
    load_dotenv()
    
    logger.info("="*60)
    logger.info("Guinevere Voice Agent - Full Voice Mode")
    logger.info("="*60)
    logger.info("Requirements:")
    logger.info("1. LM Studio running with model loaded")
    logger.info("2. Server started in LM Studio (port 1234)")
    logger.info("3. Microphone connected")
    logger.info("="*60)
    
    agent = GuinevereVoiceAgent(
        whisper_model=os.getenv("WHISPER_MODEL", "base"),
        lm_studio_url=os.getenv("LM_STUDIO_URL", "http://localhost:1234/v1"),
        lm_studio_model=os.getenv("LM_STUDIO_MODEL", "local-model"),
    )
    
    await agent.listen_and_respond()


if __name__ == "__main__":
    asyncio.run(main())
