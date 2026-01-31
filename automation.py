"""
Guinevere Desktop Automation Module
Handles Windows-specific desktop automation tasks
"""

import os
import subprocess
import webbrowser
from pathlib import Path
from datetime import datetime
from typing import Optional
import logging
import time
import threading
import pyperclip
import pyautogui
import requests
from bs4 import BeautifulSoup
import glob


try:
    import win10toast
    TOAST_AVAILABLE = True
except ImportError:
    TOAST_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DesktopAutomation:
    """Windows desktop automation handler"""
    
    def __init__(self, notes_file: str = None):
        """
        Initialize automation handler
        
        Args:
            notes_file: Path to notes file (default: Documents/guinevere_notes.txt)
        """
        if notes_file is None:
            documents = Path.home() / "Documents"
            self.notes_file = documents / "guinevere_notes.txt"
        else:
            self.notes_file = Path(notes_file)
        
        # Ensure notes file exists
        self.notes_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.notes_file.exists():
            self.notes_file.touch()
            
    def open_website(self, url: str) -> str:
        """
        Open a website in Chrome
        
        Args:
            url: Website URL or shortcut name
            
        Returns:
            Confirmation message
        """
        # Common website shortcuts
        shortcuts = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "github": "https://github.com",
            "gmail": "https://mail.google.com",
            "reddit": "https://www.reddit.com",
            "twitter": "https://twitter.com",
            "facebook": "https://www.facebook.com",
        }
        
        # Get full URL if shortcut provided
        target_url = shortcuts.get(url.lower(), url)
        
        # Add https:// if no protocol specified
        if not target_url.startswith(("http://", "https://")):
            target_url = f"https://{target_url}"
        
        try:
            # Try to open with Chrome specifically
            chrome_path = self._find_chrome()
            if chrome_path:
                subprocess.Popen([chrome_path, target_url])
                logger.info(f"Opened {target_url} in Chrome")
                return f"Opened {url} in Chrome"
            else:
                # Fallback to default browser
                webbrowser.open(target_url)
                logger.info(f"Opened {target_url} in default browser")
                return f"Opened {url} in your browser"
        except Exception as e:
            logger.error(f"Failed to open {url}: {e}")
            return f"Sorry, I couldn't open {url}"
    
    def _find_chrome(self) -> Optional[str]:
        """Find Chrome executable on Windows"""
        possible_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        return None
    
    def _get_volume_interface(self):
        """Get Windows volume control interface"""
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            return volume
        except Exception as e:
            logger.error(f"Failed to get volume interface: {e}")
            return None
    
    def _use_nircmd(self, command: str) -> bool:
        """Fallback to nircmd for volume control"""
        try:
            # Try local nircmd first, then system PATH
            nircmd_paths = [
                Path(__file__).parent / "nircmd.exe",
                "nircmd.exe"  # From PATH
            ]
            
            for nircmd in nircmd_paths:
                try:
                    result = subprocess.run([str(nircmd)] + command.split(), 
                                           capture_output=True, timeout=2, shell=False)
                    if result.returncode == 0:
                        return True
                except FileNotFoundError:
                    continue
            return False
        except:
            return False
    
    def set_volume(self, level: int) -> str:
        """
        Set system volume to specific level
        
        Args:
            level: Volume level 0-100
            
        Returns:
            Confirmation message
        """
        try:
            volume = self._get_volume_interface()
            if volume:
                level = max(0, min(100, level))  # Clamp to 0-100
                volume.SetMasterVolumeLevelScalar(level / 100, None)
                logger.info(f"Set volume to {level}%")
                return f"Volume set to {level} percent"
            return "Sorry, I can't control the volume right now"
        except Exception as e:
            logger.error(f"Failed to set volume: {e}")
            return "Sorry, I couldn't change the volume"
    
    def mute_volume(self) -> str:
        """Mute system volume"""
        try:
            volume = self._get_volume_interface()
            if volume:
                volume.SetMute(1, None)
                logger.info("Muted volume")
                return "Volume muted"
            return "Couldn't access volume control"
        except Exception as e:
            logger.error(f"Failed to mute: {e}")
            return "Sorry, I couldn't mute the volume"
    
    def unmute_volume(self) -> str:
        """Unmute system volume"""
        try:
            volume = self._get_volume_interface()
            if volume:
                volume.SetMute(0, None)
                logger.info("Unmuted volume")
                return "Volume unmuted"
            return "Couldn't access volume control"
        except Exception as e:
            logger.error(f"Failed to unmute: {e}")
            return "Sorry, I couldn't unmute the volume"
    
    def increase_volume(self, amount: int = 10) -> str:
        """Increase volume by specified amount"""
        try:
            volume = self._get_volume_interface()
            if volume:
                current = int(volume.GetMasterVolumeLevelScalar() * 100)
                new_level = min(100, current + amount)
                volume.SetMasterVolumeLevelScalar(new_level / 100, None)
                logger.info(f"Increased volume to {new_level}%")
                return f"Volume increased to {new_level}%"
            # Fallback to nircmd (6553 ≈ 10%)
            if self._use_nircmd("changesysvolume 6553"):
                return "Volume increased"
            return "Couldn't access volume control"
        except Exception as e:
            logger.error(f"Failed to increase volume: {e}")
            if self._use_nircmd("changesysvolume 6553"):
                return "Volume increased"
            return "Sorry, I couldn't increase the volume"
    
    def decrease_volume(self, amount: int = 10) -> str:
        """Decrease volume by specified amount"""
        try:
            volume = self._get_volume_interface()
            if volume:
                current = int(volume.GetMasterVolumeLevelScalar() * 100)
                new_level = max(0, current - amount)
                volume.SetMasterVolumeLevelScalar(new_level / 100, None)
                logger.info(f"Decreased volume to {new_level}%")
                return f"Volume decreased to {new_level}%"
            # Fallback to nircmd (-6553 ≈ -10%)
            if self._use_nircmd("changesysvolume -6553"):
                return "Volume decreased"
            return "Couldn't access volume control"
        except Exception as e:
            logger.error(f"Failed to decrease volume: {e}")
            if self._use_nircmd("changesysvolume -6553"):
                return "Volume decreased"
            return "Sorry, I couldn't decrease the volume"
    
    def open_application(self, app_name: str) -> str:
        """
        Open a desktop application
        
        Args:
            app_name: Application name
            
        Returns:
            Confirmation message
        """
        app_name = app_name.lower().strip()
        
        try:
            if app_name == "notepad":
                subprocess.Popen(["notepad.exe"], shell=False)
                return "Opened Notepad"
            
            elif app_name == "calculator":
                subprocess.Popen(["calc.exe"], shell=False)
                return "Opened Calculator"
            
            elif app_name in ["file explorer", "explorer", "files"]:
                subprocess.Popen(["explorer.exe"], shell=False)
                return "Opened File Explorer"
            
            elif app_name in ["task manager", "taskmanager"]:
                subprocess.Popen(["taskmgr.exe"], shell=False)
                return "Opened Task Manager"
            
            elif app_name == "paint":
                subprocess.Popen(["mspaint.exe"], shell=False)
                return "Opened Paint"
            
            elif app_name in ["vscode", "vs code", "code"]:
                try:
                    subprocess.Popen(["code"], shell=False)
                    return "Opened VS Code"
                except FileNotFoundError:
                    return "VS Code is not installed"
            
            elif app_name == "discord":
                discord_path = os.path.expandvars(r"%LOCALAPPDATA%\Discord\Update.exe")
                if os.path.exists(discord_path):
                    subprocess.Popen([discord_path, "--processStart", "Discord.exe"], shell=False)
                    return "Opened Discord"
                return "Discord is not installed"
                
            elif app_name == "spotify":
                spotify_path = os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe")
                if os.path.exists(spotify_path):
                    subprocess.Popen([spotify_path], shell=False)
                    return "Opened Spotify"
                else:
                    try:
                        os.startfile("spotify:")
                        return "Opened Spotify"
                    except OSError:
                        return "Spotify is not installed"
                    
            elif app_name == "chrome":
                chrome_path = self._find_chrome()
                if chrome_path:
                    subprocess.Popen([chrome_path], shell=False)
                    return "Opened Chrome"
                return "Chrome is not installed"
            
            else:
                logger.warning(f"Unknown application requested: {app_name}")
                return f"I don't know how to open {app_name}"
                
        except Exception as e:
            logger.error(f"Failed to open {app_name}: {e}")
            return f"Sorry, I couldn't open {app_name}"
    
    def create_note(self, content: str, open_notepad: bool = True) -> str:
        """
        Create or append a note to the notes file
        
        Args:
            content: Note content
            open_notepad: Whether to open the file in Notepad after writing
            
        Returns:
            Confirmation message
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            note_entry = f"\n[{timestamp}]\n{content}\n"
            
            with open(self.notes_file, "a", encoding="utf-8") as f:
                f.write(note_entry)
            
            logger.info(f"Note saved to {self.notes_file}")
            
            if open_notepad:
                subprocess.Popen(["notepad.exe", str(self.notes_file)])
                return f"Note saved and opened in Notepad"
            else:
                return f"Note saved"
                
        except Exception as e:
            logger.error(f"Failed to save note: {e}")
            return "Sorry, I couldn't save the note"
    
    def open_notes(self) -> str:
        """
        Open the notes file in Notepad
        
        Returns:
            Confirmation message
        """
        try:
            if self.notes_file.exists():
                subprocess.Popen(["notepad.exe", str(self.notes_file)])
                logger.info(f"Opened notes file")
                return "Opened your notes"
            else:
                return "No notes found"
        except Exception as e:
            logger.error(f"Failed to open notes: {e}")
            return "Sorry, I couldn't open your notes"
    
    def write_in_notepad(self, content: str) -> str:
        """
        Open Notepad and type content directly into it
        
        Args:
            content: Text to type in Notepad
            
        Returns:
            Confirmation message
        """
        try:
            # Open Notepad
            logger.info(f"Opening Notepad with content: '{content}'")
            subprocess.Popen(["notepad.exe"])
            logger.info("Notepad process started")
            
            # Wait for Notepad to fully launch
            time.sleep(3)
            
            # Copy content to clipboard
            pyperclip.copy(content)
            logger.info("Content copied to clipboard")
            
            # Paste using Ctrl+V
            pyautogui.hotkey('ctrl', 'v')
            logger.info("Ctrl+V pressed")
            
            return "Writing in Notepad"
            
        except Exception as e:
            logger.error(f"Failed to write in Notepad: {e}", exc_info=True)
            return f"Error writing in Notepad: {str(e)}"
    
    def search_notes(self, query: str) -> str:
        """Search notes for specific text"""
        try:
            if not self.notes_file.exists():
                return "No notes found"
            
            with open(self.notes_file, "r", encoding="utf-8") as f:
                content = f.read()
            
            matches = []
            for line in content.split('\n'):
                if query.lower() in line.lower():
                    matches.append(line.strip())
            
            if matches:
                count = len(matches)
                return f"Found {count} match{'es' if count != 1 else ''} in your notes"
            return "No matches found in your notes"
        except Exception as e:
            logger.error(f"Failed to search notes: {e}")
            return "Sorry, I couldn't search your notes"
    
    def open_folder(self, folder: str) -> str:
        """Open common folders"""
        folder = folder.lower().strip()
        
        folder_map = {
            "downloads": str(Path.home() / "Downloads"),
            "documents": str(Path.home() / "Documents"),
            "desktop": str(Path.home() / "Desktop"),
            "pictures": str(Path.home() / "Pictures"),
            "music": str(Path.home() / "Music"),
            "videos": str(Path.home() / "Videos"),
        }
        
        try:
            if folder in folder_map:
                path = folder_map[folder]
                subprocess.Popen(["explorer.exe", path])
                logger.info(f"Opened {folder} folder")
                return f"Opened {folder} folder"
            return f"I don't know the {folder} folder"
        except Exception as e:
            logger.error(f"Failed to open folder: {e}")
            return f"Sorry, I couldn't open the {folder} folder"
    
    def lock_computer(self) -> str:
        """Lock the computer"""
        try:
            import ctypes
            ctypes.windll.user32.LockWorkStation()
            logger.info("Locked computer via ctypes")
            return "Locking computer"
        except Exception as e:
            logger.error(f"Failed to lock via ctypes: {e}")
            try:
                subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
                return "Locking computer"
            except Exception as e2:
                logger.error(f"Failed to lock via rundll32: {e2}")
                return "Sorry, I couldn't lock the computer"
    
    def minimize_all_windows(self) -> str:
        """Show desktop (minimize all windows)"""
        try:
            # Try PowerShell method (most reliable)
            cmd = "powershell -command \"(New-Object -ComObject Shell.Application).MinimizeAll()\""
            subprocess.run(cmd, shell=True, create_window=True)
            logger.info("Minimized all windows via PowerShell")
            return "Showing desktop"
        except Exception as e:
            logger.error(f"Failed to minimize via PowerShell: {e}")
            try:
                # Fallback to pyautogui
                pyautogui.hotkey('win', 'd')
                return "Showing desktop"
            except Exception as e2:
                logger.error(f"Failed to minimize via hotkey: {e2}")
                return "Sorry, I couldn't minimize windows"
    
    def search_web(self, query: str, site: str = "google") -> str:
        """Search the web with a query"""
        try:
            if site == "youtube":
                url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
                chrome_path = self._find_chrome()
                if chrome_path:
                    subprocess.Popen([chrome_path, url])
                else:
                    webbrowser.open(url)
                return f"Searching {site} for {query}"
            
            elif site == "spotify":
                # Use Spotify desktop app URI to search
                spotify_uri = f"spotify:search:{query.replace(' ', '%20')}"
                try:
                    # Try to open with Spotify desktop app
                    os.startfile(spotify_uri)
                    logger.info(f"Opened Spotify search: {query}")
                    return f"Searching Spotify for {query}"
                except Exception as e:
                    logger.error(f"Failed to open Spotify app: {e}")
                    # Fallback to web if desktop app fails
                    url = f"https://open.spotify.com/search/{query.replace(' ', '%20')}"
                    chrome_path = self._find_chrome()
                    if chrome_path:
                        subprocess.Popen([chrome_path, url])
                    else:
                        webbrowser.open(url)
                    return f"Searching Spotify for {query}"
            
            else:
                url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                chrome_path = self._find_chrome()
                if chrome_path:
                    subprocess.Popen([chrome_path, url])
                    return f"Searching {site} for {query}"
                else:
                    webbrowser.open(url)
                    return f"Searching for {query}"
        except Exception as e:
            logger.error(f"Failed to search: {e}")
            return "Sorry, I couldn't perform the search"
    
    def copy_to_clipboard(self, text: str) -> str:
        """Copy text to clipboard"""
        try:
            pyperclip.copy(text)
            logger.info("Copied to clipboard")
            return "Copied to clipboard"
        except Exception as e:
            logger.error(f"Failed to copy: {e}")
            return "Sorry, I couldn't copy to clipboard"
    
    def read_clipboard(self) -> str:
        """Read text from clipboard"""
        try:
            text = pyperclip.paste()
            if text:
                return f"Clipboard contains: {text[:100]}"
            return "Clipboard is empty"
        except Exception as e:
            logger.error(f"Failed to read clipboard: {e}")
            return "Sorry, I couldn't read the clipboard"
    
    def set_timer(self, seconds: int, message: str = "Timer finished") -> str:
        """Set a countdown timer"""
        def timer_thread():
            time.sleep(seconds)
            # Create a notification
            if TOAST_AVAILABLE:
                try:
                    toaster = win10toast.ToastNotifier()
                    toaster.show_toast("Guinevere Timer", message, duration=10)
                except Exception as e:
                    logger.error(f"Toast notification failed: {e}")
            else:
                logger.info(f"Timer finished: {message}")
        
        threading.Thread(target=timer_thread, daemon=True).start()
        minutes = seconds // 60
        if minutes > 0:
            return f"Timer set for {minutes} minute{'s' if minutes != 1 else ''}"
        return f"Timer set for {seconds} seconds"
    
    def take_screenshot(self, filename: str = None) -> str:
        """Take a screenshot"""
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                pictures = Path.home() / "Pictures"
                filename = pictures / f"screenshot_{timestamp}.png"
            
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            logger.info(f"Screenshot saved to {filename}")
            return "Screenshot saved"
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return "Sorry, I couldn't take a screenshot"
    
    def media_control(self, action: str) -> str:
        """Control media playback (play/pause, next, previous)"""
        try:
            if action == "play" or action == "pause":
                pyautogui.press('playpause')
                return "Toggled playback"
            elif action == "next":
                pyautogui.press('nexttrack')
                return "Next track"
            elif action == "previous" or action == "prev":
                pyautogui.press('prevtrack')
                return "Previous track"
            return "Unknown media command"
        except Exception as e:
            logger.error(f"Failed media control: {e}")
            return "Sorry, I couldn't control media playback"

    # ==================== WEB RESEARCH TOOLS ====================
    
    def web_search(self, query: str, num_results: int = 5) -> str:
        """
        Search the web and return text summaries of results.
        Uses DuckDuckGo HTML search (no API key needed).
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            Text summary of search results
        """
        try:
            # Use DuckDuckGo HTML search
            url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            # Parse DuckDuckGo results
            for result in soup.select('.result')[:num_results]:
                title_elem = result.select_one('.result__title')
                snippet_elem = result.select_one('.result__snippet')
                link_elem = result.select_one('.result__url')
                
                if title_elem and snippet_elem:
                    title = title_elem.get_text(strip=True)
                    snippet = snippet_elem.get_text(strip=True)
                    link = link_elem.get_text(strip=True) if link_elem else ""
                    results.append(f"**{title}**\n{snippet}\nURL: {link}")
            
            if results:
                return f"Search results for '{query}':\n\n" + "\n\n---\n\n".join(results)
            else:
                return f"No results found for '{query}'"
                
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return f"Search failed: {str(e)}"
    
    def read_webpage(self, url: str, max_chars: int = 3000) -> str:
        """
        Fetch a webpage and extract readable text content.
        
        Args:
            url: URL to fetch
            max_chars: Maximum characters to return
            
        Returns:
            Extracted text content
        """
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
                
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                element.decompose()
            
            # Get text
            text = soup.get_text(separator='\n', strip=True)
            
            # Clean up whitespace
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            text = '\n'.join(lines)
            
            if len(text) > max_chars:
                text = text[:max_chars] + "...\n[Content truncated]"
            
            return f"Content from {url}:\n\n{text}"
            
        except Exception as e:
            logger.error(f"Webpage read error: {e}")
            return f"Failed to read webpage: {str(e)}"
    
    def google_search_text(self, query: str) -> str:
        """Alias for web_search (backward compatibility)"""
        return self.web_search(query)
    
    def read_file(self, file_path: str) -> str:
        """Read contents of a file"""
        try:
            path = Path(file_path)
            if not path.exists():
                return f"File not found: {file_path}"
            if path.stat().st_size > 50000:
                return f"File too large to read: {file_path}"
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            return f"Contents of {file_path}:\n{content[:5000]}"
        except Exception as e:
            return f"Error reading file: {e}"
    
    def write_file(self, file_path: str, content: str) -> str:
        """Write content to a file"""
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Successfully wrote to {file_path}"
        except Exception as e:
            return f"Error writing file: {e}"
    
    def list_directory(self, dir_path: str = ".") -> str:
        """List files in a directory"""
        try:
            path = Path(dir_path)
            if not path.exists():
                return f"Directory not found: {dir_path}"
            items = list(path.iterdir())[:50]  # Limit to 50 items
            dirs = [f"[DIR] {item.name}" for item in items if item.is_dir()]
            files = [f"[FILE] {item.name}" for item in items if item.is_file()]
            return f"Contents of {dir_path}:\n" + "\n".join(dirs + files)
        except Exception as e:
            return f"Error listing directory: {e}"


# Example usage
if __name__ == "__main__":
    automation = DesktopAutomation()
    
    # Test opening websites
    print(automation.open_website("youtube"))
    
    # Test opening applications
    print(automation.open_application("notepad"))
    
    # test creating notes
    print(automation.create_note("This is a test note from Guinevere"))
    
    # Test file tools
    # automation.write_file("test.txt", "Hello world")
    # print(automation.read_file("test.txt"))
