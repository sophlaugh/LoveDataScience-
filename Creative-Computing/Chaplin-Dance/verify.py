"""Check streams, durations, decoded audio signal and original video specifications."""
import json
import subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
FILES = (
    ("LoveDataScience_The_Algorithm_of_a_Dance_Original_Piano.mp4", "aac"),
    ("LoveDataScience_The_Algorithm_of_a_Dance_QuickTime.mov", "pcm_s16le"),
)
for name, audio_codec in FILES:
    path = ROOT / name
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                                "-show_format", "-of", "json", str(path)]))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert (v["width"], v["height"]) == (1080, 1920), name
    assert v["r_frame_rate"] == "24/1", name
    assert v["codec_name"] == "h264" and a["codec_name"] == audio_codec, name
    assert int(a["sample_rate"]) == 44100 and a["channels"] == 2, name
    assert abs(float(info["format"]["duration"]) - 26) < .1, name
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-vn",
                                   "-f", "f32le", "-ac", "2", "-ar", "44100", "-"])
    pcm = np.frombuffer(raw, np.float32)
    peak = float(np.max(np.abs(pcm)))
    rms = float(np.sqrt(np.mean(pcm**2)))
    assert .01 < rms < .6 and .1 < peak < 1, (name, rms, peak)
    print(f"PASS {name}: 1080x1920, 24 fps, 26 s, {audio_codec}, "
          f"RMS={20*np.log10(rms):.1f} dBFS, peak={20*np.log10(peak):.1f} dBFS")
