"""Gradient descent, EMA momentum and bias-corrected Adam."""
import numpy as np

class Adam:
    def __init__(self, params, lr=.01, beta1=.9, beta2=.999, eps=1e-8):
        self.lr,self.beta1,self.beta2,self.eps = lr,beta1,beta2,eps
        self.m = {k:np.zeros_like(v) for k,v in params.items()}
        self.v = {k:np.zeros_like(v) for k,v in params.items()}
        self.t = 0
    def step(self, params, grads):
        self.t += 1
        for k,p in params.items():
            g = grads[k]
            self.m[k] = self.beta1*self.m[k]+(1-self.beta1)*g
            self.v[k] = self.beta2*self.v[k]+(1-self.beta2)*g*g
            mh = self.m[k]/(1-self.beta1**self.t)
            vh = self.v[k]/(1-self.beta2**self.t)
            p -= self.lr*mh/(np.sqrt(vh)+self.eps)

def objective(x):
    return .5*(x[0]**2+12*x[1]**2)

def gradient(x):
    return np.array([x[0],12*x[1]])

def trajectory(method, lr=.08, steps=100, start=(3.5,2.4), beta=.9):
    x = np.array(start,dtype=float)
    m = np.zeros_like(x); path = [x.copy()]
    adam = Adam({"x":x},lr=lr)
    for _ in range(steps):
        g = gradient(x)
        if method == "gd": x -= lr*g
        elif method == "momentum":
            m = beta*m+(1-beta)*g
            x -= lr*m
        elif method == "adam": adam.step({"x":x},{"x":g})
        else: raise ValueError("Unknown optimizer")
        path.append(x.copy())
    return np.array(path)

if __name__ == "__main__":
    for method in ("gd","momentum","adam"):
        path=trajectory(method)
        print(method, objective(path[0]), "->", objective(path[-1]))
