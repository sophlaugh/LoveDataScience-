from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

out = Path("output")
out.mkdir(exist_ok=True)

def circle(cx, cy, r):
    t = np.linspace(0, 2*np.pi, 361)
    x, y = cx+r*np.cos(t), cy+r*np.sin(t)
    assert np.allclose((x-cx)**2 + (y-cy)**2, r*r)
    return x, y

centers = [(-.9,0),(.9,0),(0,.9)]
fig, ax = plt.subplots(figsize=(6,6))
for (cx,cy), color in zip(centers,["#793022","#38749b","#b08b47"]):
    x,y = circle(cx,cy,1)
    ax.plot(x,y,color=color,linewidth=3)
ax.set_aspect("equal")
ax.set_title("Garden geometry", fontsize=18)
ax.axis("off")
fig.savefig(out/"garden_emblem.png", dpi=180, bbox_inches="tight")
fig.savefig(out/"garden_emblem.svg", bbox_inches="tight")
assert (out/"garden_emblem.png").stat().st_size > 0
assert (out/"garden_emblem.svg").stat().st_size > 0
print("Created PNG and SVG in output/")
plt.show()
