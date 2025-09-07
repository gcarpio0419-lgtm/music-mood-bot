import pretty_midi
import numpy as np
import random
from collections import deque

class EnhancedMelodyGenerator:
    def __init__(self):
        # Extended musical scales
        self.scales = {
            'major': [0, 2, 4, 5, 7, 9, 11],
            'minor': [0, 2, 3, 5, 7, 8, 10],
            'dorian': [0, 2, 3, 5, 7, 9, 10],  # Melancholy but not as dark as minor
            'blues': [0, 3, 5, 6, 7, 10],       # For sad/emotional moods
            'pentatonic': [0, 2, 4, 7, 9]       # Simple and uplifting
        }
        
        # Chord progressions for different moods
        self.chord_progressions = {
            'positive': [
                [0, 4, 7],   # I chord (C major)
                [5, 9, 0],   # vi chord (A minor)  
                [2, 5, 9],   # iii chord (E minor)
                [0, 4, 7]    # I chord (C major)
            ],
            'negative': [
                [0, 3, 7],   # i chord (C minor)
                [7, 10, 2],  # VI chord (Ab major)
                [5, 8, 0],   # iv chord (F minor)
                [0, 3, 7]    # i chord (C minor)
            ],
            'neutral': [
                [0, 4, 7],   # I chord
                [7, 11, 2],  # V chord
                [5, 9, 0],   # vi chord
                [0, 4, 7]    # I chord
            ]
        }
        
        # Rhythm patterns based on mood
        self.rhythm_patterns = {
            'positive': [0.25, 0.25, 0.5, 0.25, 0.25, 0.5],  # Energetic, shorter notes
            'negative': [1.0, 0.5, 1.0, 0.5],                 # Slower, longer notes
            'neutral': [0.5, 0.5, 0.5, 0.5]                   # Steady rhythm
        }

    def get_scale_for_mood(self, mood_params):
        """Choose appropriate scale based on mood"""
        mood = mood_params['mood']
        key_type = mood_params['key']
        
        if mood == 'positive':
            return self.scales['major'] if key_type == 'major' else self.scales['pentatonic']
        elif mood == 'negative':
            return self.scales['minor'] if key_type == 'minor' else self.scales['blues']
        else:
            return self.scales['dorian']

    def generate_chord_progression(self, mood_params, base_octave=4):
        """Generate chord progression based on mood"""
        mood = mood_params['mood']
        progression = self.chord_progressions.get(mood, self.chord_progressions['neutral'])
        
        chords = []
        for chord_notes in progression:
            chord = [note + (base_octave * 12) for note in chord_notes]
            chords.append(chord)
        
        return chords

    def generate_melody_line(self, scale, mood_params, duration=8):
        """Generate a more sophisticated melody"""
        mood = mood_params['mood']
        tempo = mood_params['tempo']
        
        # Choose rhythm pattern
        rhythm_pattern = self.rhythm_patterns.get(mood, self.rhythm_patterns['neutral'])
        
        notes = []
        current_time = 0.0
        total_beats = int(duration * 2)  # Assuming 2 beats per second at moderate tempo
        
        # Keep track of last few notes to create more musical phrases
        recent_notes = deque(maxlen=3)
        
        beat_count = 0
        while current_time < duration:
            # Choose note duration from rhythm pattern
            note_duration = rhythm_pattern[beat_count % len(rhythm_pattern)]
            
            # Adjust note duration based on tempo
            actual_duration = note_duration * (60.0 / tempo)
            
            # Choose note from scale with some musical logic
            if len(recent_notes) == 0:
                # First note - choose from lower part of scale
                note_offset = random.choice(scale[:4])
            else:
                # Create melodic movement
                last_note = recent_notes[-1]
                
                if mood == 'positive':
                    # More jumps and higher notes for positive mood
                    if random.random() < 0.7:  # 70% chance of moving up
                        available_notes = [n for n in scale if n > last_note - 12]
                    else:
                        available_notes = scale
                elif mood == 'negative':
                    # More descending movement for negative mood
                    if random.random() < 0.6:  # 60% chance of moving down
                        available_notes = [n for n in scale if n < last_note + 12]
                    else:
                        available_notes = scale
                else:
                    # Balanced movement for neutral
                    available_notes = scale
                
                if not available_notes:
                    available_notes = scale
                    
                note_offset = random.choice(available_notes)
            
            # Choose octave based on mood
            if mood == 'positive':
                base_octave = random.choice([4, 5, 5])  # Tend toward higher octaves
            elif mood == 'negative':
                base_octave = random.choice([3, 4, 4])  # Tend toward lower octaves
            else:
                base_octave = 4
                
            note_number = (base_octave * 12) + note_offset
            
            # Vary velocity based on mood
            if mood == 'positive':
                velocity = random.randint(80, 120)  # Louder, more dynamic
            elif mood == 'negative':
                velocity = random.randint(40, 80)   # Softer, more subdued
            else:
                velocity = random.randint(60, 100)  # Moderate
            
            note = pretty_midi.Note(
                velocity=velocity,
                pitch=note_number,
                start=current_time,
                end=current_time + actual_duration
            )
            
            notes.append(note)
            recent_notes.append(note_offset)
            current_time += actual_duration
            beat_count += 1
            
        return notes

    def generate_bass_line(self, chords, duration=8):
        """Generate a simple bass line"""
        bass_notes = []
        chord_duration = duration / len(chords)
        
        for i, chord in enumerate(chords):
            start_time = i * chord_duration
            # Use the root note of the chord, two octaves lower
            bass_note = chord[0] - 24
            
            note = pretty_midi.Note(
                velocity=70,
                pitch=bass_note,
                start=start_time,
                end=start_time + chord_duration
            )
            bass_notes.append(note)
            
        return bass_notes

    def generate_music(self, mood_params, duration=16):
        """Generate complete musical piece with melody, chords, and bass"""
        # Create MIDI object
        midi = pretty_midi.PrettyMIDI()
        
        # Get appropriate scale
        scale = self.get_scale_for_mood(mood_params)
        
        # Generate chord progression
        chords = self.generate_chord_progression(mood_params)
        
        # Create instruments
        melody_instrument = pretty_midi.Instrument(program=1, name="Piano Melody")
        chord_instrument = pretty_midi.Instrument(program=1, name="Piano Chords") 
        bass_instrument = pretty_midi.Instrument(program=32, name="Bass")  # Acoustic Bass
        
        # Generate melody
        melody_notes = self.generate_melody_line(scale, mood_params, duration)
        melody_instrument.notes.extend(melody_notes)
        
        # Generate chord accompaniment
        chord_duration = duration / len(chords)
        for i, chord in enumerate(chords):
            start_time = i * chord_duration
            
            for note_pitch in chord:
                chord_note = pretty_midi.Note(
                    velocity=50,  # Softer than melody
                    pitch=note_pitch + 48,  # Middle register
                    start=start_time,
                    end=start_time + chord_duration * 0.8  # Slightly shorter for articulation
                )
                chord_instrument.notes.append(chord_note)
        
        # Generate bass line
        bass_notes = self.generate_bass_line(chords, duration)
        bass_instrument.notes.extend(bass_notes)
        
        # Add instruments to MIDI
        midi.instruments.append(melody_instrument)
        midi.instruments.append(chord_instrument)
        midi.instruments.append(bass_instrument)
        
        return midi

    def add_drums(self, midi, mood_params, duration=16):
        """Add simple drum pattern"""
        drums = pretty_midi.Instrument(program=0, is_drum=True, name="Drums")
        
        # Drum sounds (MIDI drum map)
        kick_drum = 36
        snare_drum = 38
        hi_hat = 42
        
        beat_duration = 0.5  # Half second per beat
        beats_per_measure = 4
        
        mood = mood_params['mood']
        
        current_time = 0.0
        beat_count = 0
        
        while current_time < duration:
            # Kick drum pattern
            if beat_count % beats_per_measure in [0, 2]:  # On beats 1 and 3
                kick = pretty_midi.Note(
                    velocity=100,
                    pitch=kick_drum,
                    start=current_time,
                    end=current_time + 0.1
                )
                drums.notes.append(kick)
            
            # Snare drum pattern
            if beat_count % beats_per_measure in [1, 3]:  # On beats 2 and 4
                snare = pretty_midi.Note(
                    velocity=80,
                    pitch=snare_drum,
                    start=current_time,
                    end=current_time + 0.1
                )
                drums.notes.append(snare)
            
            # Hi-hat pattern (more active for positive moods)
            if mood == 'positive':
                hi_hat_note = pretty_midi.Note(
                    velocity=60,
                    pitch=hi_hat,
                    start=current_time,
                    end=current_time + 0.05
                )
                drums.notes.append(hi_hat_note)
            elif beat_count % 2 == 0:  # Every other beat for other moods
                hi_hat_note = pretty_midi.Note(
                    velocity=40,
                    pitch=hi_hat,
                    start=current_time,
                    end=current_time + 0.05
                )
                drums.notes.append(hi_hat_note)
            
            current_time += beat_duration
            beat_count += 1
        
        midi.instruments.append(drums)
        return midi