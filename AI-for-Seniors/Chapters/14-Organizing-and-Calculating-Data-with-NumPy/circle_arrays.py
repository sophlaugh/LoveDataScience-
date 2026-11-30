import numpy as np
radius = 3
angles = np.linspace(0, 2*np.pi, 64, endpoint=False)
x = radius * np.cos(angles)
y = radius * np.sin(angles)
points = np.column_stack((x, y))
print("Shape:", points.shape)
print(points[:3].round(3))
assert np.allclose(x*x + y*y, radius**2)
np.savetxt("circle_points.csv", points, delimiter=",", header="x,y", comments="")
