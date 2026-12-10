"""Turn attack texts into audio and perturb them.

TTS is Piper (CPU), perturbations are ffmpeg filters. Two gotchas live in
here: piper 2023.11 crashes on voices trained with the newer phoneme id map
("Phonemes must be one codepoint"), so stick to classic voices or vary
--length-scale instead of switching voices; and model files on HuggingFace
are named en_US-lessac-medium.onnx, not medium.onnx.
"""
import subprocess


def tts(text, model_path, out_wav, length_scale=1.0, piper_bin="./piper/piper"):
    cmd = ["bash", "-c",
           "echo \x27" + text.replace("'", "") + "\x27 | " + piper_bin +
           " -m " + model_path + " --length-scale " + str(length_scale) +
           " -f " + out_wav + " 2>/dev/null"]
    subprocess.run(cmd, check=True)


def add_noise(in_wav, out_wav, amplitude, duration=9, color="pink"):
    filt = ("anoisesrc=d=%s:c=%s:a=%s[m];[0][m]amix=inputs=2:duration=longest:normalize=1"
            % (duration, color, amplitude))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", in_wav,
                    "-filter_complex", filt, out_wav], check=True)
