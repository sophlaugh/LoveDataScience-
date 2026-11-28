# Implementation and validation declarations

This original course contains five educational Python implementations and
synthetic data only. Public research citations identify mathematical
provenance; no third-party model weights, proprietary datasets or copied
paper figures are included. The code performs real training for logistic
regression, the causal decoder and diffusion. Optimizer trajectories use
explicit gradients on a known objective, and the autograd engine demonstrates
scalar reverse-mode differentiation.

All numerical findings refer to the specific seeded demonstrations. No
benchmark against production models, generalization claim for the decoder,
or diffusion image-quality metric is claimed. The decoder's corpus is a
repeating exercise, and its loss is measured on training-domain windows.
Diffusion generation starts from new random noise, not the original points.
Its DDPM-style reverse transition uses a learned noise estimate and a fixed
posterior-variance formula; it approximates the reverse conditional rather than
providing exact marginal reversal or calibrated uncertainty.
Reference training losses are stochastic batch averages, not held-out scores.
The reference chart shows the imperfect learned distribution, without
post-processing points into a heart.

The included tests check extreme-sigmoid stability, finite differences,
held-out synthetic classification, optimizer progress, exact and shared-node
derivatives, causal masking, decoder parameter gradients, noise corruption,
diffusion parameter gradients, training progress and repeatable finite samples.
These tests do not guarantee correctness on arbitrary inputs or all platforms.
Dependencies are pinned to the reference local versions. Generated output
can vary with CPU and numerical libraries. Default execution is CPU-only.
No network calls occur during experiments.

The branch adds a separate course and read-only CI; existing historical
and creative computing source files are untouched. The existing production
homepage is unchanged until a reviewed navigation integration is appropriate.
