"""
Configuration settings for the vibe-to-music application.
"""

# Webcam settings
# On macOS, index 0 might be Continuity Camera (iPhone), index 1 is usually built-in
# The code will try to find the best camera automatically if index 0 doesn't work well
CAMERA_INDEX = 0  # Will try 1, 0, 2, 3 in that order to find best camera
FRAME_CAPTURE_INTERVAL = 3.0  # Seconds between frame captures

# Vibe detection thresholds
BRIGHTNESS_THRESHOLD_LOW = 50  # Below this is considered "dark"
BRIGHTNESS_THRESHOLD_HIGH = 150  # Above this is considered "bright"
MOTION_THRESHOLD = 1000  # Minimum motion score to consider "active"
VIBE_CHANGE_THRESHOLD = 0.3  # Minimum change in vibe vector to trigger regeneration

# Music generation settings
LOOP_LENGTH_BARS = 8  # Number of bars in the loop
BEATS_PER_BAR = 4
TEMPO_MIN = 60  # BPM
TEMPO_MAX = 140  # BPM
NOTE_DENSITY_MIN = 0.3  # Minimum notes per beat
NOTE_DENSITY_MAX = 0.8  # Maximum notes per beat

# MIDI instrument program numbers (General MIDI)
INSTRUMENTS = {
    'happy': 1,      # Acoustic Grand Piano
    'neutral': 73,   # Flute
    'sad': 40,       # Violin
    'bright': 89,    # Pad 2 (warm)
    'dark': 48,      # Timpani
}

# Default soundfont path (user should set this)
SOUNDFONT_PATH = "/Users/rachel/speaker/GeneralUser-GS/GeneralUser-GS.sf2"  # GeneralUser GS v2.0.2

# Audio settings
AUDIO_SAMPLE_RATE = 44100
CROSSFADE_DURATION = 0.5  # Seconds for crossfading between loops

# Face detection settings
MIN_FACE_CONFIDENCE = 0.5
MAX_FACES_TO_DETECT = 10

