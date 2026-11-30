import math
import numpy as np
import torch
from torch import nn
import matplotlib.pyplot as plt

torch.manual_seed(7)
T = 100
beta = torch.linspace(0.0001, 0.1, T)
alpha = 1-beta
abar = torch.cumprod(alpha, dim=0)
prev = torch.cat((torch.ones(1), abar[:-1]))
posterior_var = beta*(1-prev)/(1-abar)

# Generate independent training points on a scaled heart curve.
def hearts(n):
    t = torch.rand(n)*2*math.pi
    x = 16*torch.sin(t)**3/16
    y = (13*torch.cos(t)-5*torch.cos(2*t)-2*torch.cos(3*t)-torch.cos(4*t))/16
    return torch.stack((x,y), dim=1)

model = nn.Sequential(nn.Linear(3,64), nn.SiLU(), nn.Linear(64,64), nn.SiLU(), nn.Linear(64,2))
opt = torch.optim.Adam(model.parameters(), lr=.001)
for step in range(1800):
    clean = hearts(256)
    t = torch.randint(0,T,(len(clean),))
    noise = torch.randn_like(clean)
    a = abar[t,None]
    xt = a.sqrt()*clean+(1-a).sqrt()*noise
    pred = model(torch.cat((xt,t[:,None].float()/(T-1)),dim=1))
    loss = (pred-noise).square().mean()
    opt.zero_grad()
    loss.backward()
    opt.step()
    if step % 300 == 0:
        print(step, float(loss.detach()))

with torch.no_grad():
    x = torch.randn(1400,2)
    for t in reversed(range(T)):
        time = torch.full((len(x),1), t/(T-1))
        eps = model(torch.cat((x,time), dim=1))
        x = (x-beta[t]*eps/(1-abar[t]).sqrt())/alpha[t].sqrt()
        if t > 0:
            x += posterior_var[t].sqrt()*torch.randn_like(x)
    generated = x.numpy()
    reference = hearts(1400).numpy()
assert np.isfinite(generated).all()
fig, axes = plt.subplots(1,2,figsize=(9,4))
for ax, pts, title in zip(axes,[reference,generated],["Training distribution","Generated samples"]):
    ax.scatter(pts[:,0],pts[:,1],s=3,alpha=.5)
    ax.set(title=title, xlim=(-2,2), ylim=(-2,2), aspect="equal")
fig.savefig("diffusion_heart.png", dpi=200)
plt.show()
