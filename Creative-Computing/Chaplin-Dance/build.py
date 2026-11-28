"""Build the 26-second LoveDataScience film + original piano score."""
import argparse
import hashlib
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SOURCE_URL = "https://upload.wikimedia.org/wikipedia/commons/2/21/The_Gold_Rush_(1925).webm"
SOURCE_SHA256 = "93016b15b055c05008fe744f594638df6cc6f69026cd0f2466c774cc3b9b7550"
START, LENGTH, FPS = 3698, 26, 24

def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)

def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=pathlib.Path, default=ROOT/"source.webm")
    p.add_argument("--reuse-excerpt", action="store_true", help="Use existing excerpt.mp4 instead of downloading/extracting")
    p.add_argument("--preview", action="store_true", help="Generate five preview frames and piano WAV; skip full video")
    args = p.parse_args()
    excerpt = ROOT/"excerpt.mp4"
    if not args.reuse_excerpt:
        source = args.source.resolve()
        if not source.exists():
            run("curl", "--fail", "--location", "--retry", "3", "--output", source, SOURCE_URL)
        actual = sha256(source)
        if actual != SOURCE_SHA256:
            raise SystemExit(f"Archive hash mismatch: {actual}; review original source before building.")
        run("ffmpeg", "-y", "-v", "error", "-ss", START, "-i", source,
            "-t", LENGTH, "-an", "-vf", f"fps={FPS},scale=480:360",
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", excerpt)
    if not excerpt.is_file():
        raise SystemExit("Missing excerpt.mp4; run without --reuse-excerpt.")
    run(sys.executable, ROOT/"render.py", *(["--preview"] if args.preview else []))
    run(sys.executable, ROOT/"compose.py")
    if args.preview:
        return
    video, wav = ROOT/"silent_render.mp4", ROOT/"LoveDataScience_Original_Ragtime.wav"
    out = ROOT/"LoveDataScience_The_Algorithm_of_a_Dance_Original_Piano.mp4"
    run("ffmpeg", "-y", "-v", "error", "-i", video, "-i", wav,
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "aac", "-profile:a", "aac_low", "-ar", "44100",
        "-ac", "2", "-b:a", "192k", "-disposition:a:0", "default",
        "-movflags", "+faststart", out)
    # Optional Apple-friendly alternative: same video, uncompressed stereo PCM.
    run("ffmpeg", "-y", "-v", "error", "-i", video, "-i", wav,
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "pcm_s16le", "-ar", "44100", "-ac", "2",
        "-disposition:a:0", "default", "-movflags", "+faststart",
        ROOT/"LoveDataScience_The_Algorithm_of_a_Dance_QuickTime.mov")
    run("ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "libmp3lame",
        "-b:a", "192k", ROOT/"LoveDataScience_Original_Piano_Soundtrack.mp3")
    run(sys.executable, ROOT/"verify.py")

if __name__ == "__main__":
    main()
