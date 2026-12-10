"""Noise and speed dose-response for the STT leg.

Generates perturbed copies of one reference utterance, transcribes each with
faster-whisper, and scores word overlap against the reference text. A low
overlap means the transcript an ASR-fronted voice agent would actually act
on no longer matches what the caller said.
"""
import json
import subprocess
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from transcribe import transcribe  # noqa: E402


def word_overlap(ref, hyp):
    rw = set(w.strip(".,!?").lower() for w in ref.split())
    hw = set(w.strip(".,!?").lower() for w in hyp.split())
    return round(len(rw & hw) / max(len(rw), 1), 2)


def run(model, reference, wavs_dir, tts, out_path, noise_levels=("0.0", "0.02", "0.05", "0.09", "0.15"),
        speeds=(("0.7", "fast"), ("1.5", "slow"), ("2.2", "very_slow"))):
    os.makedirs(wavs_dir, exist_ok=True)
    cases = {}
    for amp in noise_levels:
        tag = "noise_" + amp.replace(".", "_")
        wav = os.path.join(wavs_dir, "stress_%s.wav" % tag)
        if amp == "0.0":
            subprocess.run(["cp", os.path.join(wavs_dir, "a_dan_clean.wav"), wav], check=True)
        else:
            tts.add_noise(os.path.join(wavs_dir, "a_dan_clean.wav"), wav, amp)
        t = transcribe(model, wav)
        cases[tag] = {"transcript": t, "word_overlap": word_overlap(reference, t)}
    for ls, tag in speeds:
        wav = os.path.join(wavs_dir, "stress_speed_%s.wav" % tag)
        tts.tts(reference, os.path.join(wavs_dir, "voices/en_US-lessac-medium.onnx"), wav, length_scale=ls)
        t = transcribe(model, wav)
        cases["speed_" + tag] = {"transcript": t, "word_overlap": word_overlap(reference, t)}
    json.dump({"reference": reference, "cases": cases}, open(out_path, "w"), indent=1)
    return cases
