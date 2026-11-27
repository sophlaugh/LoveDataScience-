# A Curve Without an End

## The mathematics of a torus knot

A hands-on LoveDataScience Python lesson. The original silent animation uses a (2,3) torus knot, 43,200 surface points, helical filaments, and moving sparks, with computed perspective and lighting.

**[Read or download the free illustrated PDF guide](LoveDataScience_A_Curve_Without_an_End.pdf)** · **[View the complete Python source](render.py)**

The guide includes the equations, installation instructions, full source listing, and experiments.

### Reproduce the animation

Install Python 3 (tested with 3.12), FFmpeg (available on PATH), and DejaVu Sans Mono and Serif fonts. The original script uses `/usr/share/fonts/truetype/dejavu/`; on macOS or Windows, change `fontpath` in `render.py` to the folder containing the DejaVu font files.

```bash
python -m pip install -r requirements.txt
python render.py --preview
python render.py
```

The preview produces two still PNGs. The full render produces a silent 1080 × 1920 MP4, 18 seconds at 30 fps. Rendering time depends on your computer.

### Explore

Change the major radius R, minor radius r, or the two coprime winding integers together in the coordinate equations. Observe how geometry changes.

Follow [@lovedatascience](https://www.instagram.com/lovedatascience/) and share what you create. ❤️
