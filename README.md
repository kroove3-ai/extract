# MIDI Rhythm Mapper

A Python script that maps notes from one monophonic MIDI file onto the rhythmic pattern of another.

## Description

This tool takes two monophonic MIDI files:
- **MIDI A**: Provides the rhythmic pattern (note start and end times)
- **MIDI B**: Provides the note sequence (pitch, velocity, channel)

The output is a new MIDI file containing the pitches from B played with the rhythm from A.

## Requirements

- Python 3.10 or higher
- mido library

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python map_midi_rhythm.py --input_a fileA.mid --input_b fileB.mid --output out.mid
```

### Arguments

- `--input_a`: Path to MIDI file A (provides rhythm pattern)
- `--input_b`: Path to MIDI file B (provides note pitches)
- `--output`: Path to output MIDI file

## How It Works

1. **Extract Notes from B**: Reads track 0 of MIDI B and extracts the sequence of notes (pitch, velocity, channel)
2. **Extract Rhythm from A**: Reads track 0 of MIDI A and extracts the start and end times of each note
3. **Map Notes to Rhythm**: Combines each note from B with the timing from A
4. **Handle Note Count Mismatch**: If the files have different numbers of notes, only the minimum count is used. Excess notes are ignored without warnings.
5. **Generate Output**: Creates a new MIDI file with B's pitches using A's rhythm

## Assumptions

- Both MIDI files are monophonic (only one note plays at a time per track)
- Only track 0 is processed from each file
- Notes are processed in their natural order of appearance

## Example

If MIDI A has notes with timings:
- Note 1: starts at 0, ends at 480 ticks
- Note 2: starts at 480, ends at 960 ticks
- Note 3: starts at 960, ends at 1440 ticks

And MIDI B has notes:
- C4 (60) with velocity 100
- D4 (62) with velocity 90
- E4 (64) with velocity 110

The output will have:
- C4 starting at 0, ending at 480 ticks
- D4 starting at 480, ending at 960 ticks
- E4 starting at 960, ending at 1440 ticks

## License

This project is provided as-is for educational and creative purposes.
