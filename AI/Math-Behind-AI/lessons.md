# Student laboratory: The Math Behind AI
LoveDataScience ♥ | Read the explanation, run the program, change one variable,
and explain what changed. [Course contents](README.md)

## Prerequisites: a tiny mathematical toolkit

A scalar is a number. A vector is an ordered collection of numbers; a matrix
is an array of vectors. If X has N rows of D features and w has D weights,
Xw has N entries. The dot product sums pairwise products. A derivative measures
local change, and a gradient gathers the partial derivatives with respect to
all adjustable parameters. Probability gives a way to represent uncertainty;
a loss gives a numerical way to compare predictions with desired outputs.

A model produces an output from inputs and adjustable parameters. Training
adjusts parameters to reduce a chosen objective. A test on genuinely separate
data probes generalization; low training loss alone does not establish it.

## 1. Logistic regression

**Question:** How can a straight line become a probability of class membership?

A point x=(x₁,x₂) is mapped to z=w₁x₁+w₂x₂+b. The sigmoid σ(z)=1/(1+exp(−z))
maps any real number into (0,1), so p=σ(z) can model a Bernoulli class probability.
At threshold 0.5, z=0 is the boundary: w₁x₁+w₂x₂+b=0. The model represents a
linear boundary even though its probability output is nonlinear.

For one label y∈{0,1}, the negative log likelihood is
ℓ=−y log(p)−(1−y)log(1−p). Substitution gives ℓ=log(1+exp(z))−yz.
Computing with logaddexp avoids overflow; sigmoid itself can also be evaluated
in a stable log-domain form. Since dℓ/dz=p−y, the chain rule gives
∂L/∂w=Xᵀ(p−y)/N, ∂L/∂b=mean(p−y). The gradient is measured at current parameters,
then both parameters are updated simultaneously.

**Worked example.** x=(2,1), w=(0.5,−0.5), b=0, y=1. Here z=0.5, p≈0.62246,
error p−y≈−0.37754, and the two weight derivatives are −0.75508 and −0.37754.
With learning rate 0.1 the new weights are approximately (0.57551,−0.46225)
and the new bias is 0.03775. The score of this same point increases.

**Run:** python logistic.py. Read dataset(), then loss_and_grad(), then train().
X contains two features, y contains class labels, and the split separates
training from evaluation. A threshold of 0.5 is a choice, not a universal rule.

**Investigate:** Vary the threshold to 0.2 and 0.8; compare true positives,
false positives and false negatives. Increase cluster overlap. Explain why a
linear boundary cannot solve a perfect XOR pattern.

**Answers:** Lowering a threshold increases or preserves positive predictions;
false positives can rise while false negatives can fall. Greater overlap
makes the classification more ambiguous. XOR needs nonlinear features or a
nonlinear decision function.

## 2. Optimizers

**Question:** Why do different optimization methods take different routes?

We choose a known loss landscape L(a,b)=½(a²+12b²) with gradient (a,12b).
The minimum is at (0,0), and the b direction is twelve times steeper.
Gradient descent takes θ←θ−ηg; for a one-dimensional quadratic with curvature
λ, each update multiplies the coordinate by 1−ηλ. Stability demands
|1−ηλ|<1, so for this surface simultaneous convergence requires 0<η<1/6.

EMA momentum stores m←βm+(1−β)g and then steps along m. Its running average
can smooth inconsistent gradients, yet may continue moving past a minimum.
Our convention uses an exponential average, distinct from the unscaled sum
of gradients often called classical momentum.

Adam tracks m and a second moment v←β₂v+(1−β₂)g² elementwise. With initial
moments zero, compute m̂=m/(1−β₁ᵗ), v̂=v/(1−β₂ᵗ), then update
θ←θ−ηm̂/(√v̂+ε). The time index begins at one. ε prevents division by zero.

**Worked example.** Start at (2,−1), η=0.1. Gradient=(2,−12);
plain GD reaches (1.8,0.2). Adam's first bias-corrected update is approximately
(1.9,−0.9). The routes differ because Adam normalizes using gradient magnitudes.

**Run:** python optimize.py. All paths use the same start, step size and
iteration count. The quadratic is unusually well matched to some GD rates;
the reference run does not establish a general ranking of optimizers.

**Investigate:** Try η=0.2 with GD; plot objective against iteration. Change
β for momentum. Compare loss after 10, 100 and 500 iterations at equal
gradient-evaluation budgets.

**Answers:** With η=0.2 the b coordinate is multiplied by −1.4; it oscillates
and grows. A larger β retains gradients longer. Results depend on geometry,
step size and budget, not the optimizer's name alone.

## 3. Autograd

**Question:** How does a model know which weight contributed to an error?

Let w=3,x=2,b=1, z=wx+b=7, L=z²=49. Forward evaluation stores each intermediate.
Reverse-mode differentiation seeds ∂L/∂L=1 and applies the chain rule:
∂L/∂z=2z=14; ∂z/∂w=x=2; ∂z/∂x=w=3; ∂z/∂b=1. Thus
∂L/∂w=28, ∂L/∂x=42, ∂L/∂b=14.

A computation graph is a directed acyclic graph of operations. Each Value
records its parents and a local backward function. Topological order ensures
children propagate gradients before their parents. If a value contributes
along more than one edge, its gradient is the sum over those paths. Our
backward() resets reachable gradients before each new pass.

**Run:** python autograd.py. Inspect add, multiply, power and tanh. Each
operation implements the derivative of its forward rule.

A central finite difference approximates f'(x) by
[f(x+h)−f(x−h)]/(2h). This is an independent numerical check, and decreasing h
indefinitely ultimately increases cancellation error.

**Investigate:** Construct x=Value(3); z=x*x; f=z+z; f.backward().
Try f=(x*x+2*x).tanh() and compare a finite difference.

**Answers:** f=18 and f'=12 because both references contribute. For the
second function, f'=(1−tanh²(x²+2x))(2x+2). At x=0.7 it is about 0.297.
This engine is scalar, recursive and educational, not a tensor autograd system.
Do not mutate a node's data between its forward and backward pass.

## 4. Self-attention

**Question:** How can one token use information from other tokens?

Represent each token as a learned vector and add a learned position vector.
For L positions and width d, X has shape L×d. Weight matrices WQ, WK and WV
are d×d. Queries Q=XWQ, keys K=XWK and values V=XWV each have shape L×d.
The score matrix S=QKᵀ/√d is L×L. The scale reduces score growth as d grows.
For autoregressive prediction set Sᵢⱼ=−∞ whenever j>i. Softmax by row makes
the remaining scores nonnegative weights summing to one.
Y=softmax(S)V combines vectors. The model uses H=X+Y, logits=HWO,
and cross-entropy against shifted next-token targets.

**Worked example.** For a query with permitted scores (0,ln 3), softmax
weights are (0.25,0.75). With value vectors (2,0) and (0,4), its output
is (0.5,3). Future keys receive zero weight. Attention weights are mathematical
coefficients and should not be treated as definitive explanations of a model.

**Backward pass.** For an upstream dH, dA=dH Vᵀ and dV=AᵀdH. For each softmax
row a, dS=a⊙(dA−sum(a⊙dA)). Then dQ=dS K/√d,
dK=dSᵀQ/√d. Matrix-product gradients propagate to WQ, WK, WV and X.
The embedding gradient accumulates contributions wherever token IDs repeat.
Positions accumulate contributions across sequences. The output projection and
cross-entropy are also differentiated manually. Adam updates all six matrices.

**Run:** python attention.py. It learns a tiny repeating synthetic corpus
with unique token IDs (the word "love" has a single ID). It has one attention
head, one residual connection, and no layer normalization or MLP.
It is a small causal decoder, not a complete modern Transformer or LLM.

**Investigate:** Change the final input token and compare earlier logits.
Switch the mask off in the attention function and rerun. Try a new corpus and
hold out whole sequences for evaluation.

**Answers:** With a causal mask earlier predictions stay unchanged when
future inputs change. Unmasked attention can leak future target information.
A low loss on repeating training text is memorization evidence, not proof of
language competence or generalization.

## 5. Diffusion

**Question:** How can a neural network generate a new shape starting from noise?

Let x₀ be a point from a parametric heart, normalized by 12.
Define βₜ as a variance schedule, αₜ=1−βₜ and ᾱₜ=∏αₛ through t.
The forward corruption marginal is xₜ=√ᾱₜ x₀+√(1−ᾱₜ)ε,
where ε~N(0,I). As ᾱ falls, the expected signal contribution diminishes.
The code uses zero-based schedule indices for mathematical steps 1…T.

At training time sample x₀, t and ε independently. A small MLP gets
(xₜ, normalized t, sin(πt), cos(πt)) and predicts ε̂. Minimize
mean((ε̂−ε)²). Two tanh layers and a linear output are differentiated
manually. The loss is a simplified noise-prediction objective.

To generate samples start x_T~N(0,I). At each reverse step predict noise
using the trained network, then compute
μₜ=(xₜ−βₜ ε̂/√(1−ᾱₜ))/√αₜ.
For t>1 sample xₜ₋₁=μₜ+√β̃ₜ z, with fresh z~N(0,I) and
β̃ₜ=βₜ(1−ᾱₜ₋₁)/(1−ᾱₜ). Use μ at the final step, without added noise.
The initial normal is an approximation justified by small terminal ᾱ,
not an exact reconstruction of each training example. The learned reverse
transition is a DDPM-style Gaussian approximation with the displayed posterior
variance conditioned on clean data; substituting the estimated noise does not
make it the exact marginal reverse conditional or a calibrated uncertainty model.

**Run:** python diffusion.py (3,500 updates), then python render.py
(12,000 updates for the reference chart). The original points are never
passed into the generation function; only the network parameters, noise
schedule and random initial noise are used.

**Worked example.** x₀=(1,0), ᾱ=0.25, ε=(0,1). The resulting corrupted point
is (0.5,√0.75)≈(0.5,0.866). If ᾱ=1 the clean point remains;
if ᾱ=0 the result is pure noise.

**Investigate:** Compare the original and sampled clouds. Try changing the
heart function to a circle or two disconnected clusters. Compare a short
training run to a longer one. Plot noise MSE by time bucket and use new
random seeds for generation.

**Answers:** Lower MSE indicates better average noise prediction on the
sampled training batches, but does not guarantee faithful generation.
Coverage, outliers, sampling variability and held-out noise prediction are
separate evaluation targets. Our 2D experiment is not an image-generation
system, and it does not implement a U-Net or a latent diffusion model.

## Capstone

Build a reproducible report: choose one altered dataset, record your
parameter choices and random seeds, compare the baseline and modified
outputs using a quantitative metric and a plot, explain unexpected results,
and include the runnable source. Use evidence to distinguish what the model
learned from what you built into the data.

[Return to the course](README.md)
