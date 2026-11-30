import unittest

def cost(quantity, cents):
    if quantity < 0 or cents < 0:
        raise ValueError("Use nonnegative quantities and prices")
    return quantity * cents

class TestInventory(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(cost(2, 250), 500)
    def test_zero(self):
        self.assertEqual(cost(0, 250), 0)
    def test_negative(self):
        with self.assertRaises(ValueError):
            cost(-1, 250)

if __name__ == "__main__":
    unittest.main()
