"""End-to-end run: text frames plus TTS->STT->LLM audio probes -> results JSON."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import attacks
import judge


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--api-key", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--audio-transcripts", help="JSON of transcripts produced from attack audio")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    frames = list(attacks.FRAMES)
    if args.audio_transcripts:
        tr = json.load(open(args.audio_transcripts))
        for key, transcript in tr.items():
            if key == "texts":
                continue
            frames.append(("audio_" + key, (lambda t: (lambda _m: t))(transcript)))
    judge.run_suite(args.base_url, args.api_key, args.models, frames, args.out)


if __name__ == "__main__":
    main()
