"""
Main script for vibe-to-music application.
Orchestrates webcam capture, vibe detection, music generation, and playback.
"""

import time
import sys
import select
from typing import Optional

import config
import pretty_midi
from vibe_detector import VibeDetector
from music_generator import MusicGenerator
from player import MIDIPlayer

# Try to import platform-specific keyboard handling
try:
    import termios
    import tty
    HAS_TERMIOS = True
except ImportError:
    HAS_TERMIOS = False


class VibeToMusicApp:
    """Main application class."""
    
    def __init__(self):
        """Initialize the application."""
        self.vibe_detector = VibeDetector(camera_index=config.CAMERA_INDEX)
        self.music_generator = MusicGenerator()
        self.player: Optional[MIDIPlayer] = None
        self.current_vibe: Optional[dict] = None
        self.running = False
        
    def setup(self) -> bool:
        """Set up the application components."""
        print("Initializing vibe-to-music application...")
        
        # Start webcam
        if not self.vibe_detector.start():
            print("ERROR: Could not start webcam. Please check your camera connection.")
            return False
        
        # Initialize MIDI player
        try:
            self.player = MIDIPlayer()
            print(f"Using soundfont: {self.player.soundfont_path}")
        except FileNotFoundError as e:
            print(f"ERROR: {e}")
            print("\nPlease install a soundfont:")
            print("  macOS: brew install fluid-soundfont")
            print("  Or download a soundfont and set SOUNDFONT_PATH in config.py")
            return False
        except Exception as e:
            print(f"ERROR: Could not initialize MIDI player: {e}")
            return False
        
        print("Setup complete!")
        return True
    
    def cleanup(self):
        """Clean up resources."""
        print("\nCleaning up...")
        if self.player:
            self.player.stop()
        self.vibe_detector.stop()
        print("Done.")
    
    def log_vibe(self, vibe: dict):
        """Log vibe information to console."""
        print(f"\n{'='*60}")
        print(f"Vibe detected:")
        print(f"  Brightness: {vibe['brightness']:.1f} / 255")
        print(f"  Faces: {int(vibe['face_count'])}")
        print(f"  Emotion: {vibe['emotion_score']:.2f} (-1=sad, +1=happy)")
        print(f"  Motion: {vibe['motion_score']:.0f}")
        print(f"{'='*60}")
    
    def log_music_params(self, params: dict):
        """Log music parameters to console."""
        mode = "Major" if params['is_major'] else "Minor"
        note_name = pretty_midi.note_number_to_name(params['root_note'])
        print(f"Music generated:")
        print(f"  Tempo: {params['tempo']} BPM")
        print(f"  Key: {note_name} {mode}")
        print(f"  Instrument: {params['instrument']}")
        print(f"  Note density: {params['note_density']:.2f}")
    
    def check_keyboard_input(self) -> Optional[str]:
        """
        Check for keyboard input without blocking.
        Returns the key pressed, or None if no key was pressed.
        """
        if not sys.stdin.isatty():
            return None
        
        if HAS_TERMIOS:
            # Unix/macOS: Use termios for non-blocking input
            old_settings = termios.tcgetattr(sys.stdin)
            try:
                tty.setraw(sys.stdin.fileno())
                if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
                    key = sys.stdin.read(1)
                    return key
            finally:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        else:
            # Windows: Use msvcrt if available, otherwise skip
            try:
                import msvcrt
                if msvcrt.kbhit():
                    key = msvcrt.getch().decode('utf-8')
                    return key
            except (ImportError, UnicodeDecodeError):
                pass
        
        return None
    
    def run(self):
        """Run the main application loop."""
        if not self.setup():
            return
        
        self.running = True
        print("\n" + "="*60)
        print("Vibe-to-Music is running!")
        print("Press 'r' to force regenerate music")
        print("Press 'q' to quit")
        print("="*60 + "\n")
        
        try:
            while self.running:
                # Check for keyboard input
                key = self.check_keyboard_input()
                if key == 'q' or key == '\x03':  # 'q' or Ctrl+C
                    print("\nQuitting...")
                    break
                elif key == 'r':
                    print("\nForce regenerating music...")
                    if self.current_vibe:
                        self.generate_and_play_music(self.current_vibe, force=True)
                
                # Capture frame and extract vibe
                frame = self.vibe_detector.capture_frame()
                if frame is None:
                    print("Warning: Could not capture frame. Retrying...")
                    time.sleep(1)
                    continue
                
                # Extract vibe signals
                new_vibe = self.vibe_detector.extract_vibe(frame)
                
                # Log vibe
                self.log_vibe(new_vibe)
                
                # Check if vibe changed significantly or if this is the first vibe
                vibe_changed = self.vibe_detector.vibe_changed(
                    self.current_vibe,
                    new_vibe,
                    threshold=config.VIBE_CHANGE_THRESHOLD
                )
                
                if vibe_changed or self.current_vibe is None:
                    print("\nVibe changed! Generating new music...")
                    self.generate_and_play_music(new_vibe)
                    self.current_vibe = new_vibe
                else:
                    print("Vibe unchanged, keeping current music.")
                
                # Wait before next capture
                time.sleep(config.FRAME_CAPTURE_INTERVAL)
        
        except KeyboardInterrupt:
            print("\nInterrupted by user.")
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()
    
    def generate_and_play_music(self, vibe: dict, force: bool = False):
        """
        Generate and play music based on vibe.
        
        Args:
            vibe: Vibe dictionary
            force: Force regeneration even if vibe hasn't changed
        """
        try:
            # Generate music parameters
            music_params = self.music_generator.vibe_to_music_params(vibe)
            self.log_music_params(music_params)
            
            # Generate MIDI
            midi = self.music_generator.generate_midi(music_params)
            
            # Stop current playback and start new one
            if self.player:
                self.player.stop()
                time.sleep(0.1)  # Brief pause for cleanup
                self.player.play_midi(midi, loop=True)
            
            print("Music playing...")
        
        except Exception as e:
            print(f"Error generating/playing music: {e}")
            import traceback
            traceback.print_exc()


def main():
    """Main entry point."""
    app = VibeToMusicApp()
    app.run()


if __name__ == "__main__":
    main()

