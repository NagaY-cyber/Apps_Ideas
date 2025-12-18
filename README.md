# AI-Assisted Music Generator

This is a tiny reference project that shows how a simple Markov chain can be used to generate melodies in C major and render them to audio with nothing but Python's standard library. The `generate_music.py` script produces a short melody, turns it into a sine-wave performance, and exports the result to a WAV file.

## Requirements

- Python 3.9+ (any recent CPython build will do)

## How it works

1. A Markov chain encodes how likely each note in the C major scale is to follow another note.
2. The script walks the chain for the requested number of steps to build a melody.
3. Every note is synthesized as a sine wave with a tiny envelope and stitched together.
4. The resulting PCM data is written to a 16-bit mono WAV file.

## Usage

```bash
python3 generate_music.py --length 40 --output output.wav
```

Optional flags:

- `--length` – number of notes to generate (defaults to 32).
- `--seed` – set for deterministic runs.
- `--output` – path for the WAV file (defaults to `output.wav`).

After running the script you will find the audio file in the project directory. Feel free to open it in any media player or import it into a DAW to continue experimenting.
