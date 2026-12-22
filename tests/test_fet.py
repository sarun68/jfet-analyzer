import math
import unittest

from src.fet_model import transfer_current
from src.fet_bias import solve_bias
from src.fet_cases import presets


class DeviceTests(unittest.TestCase):
    def test_distinct_device_domains(self):
        self.assertEqual(transfer_current('jfet', -2, idss_ma=8, vp_v=-4), 2)
        with self.assertRaises(ValueError):
            transfer_current('jfet', 1, idss_ma=8, vp_v=-4)
        self.assertEqual(transfer_current('dmos', 1, idss_ma=8, vp_v=-4), 12.5)
        self.assertEqual(transfer_current('dmos', -5, idss_ma=8, vp_v=-4), 0)
        self.assertEqual(transfer_current('emos', 4, vt_v=2, k_ma_v2=1), 4)
        self.assertEqual(transfer_current('emos', 2, vt_v=2, k_ma_v2=1), 0)
        self.assertEqual(transfer_current('emos', 1, vt_v=2, k_ma_v2=1), 0)

    def test_reject_nonfinite_and_bad_parameters(self):
        for value in [0, -1, math.nan, math.inf, True, '8']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                transfer_current('jfet', -2, idss_ma=value, vp_v=-4)
        with self.assertRaises(ValueError):
            transfer_current('emos', 4, vt_v=-2, k_ma_v2=1)
        with self.assertRaises(ValueError):
            transfer_current('other', 0)


class BiasTests(unittest.TestCase):
    def case(self, case_id, **changes):
        parameters = next(c['parameters'] for c in presets() if c['id'] == case_id)
        return dict(parameters, **changes)

    def test_reference_all_nine_cases(self):
        # References derived independently from the worksheet equations.
        expected = {
            'EE01': (2, -2, 11), 'EE02': (2, -2, 9),
            'EE03': (4.127016653792583, -1.127016653792583, 6.745966692414834),
            'EE04': (12.5, 1, 8.75), 'EE05': (2, -2, 12),
            'EE06': (11.26602827595518, 0.746794344808964, 7.113780206831375),
            'EE07': (4, 4, 7), 'EE08': (2, 4, 10), 'EE09': (4, 4, 4),
        }
        self.assertEqual({c['id'] for c in presets()}, set(expected))
        for case_id, values in expected.items():
            with self.subTest(case=case_id):
                result = solve_bias(self.case(case_id))
                q = result['q_point']
                self.assertEqual(result['status'], 'MODEL_VALID')
                for key, value in zip(['id_ma', 'vgs_v', 'vds_v'], values):
                    self.assertAlmostEqual(q[key], value, delta=1e-7)
                self.assertAlmostEqual(q['vg_v'] - q['vs_v'], q['vgs_v'], delta=1e-8)
                self.assertAlmostEqual(q['vd_v'] - q['vs_v'], q['vds_v'], delta=1e-8)

    def test_warning_not_false_success(self):
        result = solve_bias(self.case('EE02', vdd_v=6))
        self.assertEqual(result['status'], 'MODEL_WARNING')
        self.assertAlmostEqual(result['q_point']['vds_v'], 0, delta=1e-7)

    def test_cutoff(self):
        for case_id, changes in [('EE01', {'vg_v': -5}), ('EE04', {'vg_v': -4}),
                                 ('EE07', {'vg_v': 1}), ('EE07', {'vg_v': 2})]:
            with self.subTest(case=case_id):
                result = solve_bias(self.case(case_id, **changes))
                self.assertEqual(result['status'], 'CUTOFF')
                self.assertEqual(result['q_point']['id_ma'], 0)
                self.assertEqual(result['q_point']['vds_v'], 15)

    def test_jfet_positive_gate_and_impossible_divider(self):
        for params in [self.case('EE01', vg_v=1), self.case('EE03', rs_kohm=0)]:
            result = solve_bias(params)
            self.assertEqual(result['status'], 'NO_PHYSICAL_ROOT')
            self.assertIsNone(result['q_point'])

    def test_sensitivity_and_rg_invariance(self):
        original = solve_bias(self.case('EE02'))['q_point']
        changed = solve_bias(self.case('EE02', rs_kohm=2))['q_point']
        self.assertLess(changed['id_ma'], original['id_ma'])
        self.assertLess(changed['vgs_v'], original['vgs_v'])
        for rg in [10, 10000]:
            self.assertEqual(solve_bias(self.case('EE09', rg_kohm=rg))['q_point'],
                             solve_bias(self.case('EE09'))['q_point'])
        self.assertLess(solve_bias(self.case('EE07', vt_v=3))['q_point']['id_ma'], 4)

    def test_invalid_inputs_and_unsupported_pairs(self):
        cases = [self.case('EE02', rd_kohm=0), self.case('EE02', rs_kohm=-1),
                 self.case('EE03', r1_kohm=0), self.case('EE03', r2_kohm=-1),
                 self.case('EE07', k_ma_v2=0), self.case('EE07', rs_kohm=1),
                 self.case('EE09', rg_kohm=0), self.case('EE09', bias='self'),
                 self.case('EE02', bias='feedback'), self.case('EE02', vdd_v=True),
                 self.case('EE02', vdd_v='15'), self.case('EE02', vdd_v=math.inf)]
        for params in cases:
            with self.subTest(params=params), self.assertRaises(ValueError):
                solve_bias(params)


if __name__ == '__main__':
    unittest.main()
