import math
import unittest

from src.jfet_model import curve_samples, transfer_current


class TransferTests(unittest.TestCase):
    def test_reference_currents(self):
        for voltage, expected in [(0, 8), (-4, 0), (-5, 0), (-2, 2)]:
            with self.subTest(voltage=voltage):
                self.assertEqual(transfer_current(8, -4, voltage), expected)

    def test_invalid_parameters(self):
        cases = [(0, -4, -2), (-1, -4, -2), (8, 0, -2),
                 (8, 4, -2), (8, -4, 1)]
        for index in range(3):
            for bad in [math.nan, math.inf, -math.inf]:
                values = [8, -4, -2]
                values[index] = bad
                cases.append(tuple(values))
        for args in cases:
            with self.subTest(args=args), self.assertRaises(ValueError):
                transfer_current(*args)

    def test_curve_endpoints_and_monotonicity(self):
        voltages, currents = curve_samples(8, -4)
        self.assertEqual(len(voltages), 201)
        self.assertEqual((voltages[0], currents[0]), (-4, 0))
        self.assertEqual((voltages[-1], currents[-1]), (0, 8))
        self.assertTrue(all(a <= b for a, b in zip(currents, currents[1:])))
        self.assertEqual(curve_samples(10, -4, 2), ([-4, 0], [0, 10]))

    def test_invalid_sample_counts(self):
        for count in [1, 10002, 2.5, True]:
            with self.subTest(count=count), self.assertRaises(ValueError):
                curve_samples(8, -4, count)

    def test_extreme_finite_cutoff_is_zero(self):
        self.assertEqual(transfer_current(8, -1e-300, -1e300), 0)
        voltages, currents = curve_samples(8, -1e308, 201)
        self.assertTrue(all(math.isfinite(v) for v in voltages + currents))


if __name__ == '__main__':
    unittest.main()
