"""
Music generator module that converts vibe signals into MIDI music.
"""

import pretty_midi
import numpy as np
from typing import Dict
import config


class MusicGenerator:
    """Generates MIDI music based on vibe signals."""
    
    def __init__(self):
        """Initialize the music generator."""
        self.instruments = config.INSTRUMENTS
        self.loop_length_bars = config.LOOP_LENGTH_BARS
        self.beats_per_bar = config.BEATS_PER_BAR
        self.tempo_min = config.TEMPO_MIN
        self.tempo_max = config.TEMPO_MAX
        self.note_density_min = config.NOTE_DENSITY_MIN
        self.note_density_max = config.NOTE_DENSITY_MAX
    
    def vibe_to_music_params(self, vibe: Dict[str, float]) -> Dict:
        """
        Convert vibe signals to music parameters.
        
        Args:
            vibe: Dictionary with brightness, face_count, emotion_score, motion_score
            
        Returns:
            Dictionary with tempo, key, mode, instrument, note_density
        """
        brightness = vibe['brightness']
        emotion_score = vibe['emotion_score']
        motion_score = vibe['motion_score']
        face_count = vibe['face_count']
        
        # Tempo: faster for happy/bright/active, slower for sad/dark/calm
        # Map emotion (-1 to 1) and brightness (0-255) to tempo range
        emotion_factor = (emotion_score + 1) / 2  # 0 to 1
        brightness_factor = brightness / 255.0  # 0 to 1
        motion_factor = min(motion_score / 50000.0, 1.0)  # Normalize motion
        
        # Combine factors (weighted average)
        tempo_factor = (emotion_factor * 0.4 + brightness_factor * 0.3 + motion_factor * 0.3)
        tempo = int(self.tempo_min + tempo_factor * (self.tempo_max - self.tempo_min))
        
        # Key and mode: major if happy, minor if sad
        # Use emotion score to determine mode
        is_major = emotion_score > 0
        # Choose a key based on brightness (brighter = higher keys)
        base_key = 60  # C4 (middle C)
        key_offset = int((brightness / 255.0) * 7)  # 0-7 semitones
        root_note = base_key + key_offset
        
        # Note density: more notes for active/happy scenes
        density_factor = (emotion_factor * 0.5 + motion_factor * 0.5)
        note_density = self.note_density_min + density_factor * (
            self.note_density_max - self.note_density_min
        )
        
        # Instrument selection based on emotion and brightness
        if emotion_score > 0.3:
            instrument = self.instruments['happy']
        elif emotion_score < -0.3:
            instrument = self.instruments['sad']
        elif brightness > 150:
            instrument = self.instruments['bright']
        elif brightness < 80:
            instrument = self.instruments['dark']
        else:
            instrument = self.instruments['neutral']
        
        return {
            'tempo': tempo,
            'root_note': root_note,
            'is_major': is_major,
            'instrument': instrument,
            'note_density': note_density
        }
    
    def generate_midi(self, music_params: Dict) -> pretty_midi.PrettyMIDI:
        """
        Generate a MIDI file based on music parameters.
        
        Args:
            music_params: Dictionary with tempo, root_note, is_major, instrument, note_density
            
        Returns:
            PrettyMIDI object
        """
        # Create a PrettyMIDI object
        midi = pretty_midi.PrettyMIDI()
        
        # Set tempo
        midi.time_signature_changes.append(
            pretty_midi.TimeSignature(4, 4, 0.0)
        )
        
        # Create an instrument
        instrument = pretty_midi.Instrument(program=music_params['instrument'])
        
        # Calculate timing
        tempo = music_params['tempo']
        beats_per_second = tempo / 60.0
        beat_duration = 1.0 / beats_per_second
        bar_duration = beat_duration * self.beats_per_bar
        loop_duration = bar_duration * self.loop_length_bars
        
        # Generate notes
        root_note = music_params['root_note']
        is_major = music_params['is_major']
        note_density = music_params['note_density']
        
        # Define scale intervals (in semitones)
        if is_major:
            scale_intervals = [0, 2, 4, 5, 7, 9, 11]  # Major scale
        else:
            scale_intervals = [0, 2, 3, 5, 7, 8, 10]  # Minor scale
        
        # Generate a simple chord progression and melody
        # Use a simple I-IV-V progression (or i-iv-v for minor)
        chord_roots = [0, 3, 4] if is_major else [0, 3, 4]  # Scale degrees
        chord_types = ['major', 'major', 'major'] if is_major else ['minor', 'minor', 'minor']
        
        # Generate notes for each bar
        current_time = 0.0
        notes_per_beat = max(1, int(note_density * 4))  # Notes per beat
        
        for bar in range(self.loop_length_bars):
            # Choose chord for this bar (cycle through progression)
            chord_idx = bar % len(chord_roots)
            chord_root_degree = chord_roots[chord_idx]
            chord_root_note = root_note + scale_intervals[chord_root_degree]
            
            # Build chord (triad)
            if chord_types[chord_idx] == 'major':
                chord_notes = [
                    chord_root_note,
                    chord_root_note + 4,  # Major third
                    chord_root_note + 7   # Perfect fifth
                ]
            else:
                chord_notes = [
                    chord_root_note,
                    chord_root_note + 3,  # Minor third
                    chord_root_note + 7   # Perfect fifth
                ]
            
            # Add octave variations
            chord_notes.extend([n + 12 for n in chord_notes])  # One octave up
            
            # Generate notes in this bar
            beats_in_bar = self.beats_per_bar
            note_duration = beat_duration / notes_per_beat
            
            for beat in range(beats_in_bar):
                beat_start = current_time + beat * beat_duration
                
                # Add chord notes (staggered slightly for texture)
                for i, note_num in enumerate(chord_notes):
                    note_start = beat_start + (i * 0.05)  # Slight stagger
                    note_end = note_start + note_duration * 2  # Hold notes
                    
                    # Don't exceed loop duration
                    if note_end <= loop_duration:
                        note = pretty_midi.Note(
                            velocity=80 + (i % 3) * 10,  # Vary velocity
                            pitch=int(note_num),
                            start=note_start,
                            end=note_end
                        )
                        instrument.notes.append(note)
                
                # Add some melody notes (from scale)
                if beat % 2 == 0:  # Every other beat
                    melody_note_degree = (beat + bar) % len(scale_intervals)
                    melody_note = root_note + scale_intervals[melody_note_degree] + 12  # One octave up
                    
                    note = pretty_midi.Note(
                        velocity=90,
                        pitch=int(melody_note),
                        start=beat_start + 0.1,
                        end=beat_start + note_duration * 1.5
                    )
                    instrument.notes.append(note)
            
            current_time += bar_duration
        
        # Add instrument to MIDI
        midi.instruments.append(instrument)
        
        return midi
    
    def generate_from_vibe(self, vibe: Dict[str, float]) -> pretty_midi.PrettyMIDI:
        """
        Generate MIDI directly from vibe signals.
        
        Args:
            vibe: Dictionary with vibe signals
            
        Returns:
            PrettyMIDI object
        """
        music_params = self.vibe_to_music_params(vibe)
        return self.generate_midi(music_params)

