# The Math Behind AI
### Five projects to understand AI by building it from scratch
**LoveDataScience ♥** · [Online course](index.html) · [Workbook](workbook.ipynb) · [Project glossary](glossary.html)

Build a classifier, a model that assigns categories; an optimizer, a rule for
learning from gradients; an automatic differentiation engine, a tool that
calculates derivatives from operations; a causal attention decoder, a model
that predicts the next token using permitted context; and a diffusion
model, a learned process that generates samples from random noise. The projects are connected: learn how
predictions become losses, how gradients change parameters, how gradients flow
backward, how tokens exchange information, and how a network learns to reverse noise.

Every core algorithm is implemented in Python and NumPy, a numerical-array library; no scikit-learn, PyTorch,
TensorFlow, pretrained weights, external APIs, downloads, or GPU required.
Matplotlib, a plotting library, is used only to generate figures. All datasets
are synthetic, meaning that we generate them computationally. These
are transparent educational models, not production AI systems.

## Start here

If Python, NumPy or matrix multiplication is new to you, complete the [prerequisite lesson](prerequisites/index.html) and [practice workbook](prerequisites/workbook.ipynb) first.

Clone the repository, then open a terminal in the course folder.

```sh
cd AI/Math-Behind-AI
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell (instead): .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v test_course
python logistic.py
python optimize.py
python autograd.py
python attention.py
python diffusion.py
python render.py
```

Tested with Python 3 and the exact dependency versions in requirements.txt.
The renderer saves the reference chart and metrics into the ignored output/
directory. Training seeds are fixed, but floating-point differences across
BLAS implementations or architectures can produce different numerical results.
For reduced run time on some systems, set OPENBLAS_NUM_THREADS=1 before Python.
The optional [Jupyter workbook](workbook.ipynb) is an unexecuted student
template using the same modules; install JupyterLab separately if desired
(`python -m pip install jupyterlab`). Run it from this folder. Internet access
is needed only to install packages. The CI notebook job executes a fresh copy
using a Python 3 kernel; the committed template remains free of stale outputs.

## How to study

Read the online explanation, work through the hand calculation, then run the Python program. Each lab connects mathematical notation to a specific function and includes an experiment you can change. The [83-term glossary](glossary.html) defines vocabulary using concrete examples from the five projects. The [full notes](lessons.md) retain the complete equations and worked exercises.

## Curriculum and milestones

| Project | Build | Verify | Next experiment |
|---|---|---|---|
| [Logistic regression](lessons.md#1-logistic-regression) | Classify two clusters | Loss decreases, numerical gradients agree, held-out accuracy | Sweep decision thresholds |
| [Optimizers](lessons.md#2-optimizers) | GD, momentum and Adam | Compare final loss from the same start | Try an unstable step size |
| [Autograd](lessons.md#3-autograd) | Scalar reverse-mode engine | Hand derivatives and finite differences | Reuse a variable twice |
| [Self-attention](lessons.md#4-self-attention) | Train single-head causal next-token decoder | Causal mask and all parameter gradients | Alter a future token |
| [Diffusion](lessons.md#5-diffusion) | Train noise predictor, generate 2D hearts | Finite differences, falling training loss, reproducible sample | Change noise schedule or shape |

[Complete lessons, exercises and worked answers](lessons.md) ·
[Model declarations and reproducibility](DECLARATIONS.md) ·
[Reference metrics](metrics.json) · [Reference chart](results.svg)

## Verification record

The local reference run used NumPy 2.3.5 and Matplotlib 3.10.8.
14 automated tests passed in the reference run. The generated plots are derived
from the executable implementations. See metrics.json for measured results.
CI also regenerates the metrics on three operating systems and checks them
with `python verify_metrics.py`; these are seeded regression checks, not claims
of bit-identical numerical output or independent model benchmarks. The tolerances
are 0.5% relative (absolute floor 1e-8) for logistic/optimizer/decoder losses
and 3% relative for diffusion batch MSE. Accuracy, sample counts, generation
text and finiteness are checked exactly. The browser smoke job checks keyboard
controls and responsive widths for all five labs at 390 and 1280 pixels.
Hosted job conclusions must be checked before claiming that these checks passed.

* Logistic regression: training BCE 0.6931 → 0.1255; 95% accuracy on 80 held-out
  points from the same synthetic distribution.
* Optimizers: all three reduce the quadratic objective from 40.685;
  GD performs best at this particular step size and horizon.
* Autograd: L=49; derivatives (dw, dx, db)=(28,42,14).
* Attention: training-batch cross-entropy decreases from 2.0493 to 0.01034;
  greedy generation reproduces the small repeating training sequence.
* Diffusion: 12,000 updates, mean training MSE over the first/last 100 steps
  0.4199 → 0.2774; 1,200 finite generated points. The picture shows a learned,
  imperfect distribution, not recovery of particular original data.

## Research references

- Kingma & Ba, [Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980).
- Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762).
- Ho, Jain & Abbeel, [Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2006.11239).

Our implementations are original educational implementations of the published
mathematics. No figures or source code from the papers are reproduced.
