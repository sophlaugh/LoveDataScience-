# When Pictures Became Numbers

A 1957 photograph and the beginnings of digital image processing.

## The historical experiment

In 1957, Russell Kirsch and colleagues at the National Bureau of Standards (now NIST) connected a rotating-drum scanner to the SEAC computer. An early scan depicted Kirsch’s three-month-old son, Walden. NIST identifies it as the first digital image made on a computer. It measured 176 × 176 pixels, or 30,976 sample positions.

## Sampling: where do we measure?

A digital image is a grid of values. Spatial resolution describes the number of sample positions, not their precision. In our demonstration, we resample the NIST web reproduction into 12, 24, 64 or 176 square cells per side. A small grid loses fine detail. The rectangular archive reproduction is letterboxed, not stretched.

## Quantization: what value do we store?

Quantization maps an intensity to one of a finite number of allowed values. Two levels can represent black and white. Sixteen levels require four bits per sample, and 256 require eight. Our illustrative 176 × 176 eight-bit matrix would use 30,976 bytes before encoding overhead. This is not a claim about the original scanner’s encoding.

## Try it yourself

Use the supplied Python renderer to change the grid size and grayscale levels independently. Hold the grid fixed while changing levels, then hold levels fixed while changing the grid. Notice that spatial detail and intensity detail are different properties.

## Why it changed computing

Turning pictures into numerical data made them available to computation: comparison, filtering, enhancement and storage. Today the same general concepts are important in digital cameras, scientific imaging and computer vision. Our video is a modern experiment using the archived scan, not a reconstruction of the historical hardware.

## Reproduce

From repository root: `python -m pip install numpy Pillow`; install FFmpeg; set `LDS_FONT_DIR` to the DejaVu font directory if required; run `python render_pilots.py pixels`.

No historical audio is used. The score is newly synthesized. The historical lesson uses an attributed NIST web reproduction, letterboxed and resampled for the modern experiment.

## References
- [NIST: First Digital Image](https://www.nist.gov/mathematics-statistics/first-digital-image)
- [Kirsch et al.: 1957 technical paper](https://www.nist.gov/publications/experiments-processing-pictorial-information-digital-computer)
- [NIST use of information policy](https://www.nist.gov/copyrights-disclaimers)
