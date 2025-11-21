# Vibe-to-Music

A Python application that generates music in real-time based on the "vibe" of a room, detected through your laptop's webcam. The app analyzes facial expressions, room brightness, motion, and the number of people to create dynamic, ambient music that matches the atmosphere.

## Features

- **Real-time vibe detection**: Captures webcam frames and extracts:
  - Number of faces in the room
  - Average emotional expression (happy vs. sad)
  - Room brightness
  - Motion/activity level

- **Dynamic music generation**: Converts vibe signals into music parameters:
  - Tempo (slower for sad/dark, faster for bright/happy)
  - Key and mode (major for happy, minor for sad)
  - Instrument selection based on mood
  - Note density (more notes for active scenes)

- **MIDI playback**: Generates and plays looping MIDI music using FluidSynth

- **Automatic regeneration**: Music updates automatically when the vibe changes significantly

## Requirements

- Python 3.8 or higher
- Webcam
- FluidSynth (for MIDI playback)
- A soundfont file (for FluidSynth)

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install FluidSynth

**macOS (using Homebrew):**
```bash
brew install fluidsynth
brew install fluid-soundfont
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install fluidsynth
sudo apt-get install fluid-soundfont
```

**Linux (Fedora):**
```bash
sudo dnf install fluidsynth
sudo dnf install fluid-soundfont
```

**Windows:**
Download FluidSynth from [https://www.fluidsynth.org/](https://www.fluidsynth.org/) and install it. Make sure `fluidsynth.exe` is in your PATH.

### 3. Configure Soundfont (if needed)

The application will automatically look for soundfonts in common locations:
- macOS: `/opt/homebrew/share/sounds/sf2/FluidR3_GM.sf2` or `/usr/local/share/sounds/sf2/FluidR3_GM.sf2`
- Linux: `/usr/share/sounds/sf2/FluidR3_GM.sf2` or `/usr/share/sounds/sf2/default.sf2`

If your soundfont is in a different location, edit `config.py` and set:
```python
SOUNDFONT_PATH = "/path/to/your/soundfont.sf2"
```

You can also download soundfonts from:
- [FluidR3_GM](https://member.keymusician.com/Member/FluidR3_GM/index.html) (free, requires registration)
- [GeneralUser GS](https://www.schristiancollins.com/generaluser.php) (free)

## Usage

### Basic Usage

**Option 1: Use the run script (Recommended)**
```bash
./run.sh
```

Or if you prefer the Python launcher:
```bash
./run.py
```

**Option 2: Run directly**
```bash
python3 main.py
```

**Note:** If you get import errors, use the explicit Python path:
```bash
/Library/Frameworks/Python.framework/Versions/3.11/bin/python3 main.py
```

The application will:
1. Start your webcam
2. Begin capturing frames every few seconds
3. Extract vibe signals from each frame
4. Generate and play music when the vibe changes
5. Display vibe information in the console

### Controls

- **Press 'r'**: Force regenerate music with current vibe
- **Press 'q'**: Quit the application
- **Ctrl+C**: Quit the application

### Example Output

```
============================================================
Vibe-to-Music is running!
Press 'r' to force regenerate music
Press 'q' to quit
============================================================

============================================================
Vibe detected:
  Brightness: 120.5 / 255
  Faces: 2
  Emotion: 0.45 (-1=sad, +1=happy)
  Motion: 5234
============================================================

Vibe changed! Generating new music...
Music generated:
  Tempo: 95 BPM
  Key: E Major
  Instrument: 1
  Note density: 0.55
Music playing...
```

## Configuration

Edit `config.py` to customize:

- **FRAME_CAPTURE_INTERVAL**: How often to capture frames (default: 3.0 seconds)
- **VIBE_CHANGE_THRESHOLD**: Sensitivity for detecting vibe changes (default: 0.3)
- **TEMPO_MIN/MAX**: Tempo range in BPM (default: 60-140)
- **LOOP_LENGTH_BARS**: Length of music loops (default: 8 bars)
- **INSTRUMENTS**: MIDI program numbers for different moods

## How It Works

### System Architecture

The application follows a modular architecture with four main components:

1. **Vibe Detection** (`vibe_detector.py`):
   - Uses OpenCV to capture webcam frames
   - Uses MediaPipe for face detection and basic emotion estimation
   - Calculates brightness from frame luminance
   - Detects motion by comparing consecutive frames
   - Outputs a vibe dictionary with 4 signals: brightness, face_count, emotion_score, motion_score

2. **Music Generation** (`music_generator.py`):
   - Converts vibe signals to music parameters (tempo, key, mode, instrument, note density)
   - Generates MIDI using `pretty_midi` with:
     - Chord progressions based on mode (major/minor)
     - Melodic lines following scale patterns
     - Rhythmic patterns based on note density
   - Creates 8-bar looping compositions

3. **MIDI Playback** (`player.py`):
   - Uses FluidSynth to render MIDI to audio
   - Loops the generated music continuously
   - Handles transitions between different music pieces
   - Manages soundfont loading and audio process lifecycle

4. **Main Orchestrator** (`main.py`):
   - Coordinates all components
   - Manages the capture → detect → generate → play loop
   - Handles keyboard input and user controls
   - Logs vibe information and music parameters

### Data Flow

```
Webcam Frame → Vibe Detection → Vibe Dictionary → Music Parameters → MIDI Generation → Audio Playback
```

For detailed architecture documentation, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Privacy

**Important**: This application does NOT save or upload any images. All frames are processed in memory and immediately discarded. Only vibe signals (numbers) are logged for debugging purposes.

## Troubleshooting

### "Could not start webcam"
- Make sure your webcam is connected and not being used by another application
- Try changing `CAMERA_INDEX` in `config.py` (try 0, 1, or 2)

### "Soundfont not found"
- Install a soundfont using the instructions above
- Or set `SOUNDFONT_PATH` in `config.py` to point to your soundfont file

### "fluidsynth: command not found"
- Make sure FluidSynth is installed and in your PATH
- On macOS/Linux, verify with: `which fluidsynth`

### No audio output
- Check your system audio settings
- Try running `fluidsynth` manually to test: `fluidsynth /path/to/soundfont.sf2`
- On Linux, you may need to install ALSA or PulseAudio

### Poor emotion detection
- Make sure there's adequate lighting
- Face the camera directly
- The emotion detection uses simple heuristics and may not be perfect

## Limitations

- Emotion detection is based on simple heuristics (mouth curvature, eye openness) and is not as accurate as ML-based solutions
- Music generation is procedural and simple (8-bar loops with basic chord progressions)
- Requires a webcam and adequate lighting for best results
- Audio quality depends on the soundfont used

## License

This is a proof-of-concept application. Feel free to modify and extend it for your needs.

## Documentation

- **[Architecture](docs/ARCHITECTURE.md)**: Detailed system architecture and component documentation
- **[Development Guide](docs/DEVELOPMENT.md)**: Development workflow and common tasks
- **[Feature Development Process](FEATURE_DEVELOPMENT_PROCESS.md)**: 4-step process for adding new features
- **[Setup Guide](SETUP.md)**: Detailed setup instructions for macOS
- **[Soundfont Guide](SOUNDFONT_GUIDE.md)**: Soundfont download and configuration

## Development

This project uses a structured 4-step feature development process. See `FEATURE_DEVELOPMENT_PROCESS.md` for details.

To contribute a new feature:
1. Create planning documents in `docs/plans/`
2. Get approval for each planning step
3. Create a feature branch
4. Implement following the development plan

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for the development guide.

## Credits

- Uses [MediaPipe](https://mediapipe.dev/) for face detection
- Uses [OpenCV](https://opencv.org/) for computer vision
- Uses [pretty_midi](https://github.com/craffel/pretty-midi) for MIDI generation
- Uses [FluidSynth](https://www.fluidsynth.org/) for audio synthesis
- Uses [GeneralUser GS](https://www.schristiancollins.com/generaluser.php) soundfont (optional)

