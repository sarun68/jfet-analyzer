import json
import math
import unittest

from src.fet_api import analyze_fet
from src.fet_cases import presets


class GraphTests(unittest.TestCase):
    def test_graphs_use_same_q_and_true_axes(self):
        for example in presets():
            p = example['parameters']
            result = analyze_fet(p)
            q = result['q_point']
            with self.subTest(case=example['id']):
                transfer, drain = result['graphs']['transfer'], result['graphs']['drain']
                self.assertEqual(transfer['x_label'], 'VGS (V)')
                self.assertEqual(drain['x_label'], 'VDS (V)')
                self.assertEqual(transfer['marker']['x'], q['vgs_v'])
                self.assertEqual(drain['marker']['x'], q['vds_v'])
                self.assertEqual(drain['marker']['y'], q['id_ma'])
                self.assertEqual(transfer['marker']['kind'], 'q')
                for point in drain['series'][0]['points']:
                    self.assertAlmostEqual(point['x'] + point['y'] * (p['rd_kohm'] + p['rs_kohm']), p['vdd_v'], delta=1e-7)
                for point in transfer['series'][1]['points']:
                    self.assertAlmostEqual(point['x'] + result['bias_b_kohm'] * point['y'], result['bias_a_v'], delta=1e-7)
                for graph in [transfer, drain]:
                    self.assertGreater(graph['x_max'], graph['x_min'])
                    self.assertGreater(graph['y_max'], 0)
                    for series in graph['series']:
                        self.assertTrue(all(math.isfinite(v) for point in series['points'] for v in point.values()))
                json.dumps(result, allow_nan=False)

    def test_vertical_fixed_bias_and_status_markers(self):
        examples = {e['id']: e['parameters'] for e in presets()}
        fixed = analyze_fet(examples['EE07'])['graphs']['transfer']['series'][1]['points']
        self.assertTrue(all(p['x'] == 4 for p in fixed))
        for changes, kind in [({'vdd_v': 6}, 'candidate')]:
            result = analyze_fet(dict(examples['EE02'], **changes))
            self.assertEqual(result['graphs']['drain']['marker']['kind'], kind)
        cutoff = analyze_fet(dict(examples['EE07'], vg_v=1))
        self.assertEqual(cutoff['graphs']['transfer']['marker']['kind'], 'cutoff')
        missing = analyze_fet(dict(examples['EE01'], vg_v=1))
        self.assertIsNone(missing['graphs']['transfer']['marker'])
        self.assertIsNone(missing['graphs']['drain']['marker'])

    def test_equations_include_current_inputs_and_node_values(self):
        result = analyze_fet(presets()[2]['parameters'])
        self.assertIn('VG', ' '.join(result['equations']))
        self.assertIn('400', ' '.join(result['equations']))
        self.assertIn('3', ' '.join(result['equations']))

    def test_extreme_input_not_return_nonfinite_graph(self):
        p = dict(presets()[0]['parameters'], vp_v=-1e308, vg_v=-2)
        try:
            result = analyze_fet(p)
        except ValueError:
            return
        json.dumps(result, allow_nan=False)
