#!/usr/bin/env python3
"""Simple Markov-chain melody generator that writes a WAV file using stdlib only."""

import argparse
import math
import random
import wave
from array import array
from typing import Dict, List

SAMPLE_RATE = 44_100
NOTE_DURATION = 0.45  # seconds per note
ATTACK_TIME = 0.02
RELEASE_TIME = 0.08
VOLUME = 0.6

# Frequencies for a one-octave C major scale (MIDI octave 4).
NOTE_FREQUENCIES: Dict[str, float] = {
    "C4": 261.63,
    "D4": 293.66,
    "E4": 329.63,
    "F4": 349.23,
    "G4": 392.00,
    "A4": 440.00,
    "B4": 493.88,
    "C5": 523.25,
}

# Markov chain that encodes the probability of jumping from one note to the next.
MARKOV_CHAIN: Dict[str, Dict[str, float]] = {
    "C4": {"D4": 0.2, "E4": 0.3, "G4": 0.2, "C5": 0.3},
    "D4": {"E4": 0.25, "F4": 0.25, "A4": 0.25, "B4": 0.25},
    "E4": {"C4": 0.15, "F4": 0.25, "G4": 0.3, "A4": 0.3},
    "F4": {"D4": 0.3, "E4": 0.2, "A4": 0.3, "C5": 0.2},
    "G4": {"C4": 0.3, "E4": 0.2, "F4": 0.2, "B4": 0.3},
    "A4": {"D4": 0.3, "E4": 0.3, "F4": 0.2, "C5": 0.2},
    "B4": {"C4": 0.25, "E4": 0.25, "G4": 0.25, "C5": 0.25},
    "C5": {"C4": 0.3, "E4": 0.2, "F4": 0.2, "G4": 0.3},
}

DEFAULT_START_NOTE = "C4"

def weighted_choice(options: Dict[str, float]) -> str:
    """Pick a note from the probability map."""
    pick = random.random()
    cumulative = 0.0
    for note, probability in options.items():
        cumulative += probability
        if pick <= cumulative:
            return note
    return next(iter(options))

def generate_melody(length: int, start_note: str = DEFAULT_START_NOTE) -> List[str]:
    """Generate a melody as a list of note names."""
    if start_note not in NOTE_FREQUENCIES:
        raise ValueError(f"Unknown start note: {start_note}")

    melody = [start_note]
    current = start_note
    for _ in range(length - 1):
        transitions = MARKOV_CHAIN.get(current, MARKOV_CHAIN[DEFAULT_START_NOTE])
        current = weighted_choice(transitions)
        melody.append(current)
    return melody

def synthesize_melody(melody: List[str], output_path: str) -> None:
    """Render the melody to a 16-bit WAV file."""
    frames = array("h")
    for note in melody:
        frequency = NOTE_FREQUENCIES[note]
        note_samples = _synthesize_note(frequency)
        frames.extend(note_samples)

    with wave.open(output_path, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(frames.tobytes())

def _synthesize_note(frequency: float) -> array:
    """Synthesize a single note using a sine wave and a basic ADSR envelope."""
    total_samples = int(NOTE_DURATION * SAMPLE_RATE)
    attack_samples = max(1, int(ATTACK_TIME * SAMPLE_RATE))
    release_samples = max(1, int(RELEASE_TIME * SAMPLE_RATE))
    sustain_start = attack_samples
    sustain_end = max(sustain_start, total_samples - release_samples)

    samples = array("h")
    for i in range(total_samples):
        t = i / SAMPLE_RATE
        envelope = 1.0
        if i < attack_samples:
            envelope = i / attack_samples
        elif i > sustain_end:
            envelope = max(0.0, (total_samples - i) / release_samples)

        value = VOLUME * envelope * math.sin(2 * math.pi * frequency * t)
        samples.append(int(value * 32767))
    return samples

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a simple Markov-chain melody in C major.")
    parser.add_argument("--length", type=int, default=32, help="Number of notes to generate (default: 32)")
    parser.add_argument("--seed", type=int, default=None, help="Optional random seed for reproducibility")
    parser.add_argument("--output", default="output.wav", help="Path for the generated WAV file")
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    if args.seed is not None:
        random.seed(args.seed)

    melody = generate_melody(args.length)
    synthesize_melody(melody, args.output)
    print(f"Generated melody with {len(melody)} notes -> {args.output}")

if __name__ == "__main__":
    main()
