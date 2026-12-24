import sys
import numpy as np

print("Interpreter:", sys.executable)
print("NumPy:", np.__version__)
measurements = np.array([3, 4, 5])
print("Total:", measurements.sum())
assert measurements.sum() == 12
