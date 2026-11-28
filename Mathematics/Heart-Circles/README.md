# A Heart Made of Circles

How eight rotating vectors trace one familiar shape.

## What is moving?

Imagine a chain of arrows. Each arrow rotates around the tip of the previous one. Every arrow has a fixed length, a starting angle, and a signed rotation rate. The final tip draws a continuous curve. In this example the curve is a heart.

## From coordinates to frequencies

The curve uses x(t) = 16 sin³(t) and y(t) = 13 cos(t) − 5 cos(2t) − 2 cos(3t) − cos(4t). Write z(t) = x(t) + i y(t). Euler’s identity rewrites each sine and cosine as a combination of complex exponentials. Only frequencies ±1, ±2, ±3, ±4 have nonzero coefficients. Each coefficient specifies a rotating vector.

## Computing the coefficients

Sample one period at N equally spaced times, excluding the duplicate final endpoint. The discrete Fourier transform returns coefficients C[k] = sum(z[j] exp(−2πijk/N))/N. With 1,024 uniform samples, the eight terms reconstruct this particular analytic curve to floating-point tolerance. The code checks the maximum error is below 10⁻¹⁰.

## Try it yourself

Run the supplied renderer and change the heart formula or remove the smallest terms. Increasing sample count alone does not add frequencies to this analytic shape. For a hand-drawn curve, sampling density and truncating coefficients affect reconstruction quality. Compare the original and reconstructed points before rendering.

## What this teaches

Fourier analysis decomposes periodic signals into frequencies. The animation is an exact finite-series example, not a claim that eight circles can represent every possible picture. Related ideas appear in signal processing, audio analysis and scientific imaging.

## Reproduce

From repository root: `python -m pip install numpy Pillow`; install FFmpeg; set `LDS_FONT_DIR` to the DejaVu font directory if required; run `python render_pilots.py heart`.

No historical audio is used. The score is newly synthesized. The historical lesson uses an attributed NIST web reproduction, letterboxed and resampled for the modern experiment.

## References
- Derivation: Euler identity and trigonometric expansion
