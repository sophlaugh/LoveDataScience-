# Computational declarations and reproducibility record

## Source and integrity

- Work: *The Gold Rush* (1925), written and directed by Charlie Chaplin, distributed by United Artists. This project uses the bread-roll dance from the particular Wikimedia Commons file linked below, not the later narrated or scored edition.
- Source page: https://commons.wikimedia.org/wiki/File:The_Gold_Rush_(1925).webm
- Source bytes: https://upload.wikimedia.org/wikipedia/commons/2/21/The_Gold_Rush_(1925).webm
- Archive SHA-256: `93016b15b055c05008fe744f594638df6cc6f69026cd0f2466c774cc3b9b7550`.
- Selected interval: 01:01:38 through 01:02:04 (start 3,698 seconds, duration 26 seconds).
- Source excerpt extracted with FFmpeg, H.264 CRF 16, fast preset, 480 × 360, 24 fps, no audio.
- Reference excerpt SHA-256: `12fb1143c55458804064d6c117b96bd144b4ee2ea295c435e5985547d07f36cc`. On the reference environment, the reconstructed excerpt was byte-identical.
- Reference score WAV SHA-256: `f9df9bb228f10c9b5080a8f89bfc316829c30bc8b9259e4f483ae51924627404`. Regenerated WAV was byte-identical on the reference environment.

## Visual algorithm

The original excerpt is decoded to 624 grayscale frames. An image is a two-dimensional array of intensities. The code crops the region with x coordinates [80, 458) and y coordinates [27, 355) to center the performer and rolls.

For pixel coordinates (x,y) and time t, define I(t,x,y) as the grayscale luminance in [0,255]. Every fifth frame contributes to a background reference R(x,y), calculated as the 45th percentile over that temporal sample. The motion term is

```
M = clip(abs(I - R) / 38, 0, 1)
C = clip((I - GaussianBlur(I, radius=5)) / 65, -0.3, 0.85)
S = clip((max(I - 8, 0) / 235)^0.62 + 0.28*C, 0, 1)
```

The focus mask uses a high-order exponential centered on the performance. A separate localized mask increases contrast around the rolls and forks; a table mask reduces static texture near the bottom. The precise masks and gains are in render.py. Combining the terms yields a bounded luminance-derived signal. Pillow downsamples this field to 102 columns × 63 rows, using box resampling. The character ramp is a fixed ten-symbol sequence from space to @. Glyph density index is

```
index = clip(round(max(v - 0.035, 0)^0.70 * (len(ramp) - 1)), 0, len(ramp)-1)
```

with each cell rendered using a 9 × 13 pixel monospace glyph. Cyan and gold are synthetic colors, blended as a function of cell intensity; the soft glow layer is a Gaussian blur of the colored glyph image. The full portrait is 1080 × 1920. The archival inset is drawn from the same decoded frame, so rendering is time-aligned by construction; no optical-flow interpolation, generative reconstruction or pose tracking is performed.

## Music algorithm

The score is a newly authored harmonic and melodic event table, not a transcription of Chaplin's own music or a commercial recording. Motion is measured independently from the image-processing stage:

1. Resize the same clip to 240 × 180 at 24 fps; select y=[105,157), x=[75,200).
2. For adjacent frames I_t and I_(t-1), calculate mean absolute pixel difference over that region. Smooth the result with a Savitzky-Golay filter (window 7, polynomial order 2).
3. Detect peaks with minimum separation 6 frames and prominence 1.3. The observed pulse in the early dance is approximately one-third second; strong autocorrelation also occurs near 0.667 and 1.333 seconds. This motivated the fixed beat period of 1/3 second (180 quarter notes per minute, or a 90 BPM half-time feel) and 0.23-second phase.
4. Schedule 19 four-beat bars. Each bar contains a declared bass note, chord voicing and melody of MIDI pitches, onsets and durations. A low bass alternates with clipped chords to produce a stride-like accompaniment. Melody notes near detected peaks (within 0.075 seconds) receive a velocity boost. The score has a pickup and final chord.
5. Sort note-on and note-off events by sample position; for ties, note-off precedes note-on. Use FluidSynth's offline float renderer and General MIDI program 1 (Bright Acoustic Piano) at 44,100 samples per second. Normalize peak magnitude to 0.83, fade the last 0.16 seconds, and write signed 16-bit stereo PCM.

The actual note table is in compose.py; the reference build schedules 283 notes. This is a hand-composed, algorithmically rendered accompaniment with motion-conditioned dynamics. It is not an automatic reconstruction of the dancer's motives or music; note pitches and harmonic structure were authored explicitly, and the fixed tempo does not guarantee that every individual foot movement is synchronized. The sound is synthesized from sampled piano instrument data, not a physical piano recording made for the project.

## Multimedia encoding and verification

FFmpeg assembles the same visual stream and the new 26-second score. The MP4 contains H.264 video, YUV 4:2:0, 1080 × 1920, 24 fps and AAC-LC stereo 44.1 kHz; the QuickTime alternative uses PCM signed 16-bit LE stereo. No online music service is required. The optional MP3 provides a separate listening file.

verify.py decodes the complete audio streams as float PCM and checks signal amplitude and output specifications. The thresholds detect a missing/silent or obviously clipped track; they are not a perceptual listening test. Device playback still depends on the player. Both reference exports passed the decoded-stream checks: 1080 × 1920 at 24 fps for 26 seconds, with stereo audio measuring −15.4 dBFS RMS and −1.6 dBFS peak. Standalone MP3 and QuickTime exports provide alternate playback paths; no device-specific playback compatibility is claimed.

## Dependencies and third-party notices

- Python, NumPy, SciPy, Pillow: numerical arrays, Savitzky-Golay smoothing/peak detection and image rendering; see their respective license terms.
- FFmpeg: decoding, encoding and muxing; see https://ffmpeg.org/legal.html.
- FluidSynth: offline SoundFont synthesizer; see https://www.fluidsynth.org/.
- TimGM6mb.sf2: Tim Brechbill (2004) and David Bolton (2010). Debian's timgm6mb-soundfont copyright notice identifies GPL-2 and describes the sample origins. The binary is installed separately, not redistributed by this project: https://packages.debian.org/stable/timgm6mb-soundfont and https://www.gnu.org/licenses/old-licenses/gpl-2.0.html.
- DejaVu fonts: separately installed, not redistributed here; https://dejavu-fonts.github.io/.
- Film: original 1925 United Artists motion picture, archival source above. Different restorations, later film versions and modern soundtracks can have separate copyright. No Serge K recording or composition is used.

## Scope, limitations and experimental adaptations

This is an educational creative-computing demonstration. It does not claim to measure skeletal motion, identify intent, reproduce the original historical piano score, or operate as a general-purpose automatic soundtrack composer. Fixed crop, masks, gain values, peak thresholds and tempo were selected specifically for the chosen excerpt. Try varying the ramp, reference percentile, crop, tempo, chord voicings, sample rate or accent tolerance and comparing results. Changing the crop or source may require revisiting the motion signal and beat estimate.

The project is published with its complete source files and repeatable build instructions; the archival input and third-party binaries are deliberately excluded. Exact output bytes depend on the source checksum, dependency versions, system libraries, fonts, SoundFont, encoding and platform. See README.md for commands and output inventory.
