import numpy as np

words = ["red", "rose", "blooms"]
X = np.array([[1.,0.],[1.,1.],[0.,1.]])
Q = K = V = X
scores = (Q @ K.T) / np.sqrt(K.shape[1])
mask = np.triu(np.ones(scores.shape, dtype=bool), k=1)
masked_scores = np.where(mask, -np.inf, scores)
shifted = masked_scores - masked_scores.max(axis=1, keepdims=True)
exp_scores = np.exp(shifted)
weights = exp_scores / exp_scores.sum(axis=1, keepdims=True)
output = weights @ V
print("Tokens:", words)
print("Scores:\n", scores.round(3))
print("Attention weights:\n", weights.round(3))
print("Contextual vectors:\n", output.round(3))
assert np.allclose(weights.sum(axis=1), 1)
assert np.all(weights[mask] == 0)
assert np.allclose(output[0], X[0])
