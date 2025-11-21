# System Architecture

## Overview

Vibe-to-Music is a real-time music generation system that analyzes room atmosphere through webcam input and generates ambient MIDI music that matches the detected "vibe."

## System Components

### 1. Main Application (`main.py`)

**Purpose**: Orchestrates the entire application flow

**Responsibilities**:
- Initializes all components (vibe detector, music generator, player)
- Manages the main event loop
- Handles keyboard input ('r' to regenerate, 'q' to quit)
- Coordinates vibe detection → music generation → playback pipeline
- Logs vibe information and music parameters to console

**Key Classes**:
- `VibeToMusicApp`: Main application controller

**Flow**:
1. Setup: Initialize camera, vibe detector, music generator, MIDI player
2. Loop: Capture frame → extract vibe → check if changed → generate/play music
3. Cleanup: Release camera, stop audio playback

---

### 2. Vibe Detector (`vibe_detector.py`)

**Purpose**: Extracts "vibe signals" from webcam frames

**Responsibilities**:
- Webcam capture and frame management
- Face detection (count and location)
- Emotion estimation (happy/sad score)
- Brightness calculation
- Motion detection (frame difference)
- Vibe change detection (compares current vs. previous vibe)

**Key Classes**:
- `VibeDetector`: Main detector class

**Technologies**:
- **OpenCV**: Webcam capture, image processing, motion detection
- **MediaPipe**: Face detection and face mesh for emotion estimation

**Vibe Signals**:
- `brightness`: 0-255 (average frame luminance)
- `face_count`: Number of detected faces
- `emotion_score`: -1 (sad) to +1 (happy)
- `motion_score`: Motion amount (frame difference sum)

**Camera Selection**:
- Automatically tries multiple camera indices (1, 0, 2, 3)
- Prefers built-in webcam over Continuity Camera (iPhone)
- Falls back gracefully if camera unavailable

---

### 3. Music Generator (`music_generator.py`)

**Purpose**: Converts vibe signals into MIDI music

**Responsibilities**:
- Maps vibe signals to music parameters
- Generates MIDI files using procedural algorithms
- Creates looping 8-bar compositions

**Key Classes**:
- `MusicGenerator`: Music generation engine

**Technologies**:
- **pretty_midi**: MIDI file creation and manipulation

**Music Parameters** (derived from vibe):
- **Tempo**: 60-140 BPM (faster for happy/bright/active)
- **Key**: Based on brightness (brighter = higher keys)
- **Mode**: Major (happy) or Minor (sad)
- **Instrument**: Selected based on emotion and brightness
- **Note Density**: 0.3-0.8 notes per beat (more for active scenes)

**Generation Algorithm**:
1. Convert vibe to music parameters
2. Generate chord progression (I-IV-V for major, i-iv-v for minor)
3. Create chord voicings with octave variations
4. Add melodic lines following scale patterns
5. Apply note density for rhythmic variation
6. Generate 8-bar loop with proper timing

---

### 4. MIDI Player (`player.py`)

**Purpose**: Renders MIDI to audio and plays it

**Responsibilities**:
- Loads and manages soundfont files
- Renders MIDI to audio using FluidSynth
- Handles looping playback
- Manages audio process lifecycle
- Cleans up temporary MIDI files

**Key Classes**:
- `MIDIPlayer`: Audio playback manager

**Technologies**:
- **FluidSynth**: MIDI synthesis and audio rendering
- **pretty_midi**: MIDI file handling

**Features**:
- Automatic soundfont detection (checks common paths)
- Cross-platform audio driver selection (CoreAudio/ALSA/DSound)
- Looping playback with background thread
- Graceful cleanup on stop/exit

---

### 5. Configuration (`config.py`)

**Purpose**: Centralized configuration management

**Settings**:
- Camera index and capture interval
- Vibe detection thresholds
- Music generation parameters (tempo range, loop length, instruments)
- Soundfont path
- Audio settings

---

## Data Flow

```
Webcam Frame
    ↓
VibeDetector.extract_vibe()
    ↓
Vibe Dictionary {
    brightness: float,
    face_count: float,
    emotion_score: float,
    motion_score: float
}
    ↓
VibeDetector.vibe_changed() → Check if significant change
    ↓ (if changed)
MusicGenerator.vibe_to_music_params()
    ↓
Music Parameters {
    tempo: int,
    root_note: int,
    is_major: bool,
    instrument: int,
    note_density: float
}
    ↓
MusicGenerator.generate_midi()
    ↓
PrettyMIDI Object
    ↓
MIDIPlayer.play_midi()
    ↓
FluidSynth Process → Audio Output
```

## Key Design Decisions

### 1. No Image Storage
- Frames are processed in memory and immediately discarded
- Only vibe signals (numeric values) are logged
- Privacy-first design

### 2. Procedural Music Generation
- Simple, deterministic algorithms
- No ML models required
- Fast generation (<1 second)
- Predictable results

### 3. Looping Playback
- Music regenerates only when vibe changes significantly
- Smooth transitions between loops
- Background thread for continuous playback

### 4. Camera Auto-Selection
- Tries multiple camera indices automatically
- Prefers built-in over external cameras
- User-configurable via config.py

### 5. Simple Emotion Detection
- Heuristic-based (mouth curvature, eye openness)
- Fast and lightweight
- Not ML-based (no training required)
- Good enough for proof-of-concept

## Dependencies

### Python Packages
- `opencv-python`: Computer vision and webcam
- `mediapipe`: Face detection and analysis
- `numpy`: Numerical operations
- `pretty-midi`: MIDI generation

### System Requirements
- **FluidSynth**: MIDI synthesis (installed via Homebrew/apt)
- **Soundfont**: .sf2 file (GeneralUser GS or FluidR3_GM)
- **Webcam**: Built-in or external camera
- **Python 3.8+**: Runtime environment

## Extension Points

### Easy to Extend
1. **Additional Vibe Signals**: Add new detectors in `vibe_detector.py`
2. **Music Styles**: Modify `music_generator.py` to add new generation algorithms
3. **Instruments**: Update `config.py` INSTRUMENTS dictionary
4. **Thresholds**: Adjust detection sensitivity in `config.py`

### Future Enhancements
- ML-based emotion detection (replace heuristics)
- Multiple music generation algorithms (selectable)
- Audio effects and filters
- GUI interface
- Recording/playback of generated music
- Network streaming
- Multiple camera support

## Performance Characteristics

- **Frame Capture**: ~30ms per frame
- **Vibe Extraction**: ~100-200ms (depends on face count)
- **Music Generation**: ~50-100ms
- **MIDI Playback Start**: ~200ms (FluidSynth initialization)
- **Total Loop Time**: ~3 seconds (configurable)

## Error Handling

- **Camera Failure**: Graceful error message, app exits
- **Soundfont Missing**: Clear error with setup instructions
- **FluidSynth Not Found**: Helpful error message
- **Frame Capture Failure**: Retries with warning
- **Keyboard Interrupt**: Clean shutdown

## Testing Strategy

Currently manual testing:
- Run app and verify camera access
- Test vibe detection with different lighting/faces
- Verify music generation and playback
- Test keyboard controls ('r', 'q')
- Verify cleanup on exit

Future: Could add unit tests for:
- Vibe signal extraction
- Music parameter conversion
- MIDI generation algorithms

