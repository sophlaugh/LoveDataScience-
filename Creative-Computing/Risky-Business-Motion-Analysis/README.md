# Risky Business: The Mathematics of Motion ❤️

**LoveDataScience | Creative Computing • Computer Vision • Python**

How do we turn an iconic dance into a mathematical experiment? This project extracts image-plane displacement from the supplied dance excerpt, superimposes the measurements on the footage, and uses those same measurements to build a velocity-vector visualization. A scrolling Python execution transcript and a synchronized audio waveform complete the 65.5-second video.

## What's in the final video?

- Large film window with color-coded arrows indicating the change in position of matched image features.
- A dynamic convex hull enclosing the matched feature points; it is not a human silhouette or estimated skeleton.
- A velocity diagram plotting the same vectors on numerical rings, scaled in original-source pixels per second.
- A scrolling Python transcript containing actual evaluated expressions and numerical results.
- A waveform and root-mean-square (RMS) amplitude calculated from the supplied soundtrack.

The clip is from *Risky Business* (1983), directed by Paul Brickman, with Tom Cruise as Joel Goodsen. Music: Bob Seger, “Old Time Rock and Roll.” The provided excerpt was credited to @our.80s.childhood. Source film and audio are not included in this repository. Use footage that you are authorized to use.

## Production workflow

### 1. Inspect and separate the input

The supplied excerpt is an 838 × 512 H.264 video at 30 frames per second, with 65.5 seconds of stereo AAC audio. FFmpeg decodes the video and creates a separate 12 kHz mono floating-point audio stream for analysis. The original compressed audio is preserved separately for the final export.

The original dance and final movie shot are retained. The TikTok graphic outro starts at 61.5 seconds, so the last movie frame is held until the supplied audio ends at 65.5 seconds. Motion measurements stop at 57 seconds, when the dancer is no longer the subject of the shot. Two localized image masks were used to keep the film window visually clean while credits were placed beneath it.

### 2. Make the footage computationally tractable

Each source frame is resized to 192 × 120 grayscale pixels and normalized to 0–1. The smaller working grid reduces computational cost; the final display uses the source RGB frames, not the grayscale working images. Each eligible output frame is compared to the frame three positions earlier, giving a 100 ms interval at 30 fps. This reduces sensitivity to repeated or nearly identical frames in the source.

### 3. Locate candidate features

Approximate dancer-region centers were manually sampled at one-second intervals. The program interpolates nearby centers and switches at larger changes. These anchors define a Gaussian region of interest; they do not claim to identify individual joints.

For every working-resolution pixel, compute a texture score from horizontal and vertical intensity gradients, and a local change score from frame differences. The actual candidate-selection score is:

$$S(x,y)=\sqrt{\operatorname{mean}(I_x^2+I_y^2)}\,\operatorname{mean}(|I_t-I_{t-3}|)\,G(x,y).$$

The local means use a 5 × 5 uniform filter. The Gaussian G weights the approximate dancer region. Low scores, unreliable margins and nearby duplicate candidates are suppressed. The algorithm examines up to 48 candidates, retains at most 17 valid matches, and resets its history at large interframe changes consistent with cuts.

### 4. Match patches using sparse optical flow

For each candidate, use a 7 × 7 pixel patch and search within ±8 working pixels of its position in the older frame. The similarity metric is zero-mean normalized cross-correlation (ZNCC):

$$r(A,B)=\frac{\sum_i(A_i-\bar A)(B_i-\bar B)}{\sqrt{\sum_i(A_i-\bar A)^2}\sqrt{\sum_i(B_i-\bar B)^2}}.$$

The code uses a small numerical stabilizer in the denominator and rejects low-texture patches. The highest-scoring patch identifies a candidate correspondence. A match must have correlation ≥ 0.78, return correlation ≥ 0.74, and return within 1.5 working pixels of its starting position in a reciprocal search. Displacements below 0.9 working pixels are excluded. Those thresholds are production heuristics, not measured probabilities or validated clinical accuracy.

### 5. Calculate displacement and velocity

For old and current patch positions p0 and p1, the source-pixel velocity is:

$$\mathbf v=\frac{(\mathbf p_1-\mathbf p_0)\odot(838/192,\ 512/120)}{0.1}.$$

For example, a match that moves three working pixels to the right and two down corresponds to approximately (130.94, 85.33) source pixels/s. Speed is the Euclidean norm; the visualization flips the image y-axis so up is positive in the velocity diagram. The displayed direction is the angle of the mean vector, which is distinct from the mean of individual angles.

The measurements are screen-space estimates. Camera movement, shadows, texture, compression, occlusion and perspective can affect them. No conversion into real-world meters/second, anatomical joint velocity or 3D motion is made.

### 6. Construct the on-screen geometry

The exact old and current matched positions drive the overlay arrows. With at least three non-collinear matched points, SciPy's ConvexHull calculates a polygon enclosing the current positions. The same measured vectors are plotted from a shared origin on the right. The rings adapt their numerical scale to the largest speed so small but genuine motion remains visible. The code reuses the same per-frame color assignments across the overlay and plot; colors are not persistent track identities across frames.

### 7. Show real calculations and the audio

Every five output frames, the renderer evaluates one of six Python expressions using the current frame data, such as:

```python
np.linalg.norm(vel, axis=1).mean()
np.degrees(np.arctan2(-vy, vx))
np.sqrt(np.mean(segment**2))
```

The expression and result are appended to a scrolling display and written to the execution transcript. It is a pre-rendered recording of actual calculations, not an interactive terminal on the social media platform. The supplied trace contains 393 expression/result pairs. The waveform plots a rolling portion of the decoded soundtrack; RMS represents audio amplitude, not beat detection or proof of motion-music synchronization.

### 8. Render and verify

Pillow composes the film window, measured overlays, velocity plot, waveform, terminal and credits at 1920 × 1080. FFmpeg encodes the images as H.264 and copies the original AAC audio stream with `-c:a copy`.

Verified final video: 1920 × 1080, 30 fps, 1,965 video frames, 65.5 s duration, 2,823 AAC packets/frames reported by ffprobe. Original and final compressed audio stream SHA-256 matched:

```
f5ed9479b1a70aa683b3a587b0f06eb77950230343c1e63b76409ca0906fd290
```

## What didn't work, and how we solved it

| Attempt | Observation | Resolution |
| --- | --- | --- |
| Frame-difference heatmap | Measured changing areas, but lacked directional motion information. | Use spatial feature correspondences. |
| Covariance ellipse | Described distribution and orientation of changes, not the dancer's precise movement; repeated frames could yield no measurable change. | Compare across three frames and plot individual displacement vectors. |
| Static code listing with bouncing cursor | The listing stayed fixed while only some values changed. | Evaluate expressions against the current data and scroll actual command/result pairs. |
| Driven double pendulum | A real simulation driven by motion/audio, but its trajectory was independent of the dance itself. | Remove it and plot only the measurements used in the film overlay. |
| Anatomical pose estimation | No validated model was available in this production environment. | Use patch-based sparse optical flow with reciprocal correspondence checks. |
| First optical-flow preview | Arrows were genuine but small; many values clustered near the plot center. | Use a labelled adaptive velocity scale and a convex hull of matched points. |

## Reproduce the project

The script is specific to the production excerpt (838 × 512, 30 fps, 65.5 seconds); another clip requires updating the dimensions, timeline, anchors, masks and credits. Install FFmpeg with its `removelogo` and libx264 filters/encoder, Python, and DejaVu Sans, DejaVu Sans Bold and DejaVu Sans Mono fonts. On systems with fonts in a different directory, set `DEJAVU_FONT_DIR` to that directory. Versions used in production: Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 and FFmpeg 7.1.5.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python prepare_assets.py
python -m unittest -v test_motion
python optical_flow_dance.py /path/to/authorized-original-clip.mp4
```

On Windows activate via `.venv\Scripts\activate` and set the font directory if needed. The generated MP4, preview PNGs and execution log appear beside the script. The mask preparer recreates the exact production masks from embedded data. Fonts are configurable for portability; the numerical method is unchanged. The rendered output can vary across environments because encoders, fonts and library builds can differ.

To verify audio preservation, run the same command on original and output, then compare hashes:

```bash
ffmpeg -v error -i input.mp4 -map 0:a:0 -c copy -f hash -hash sha256 -
ffmpeg -v error -i LoveDataScience_Risky_Business_Motion_Analysis.mp4 -map 0:a:0 -c copy -f hash -hash sha256 -
```

## Files

| File | Purpose |
| --- | --- |
| optical_flow_dance.py | Final optical-flow analysis, geometry, animation, console and rendering pipeline |
| dance_geometry_v3.py | Approximate dancer-region anchor data and interpolation |
| geometry.py | Drawing helpers and fonts |
| prepare_assets.py | Recreates the exact production mask files |
| requirements.txt | Python dependency versions |
| test_motion.py | Synthetic tests for known translation, reciprocal matching, flat/unchanging images |
| execution_trace.txt | Recorded final-render expression/result transcript |

The source code and tests are here for learning and reproducibility. The movie excerpt and soundtrack remain separate from the code.

Follow [@LoveDataScience](https://www.instagram.com/lovedatascience/) for more creative computing experiments.
