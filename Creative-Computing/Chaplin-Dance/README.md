# The Algorithm of a Dance
**LoveDataScience · Cinema through code · Creative computing**

A reproducible 26-second computational interpretation of the bread-roll dance in Charlie Chaplin's original 1925 silent film *The Gold Rush*. The large picture is an ASCII luminance rendering of actual archival frames. The small television inset displays the same frame. The original piano accompaniment is a newly composed, programmatic score; no Instagram soundtrack or later Chaplin recording is embedded.

**[Read the online lesson](https://sophlaugh.github.io/LoveDataScience-/Creative-Computing/Chaplin-Dance/) · [Open the illustrated PDF guide](LoveDataScience_The_Algorithm_of_a_Dance.pdf)**

## What this experiment demonstrates

The movement is the input. The program decodes the same 624 frames at 24 frames per second into two parallel visual representations; the score uses measured frame-to-frame motion to select dynamic accents. It is a compact example of sampling, digital image processing, signal analysis, musical event scheduling, synthesis, and multimedia integration.

`render.py` contains the complete visual algorithm, `compose.py` the complete original note sequence and synthesis implementation, `build.py` the end-to-end build, and `verify.py` the output checks. No model API, proprietary editing service, or GPU is required.

For the complete computational definitions, assumptions and source disclosures, see [Technical declarations](DECLARATIONS.md).

## Reproduce the video

The reference environment was Linux with Python 3.12+ (Python 3.12 or newer recommended), FFmpeg 7.1.5, FluidSynth 2.x (shared library), TimGM6mb General MIDI SoundFont and DejaVu TrueType fonts. The exact Python library versions are in requirements.txt.

On Debian/Ubuntu, install the system tools:

```bash
sudo apt-get update
sudo apt-get install python3 python3-venv curl ffmpeg libfluidsynth3 timgm6mb-soundfont fonts-dejavu-core
git clone https://github.com/sophlaugh/LoveDataScience-.git
cd LoveDataScience-/Creative-Computing/Chaplin-Dance
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
```

On other platforms, install equivalent FFmpeg, FluidSynth, SoundFont and fonts; set LDS_FONT_DIR to the directory containing the DejaVu TTF files, LDS_SOUNDFONT to the path of TimGM6mb.sf2 (or an alternative General MIDI SoundFont), and FLUIDSYNTH_LIB to the shared library if automatic discovery fails. FFmpeg must be on PATH. Alternative fonts, SoundFonts and encoder versions may change output bytes. This project was tested on Linux, not macOS or Windows.

The first run downloads an approximately 302 MiB archival file; the SHA-256 checksum is checked before extraction. Use `python build.py --source /path/to/source.webm` to use a previously downloaded identical copy. Use `python build.py --preview` to produce five preview images and the WAV without rendering a full movie. Once an excerpt exists, `python build.py --reuse-excerpt` avoids re-downloading/extracting it.

No archival video binaries, SoundFont files, fonts or output videos are bundled in this folder; the build obtains or uses the dependencies above. Generated files are ignored by Git.

## Outputs

| File | Purpose |
| --- | --- |
| `excerpt.mp4` | 26-second silent source excerpt, 480 × 360, 24 fps |
| `silent_render.mp4` | LoveDataScience ASCII rendering and archival inset, 1080 × 1920 |
| `LoveDataScience_Original_Ragtime.wav` | Original piano score, stereo PCM, 44.1 kHz |
| `LoveDataScience_The_Algorithm_of_a_Dance_Original_Piano.mp4` | H.264 video and AAC-LC stereo audio |
| `LoveDataScience_The_Algorithm_of_a_Dance_QuickTime.mov` | Same H.264 video plus uncompressed PCM stereo audio |
| `LoveDataScience_Original_Piano_Soundtrack.mp3` | Standalone music for listening or editing |
| `preview_*.png` | Five rendered preview frames |

Run `python verify.py` to check the two audiovisual masters for duration, dimensions, frame rate, audio encoding, channels, nonzero decoded signal, RMS and peak level. If a social app preview plays silently, download the master and open it in a separate player; the standalone MP3 is useful for testing. Verification of the streams does not establish how any particular mobile app will play them.

## Attribution and use

Historical film: Charles Chaplin, *The Gold Rush* (1925), United Artists. Source: [Wikimedia Commons archival copy](https://commons.wikimedia.org/wiki/File:The_Gold_Rush_(1925).webm). The original 1925 US film is in the US public domain; later restorations, scores and other versions can have separate rights. Outside the United States, local rules may differ. This build uses the original archival images, removes any existing audio, and adds an independent composition. No affiliation with the Chaplin estate is implied.

The new musical cue was generated for LoveDataScience using a General MIDI piano instrument supplied by the separately installed TimGM6mb SoundFont. The software and SoundFont have their own licensing terms. See DECLARATIONS.md for third-party notices and scope. No new blanket license is assigned to this project here; consult the repository's license if present and the respective third-party terms for redistribution.

Follow [@lovedatascience](https://www.instagram.com/lovedatascience/). Let's learn and create together! ❤️
