import math
import unittest

from src.self_bias import solve_self_bias


class SelfBiasTests(unittest.TestCase):
    def test_j4_saturation(self):
        result = solve_self_bias(8, -4, 15, 2, 1)
        for key, expected in [('id_ma', 2), ('vgs_v', -2), ('vds_v', 9)]:
            self.assertAlmostEqual(result[key], expected, delta=1e-6)
        self.assertTrue(result['model_applicable'])
        self.assertEqual(result['status'], 'SATURATION')

    def test_j5_warning(self):
        result = solve_self_bias(8, -4, 6, 2, 1)
        self.assertAlmostEqual(result['id_ma'], 2, delta=1e-6)
        self.assertAlmostEqual(result['vds_v'], 0, delta=1e-6)
        self.assertFalse(result['model_applicable'])
        self.assertTrue(result['warning'])

    def test_zero_source_resistance(self):
        result = solve_self_bias(8, -4, 15, 1, 0)
        self.assertEqual((result['id_ma'], result['vgs_v'], result['vds_v']), (8, 0, 7))
        self.assertTrue(result['model_applicable'])

    def test_saturation_boundary(self):
        self.assertTrue(solve_self_bias(8, -4, 12, 1, 0)['model_applicable'])
        self.assertFalse(solve_self_bias(8, -4, 11.999999, 1, 0)['model_applicable'])

    def test_zero_drain_resistance(self):
        self.assertTrue(solve_self_bias(8, -4, 15, 0, 1)['model_applicable'])

    def test_invalid_parameters(self):
        cases = [(8, -4, 0, 2, 1), (8, -4, -1, 2, 1),
                 (8, -4, 15, -2, 1), (8, -4, 15, 2, -1),
                 (0, -4, 15, 2, 1), (8, 4, 15, 2, 1)]
        for index in range(5):
            for bad in [math.nan, math.inf, -math.inf]:
                values = [8, -4, 15, 2, 1]
                values[index] = bad
                cases.append(tuple(values))
        for args in cases:
            with self.subTest(args=args), self.assertRaises(ValueError):
                solve_self_bias(*args)

    def test_overflow_is_error(self):
        with self.assertRaises(ValueError):
            solve_self_bias(1e308, -4, 15, 1e308, 0)

    def test_unresolvable_small_bracket_is_error(self):
        # A fixed absolute width alone must not accept a false zero-current root.
        with self.assertRaises(ValueError):
            solve_self_bias(8, -1e-320, 15, 2, 1e308)

    def test_nontrivial_physical_root(self):
        result = solve_self_bias(10, -4, 20, 1, 1)
        self.assertAlmostEqual(result['id_ma'], 2.1467001677, delta=1e-6)
        self.assertGreaterEqual(result['vgs_v'], -4)
        self.assertLessEqual(result['vgs_v'], 0)

    def test_small_current_large_resistors_do_not_certify_false_saturation(self):
        result = solve_self_bias(1e-12, -4, 4.6, 1e12, 1e12)
        self.assertAlmostEqual(result['vgs_v'], -0.68629150101524, delta=1e-8)
        self.assertAlmostEqual(result['vds_v'], 3.22741699796952, delta=1e-8)
        self.assertFalse(result['model_applicable'])

    def test_underflowed_bracket_is_not_a_zero_current_success(self):
        with self.assertRaises(ValueError):
            solve_self_bias(1e-12, -1e-320, 15, 0, 1e308)
