import math
radius = 3
for i in range(8):
    t = 2 * math.pi * i / 8
    x = radius * math.cos(t)
    y = radius * math.sin(t)
    print(f"({x:.2f}, {y:.2f})")
    assert math.isclose(x*x + y*y, radius*radius)
