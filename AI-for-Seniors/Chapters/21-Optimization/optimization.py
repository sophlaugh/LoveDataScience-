import math
import matplotlib.pyplot as plt

def optimize(method, rate, steps=100):
    x, m, v = 0.0, 0.0, 0.0
    history = [(x-3)**2]
    for t in range(1, steps+1):
        g = 2*(x-3)
        if method == "GD":
            x -= rate*g
        elif method == "Momentum":
            v = .8*v + g
            x -= rate*v
        else:
            m = .9*m + .1*g
            v = .999*v + .001*g*g
            mh = m/(1-.9**t)
            vh = v/(1-.999**t)
            x -= rate*mh/(math.sqrt(vh)+1e-8)
        history.append((x-3)**2)
    return x, history

for method, rate in [("GD",.2),("Momentum",.08),("Adam",.1)]:
    x, losses = optimize(method, rate)
    print(method, "x =", round(x,5), "loss =", losses[-1])
    plt.semilogy([max(v, 1e-16) for v in losses], label=method)
plt.xlabel("Iteration")
plt.ylabel("Squared loss (log scale)")
plt.legend()
plt.savefig("optimization.png", dpi=200)
plt.show()
