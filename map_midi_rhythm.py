#!/usr/bin/env python3
"""
MIDI Rhythm Mapping Script

Maps notes from a monophonic MIDI file B onto the rhythmic pattern 
(start and end times) of a monophonic MIDI file A.
"""

import argparse
import sys
from typing import List, Tuple
import mido


def extract_notes_from_midi(midi_file: str) -> List[Tuple[int, int, int]]:
    """
    Extract note sequence from track 0 of a MIDI file.
    
    Args:
        midi_file: Path to the MIDI file
        
    Returns:
        List of tuples (pitch, velocity, channel) in order of appearance
    """
    try:
        mid = mido.MidiFile(midi_file)
    except Exception as e:
        print(f"Error reading MIDI file {midi_file}: {e}", file=sys.stderr)
        sys.exit(1)
    
    if len(mid.tracks) == 0:
        print(f"Error: MIDI file {midi_file} has no tracks", file=sys.stderr)
        sys.exit(1)
    
    track = mid.tracks[0]
    notes = []
    
    for msg in track:
        if msg.type == 'note_on' and msg.velocity > 0:
            notes.append((msg.note, msg.velocity, msg.channel))
    
    return notes


def extract_rhythm_from_midi(midi_file: str) -> List[Tuple[float, float]]:
    """
    Extract rhythm pattern (start and end times) from track 0 of a MIDI file.
    
    Args:
        midi_file: Path to the MIDI file
        
    Returns:
        List of tuples (start_time, end_time) in ticks for each note
    """
    try:
        mid = mido.MidiFile(midi_file)
    except Exception as e:
        print(f"Error reading MIDI file {midi_file}: {e}", file=sys.stderr)
        sys.exit(1)
    
    if len(mid.tracks) == 0:
        print(f"Error: MIDI file {midi_file} has no tracks", file=sys.stderr)
        sys.exit(1)
    
    track = mid.tracks[0]
    rhythm = []
    current_time = 0
    active_notes = {}  # note -> start_time
    
    for msg in track:
        current_time += msg.time
        
        if msg.type == 'note_on' and msg.velocity > 0:
            # Note starts
            active_notes[msg.note] = current_time
        elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
            # Note ends
            if msg.note in active_notes:
                start_time = active_notes[msg.note]
                end_time = current_time
                rhythm.append((start_time, end_time))
                del active_notes[msg.note]
    
    # Close any notes that are still active at the end of the track
    for note, start_time in active_notes.items():
        rhythm.append((start_time, current_time))
    
    return rhythm


def map_midi_rhythm(input_a: str, input_b: str, output: str):
    """
    Map notes from MIDI B onto the rhythm pattern of MIDI A.
    
    Args:
        input_a: Path to MIDI file A (provides rhythm pattern)
        input_b: Path to MIDI file B (provides note pitches)
        output: Path to output MIDI file
    """
    # Extract notes from B (pitch, velocity, channel)
    notes_b = extract_notes_from_midi(input_b)
    
    # Extract rhythm from A (start_time, end_time)
    rhythm_a = extract_rhythm_from_midi(input_a)
    
    # Read MIDI A to get metadata (tempo, time signature, etc.)
    try:
        mid_a = mido.MidiFile(input_a)
    except Exception as e:
        print(f"Error reading MIDI file {input_a}: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Create output MIDI file
    mid_out = mido.MidiFile(ticks_per_beat=mid_a.ticks_per_beat)
    track_out = mido.MidiTrack()
    mid_out.tracks.append(track_out)
    
    # Copy meta messages from track 0 of MIDI A (tempo, time signature, etc.)
    for msg in mid_a.tracks[0]:
        if msg.is_meta and msg.type not in ['end_of_track']:
            track_out.append(msg.copy())
    
    # Determine how many notes to map (minimum of both)
    num_notes = min(len(notes_b), len(rhythm_a))
    
    # Create events for the mapped notes
    events = []
    for i in range(num_notes):
        pitch, velocity, channel = notes_b[i]
        start_time, end_time = rhythm_a[i]
        
        # Add note_on event
        events.append((start_time, 'note_on', pitch, velocity, channel))
        # Add note_off event
        events.append((end_time, 'note_off', pitch, 0, channel))
    
    # Sort events by time
    events.sort(key=lambda x: x[0])
    
    # Convert absolute times to delta times and add to track
    current_time = 0
    for event in events:
        abs_time, msg_type, note, velocity, channel = event
        delta_time = int(abs_time - current_time)
        
        if msg_type == 'note_on':
            track_out.append(mido.Message('note_on', note=note, velocity=velocity, 
                                         channel=channel, time=delta_time))
        else:  # note_off
            track_out.append(mido.Message('note_off', note=note, velocity=velocity, 
                                         channel=channel, time=delta_time))
        
        current_time = abs_time
    
    # Add end of track message
    track_out.append(mido.MetaMessage('end_of_track', time=0))
    
    # Save output file
    try:
        mid_out.save(output)
        print(f"Successfully created {output}")
    except Exception as e:
        print(f"Error saving MIDI file {output}: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Map notes from MIDI B onto the rhythmic pattern of MIDI A'
    )
    parser.add_argument('--input_a', required=True, 
                       help='Path to MIDI file A (provides rhythm pattern)')
    parser.add_argument('--input_b', required=True,
                       help='Path to MIDI file B (provides note pitches)')
    parser.add_argument('--output', required=True,
                       help='Path to output MIDI file')
    
    args = parser.parse_args()
    
    map_midi_rhythm(args.input_a, args.input_b, args.output)


if __name__ == '__main__':
    main()
