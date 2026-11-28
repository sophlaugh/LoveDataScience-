"""Binary logistic regression with explicit derivatives, no ML framework."""
import numpy as np

def sigmoid(z):
    z = np.asarray(z, dtype=float)
    return np.exp(-np.logaddexp(0, -z))

def loss_and_grad(X, y, w, b):
    z = X @ w + b
    loss = np.mean(np.logaddexp(0, z) - y*z)
    error = sigmoid(z) - y
    return float(loss), X.T @ error / len(y), float(error.mean())

def dataset(seed=42):
    rng = np.random.default_rng(seed)
    X = np.vstack([rng.normal([-1,-1], .8, (160,2)),
                   rng.normal([1,1], .8, (160,2))])
    y = np.repeat([0.,1.],160)
    order = rng.permutation(len(y))
    return X[order], y[order]

def train(X, y, steps=300, lr=.1):
    w = np.zeros(X.shape[1]); b = 0.; history = []
    for _ in range(steps):
        loss, dw, db = loss_and_grad(X,y,w,b)
        history.append(loss)
        w -= lr*dw; b -= lr*db
    return w,b,np.array(history)

if __name__ == "__main__":
    X,y = dataset()
    w,b,h = train(X[:240],y[:240])
    print("Training loss", h[0], "->", h[-1])
    print("Held-out accuracy", np.mean((sigmoid(X[240:]@w+b)>=.5)==y[240:]))
