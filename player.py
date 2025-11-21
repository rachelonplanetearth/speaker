"""
MIDI player module using fluidsynth for audio playback.
"""

import subprocess
import tempfile
import os
import time
import threading
from typing import Optional
import pretty_midi
import config


class MIDIPlayer:
    """Plays MIDI files using fluidsynth."""
    
    def __init__(self, soundfont_path: Optional[str] = None):
        """
        Initialize the MIDI player.
        
        Args:
            soundfont_path: Path to soundfont file. If None, will try to find one.
        """
        self.soundfont_path = soundfont_path or self._find_soundfont()
        self.current_process: Optional[subprocess.Popen] = None
        self.is_playing = False
        self.stop_event = threading.Event()
        self.playback_thread: Optional[threading.Thread] = None
        self.current_midi_file: Optional[str] = None
        
        if not self.soundfont_path:
            raise FileNotFoundError(
                "Soundfont not found. Please install a soundfont and set SOUNDFONT_PATH in config.py"
            )
    
    def _find_soundfont(self) -> Optional[str]:
        """Try to find a soundfont in common locations."""
        common_paths = [
            # macOS (Homebrew)
            '/opt/homebrew/share/sounds/sf2/FluidR3_GM.sf2',
            '/usr/local/share/sounds/sf2/FluidR3_GM.sf2',
            # Linux
            '/usr/share/sounds/sf2/FluidR3_GM.sf2',
            '/usr/share/sounds/sf2/default.sf2',
            # Windows (common locations)
            'C:/Program Files/FluidSynth/soundfonts/FluidR3_GM.sf2',
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        # Also check config
        if config.SOUNDFONT_PATH and os.path.exists(config.SOUNDFONT_PATH):
            return config.SOUNDFONT_PATH
        
        return None
    
    def _play_loop(self, midi_file_path: str):
        """Internal method to play MIDI in a loop."""
        while not self.stop_event.is_set():
            try:
                # Use fluidsynth to play MIDI
                # -a alsa (Linux) or -a coreaudio (macOS) or -a dsound (Windows)
                # -g 0.5 sets gain
                # -l enables loop
                
                # Detect audio driver
                import platform
                system = platform.system()
                if system == 'Darwin':  # macOS
                    audio_driver = 'coreaudio'
                elif system == 'Linux':
                    audio_driver = 'alsa'
                else:  # Windows
                    audio_driver = 'dsound'
                
                cmd = [
                    'fluidsynth',
                    f'-a{audio_driver}',
                    '-g', '0.5',
                    '-l',  # Loop
                    self.soundfont_path,
                    midi_file_path
                ]
                
                self.current_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                
                # Wait for process or stop event
                while self.current_process.poll() is None and not self.stop_event.is_set():
                    time.sleep(0.1)
                
                if self.current_process.poll() is None:
                    self.current_process.terminate()
                    self.current_process.wait(timeout=2)
                
            except Exception as e:
                print(f"Error during playback: {e}")
                break
    
    def play_midi(self, midi: pretty_midi.PrettyMIDI, loop: bool = True):
        """
        Play a MIDI file.
        
        Args:
            midi: PrettyMIDI object to play
            loop: Whether to loop the playback
        """
        # Stop any current playback
        self.stop()
        
        # Write MIDI to temporary file
        temp_file = tempfile.NamedTemporaryFile(suffix='.mid', delete=False)
        temp_file.close()
        self.current_midi_file = temp_file.name
        
        try:
            midi.write(temp_file.name)
            
            self.stop_event.clear()
            self.is_playing = True
            
            if loop:
                # Start playback thread
                self.playback_thread = threading.Thread(
                    target=self._play_loop,
                    args=(temp_file.name,),
                    daemon=True
                )
                self.playback_thread.start()
            else:
                # Play once
                import platform
                system = platform.system()
                if system == 'Darwin':
                    audio_driver = 'coreaudio'
                elif system == 'Linux':
                    audio_driver = 'alsa'
                else:
                    audio_driver = 'dsound'
                
                cmd = [
                    'fluidsynth',
                    f'-a{audio_driver}',
                    '-g', '0.5',
                    self.soundfont_path,
                    temp_file.name
                ]
                
                self.current_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                self.current_process.wait()
                self.is_playing = False
                # Clean up temp file
                try:
                    os.unlink(temp_file.name)
                    self.current_midi_file = None
                except:
                    pass
            
        except Exception as e:
            print(f"Error playing MIDI: {e}")
            self.is_playing = False
            # Clean up temp file on error
            try:
                os.unlink(temp_file.name)
                self.current_midi_file = None
            except:
                pass
    
    def stop(self):
        """Stop current playback."""
        self.stop_event.set()
        self.is_playing = False
        
        if self.current_process:
            try:
                self.current_process.terminate()
                self.current_process.wait(timeout=2)
            except:
                try:
                    self.current_process.kill()
                except:
                    pass
            self.current_process = None
        
        if self.playback_thread:
            self.playback_thread.join(timeout=1)
            self.playback_thread = None
        
        # Clean up temp file
        if self.current_midi_file:
            try:
                os.unlink(self.current_midi_file)
                self.current_midi_file = None
            except:
                pass
    
    def __del__(self):
        """Cleanup on deletion."""
        self.stop()

