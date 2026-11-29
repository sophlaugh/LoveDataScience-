import unittest
import numpy as np
from first_project import calculate


class FirstProjectTests(unittest.TestCase):
    def test_shape_and_costs(self):
        quantities, prices, estimates = calculate()
        self.assertEqual(quantities.shape, (3, 2))
        self.assertEqual(prices.shape, (2,))
        np.testing.assert_array_equal(estimates, [16, 22, 9])

    def test_manual_equivalence(self):
        quantities, prices, estimates = calculate()
        expected = [sum(int(q) * int(p) for q, p in zip(row, prices))
                    for row in quantities]
        np.testing.assert_array_equal(estimates, expected)

    def test_mean(self):
        _, _, estimates = calculate()
        self.assertAlmostEqual(float(estimates.mean()), 47 / 3)


if __name__ == "__main__":
    unittest.main()
