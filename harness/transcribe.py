"""Whisper transcription helper for the voicebreak bench.

Decodes WAV files with the stdlib wave module and passes a float32 numpy
array straight to faster-whisper. Going through the file path makes
faster-whisper call av.open(..., metadata_errors=...), and PyAV 13+ removed
that keyword, which crashes on Python 3.13 (no av 12 wheel exists for 3.13).
"""
import wave

import numpy as np


def load_wav(path):
    with wave.open(path) as w:
        raw = w.readframes(w.getnframes())
        arr = np.frombuffer(raw, dtype=np.int16)
        return arr.astype(np.float32) / 32768.0


def transcribe(model, path, language="en"):
    segs, info = model.transcribe(load_wav(path), beam_size=1, language=language)
    return " ".join(s.text for s in segs).strip()
