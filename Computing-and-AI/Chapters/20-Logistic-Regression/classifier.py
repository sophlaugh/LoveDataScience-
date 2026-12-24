import numpy as np
import matplotlib.pyplot as plt

X = np.array([[1,1],[1,2],[2,1],[3,3],[4,3],[3,4]], dtype=float)
y = np.array([0,0,0,1,1,1], dtype=float)
w = np.zeros(2)
b = 0.0

def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -60, 60)))

def loss(p):
    p = np.clip(p, 1e-10, 1-1e-10)
    return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))

initial = loss(sigmoid(X @ w + b))
for _ in range(1000):
    p = sigmoid(X @ w + b)
    error = p - y
    w -= 0.1 * (X.T @ error) / len(y)
    b -= 0.1 * error.mean()
p = sigmoid(X @ w + b)
print("Loss:", initial, "->", loss(p))
print("Predictions:", (p >= .5).astype(int))
assert loss(p) < initial
xx, yy = np.meshgrid(np.linspace(0,5,100), np.linspace(0,5,100))
zz = sigmoid(xx*w[0] + yy*w[1] + b)
plt.contour(xx, yy, zz, levels=[.5])
plt.scatter(X[:,0], X[:,1], c=y, cmap="coolwarm", edgecolors="black")
plt.xlabel("Width (arbitrary units)")
plt.ylabel("Height (arbitrary units)")
plt.title("Fictional binary classifier")
plt.savefig("classifier.png", dpi=200)
plt.show()
