import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args, cwd=ROOT):
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    return subprocess.run([sys.executable, '-m', 'src.cli', *args],
                          cwd=cwd, env=env, capture_output=True, text=True)


class TransferCliTests(unittest.TestCase):
    def test_unrenderable_finite_curve_is_error(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_cli('transfer', '--idss-ma', str(sys.float_info.max),
                             '--vp-v', '-4', '--output', str(Path(directory) / 'extreme.png'))
            self.assertEqual(result.returncode, 2)
            self.assertNotIn('Curve saved', result.stdout)
            self.assertNotIn('Traceback', result.stderr)

    def test_point_output(self):
        result = run_cli('transfer', '--idss-ma', '8', '--vp-v', '-4', '--vgs-v', '-2')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('ID = 2.000000 mA', result.stdout)

    def test_invalid_inputs(self):
        for flags in [('--vp-v', '0'), ('--vgs-v', '1'), ('--idss-ma', 'nan'),
                      ('--points', '1'), ('--points', '10002')]:
            result = run_cli('transfer', '--idss-ma', '8', '--vp-v', '-4', *flags)
            with self.subTest(flags=flags):
                self.assertEqual(result.returncode, 2)
                self.assertIn('error', result.stderr.lower())
                self.assertNotIn('Traceback', result.stderr)

    def test_default_and_explicit_plot(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_cli('transfer', '--idss-ma', '8', '--vp-v', '-4', cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((Path(directory) / 'outputs/transfer_curve.png').is_file())
            output = str(Path(directory) / 'custom.png')
            result = run_cli('transfer', '--idss-ma', '8', '--vp-v', '-4',
                             '--vgs-v', '-2', '--output', output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('2.000000 mA', result.stdout)
            self.assertTrue(Path(output).is_file())

    def test_plot_path_error(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_cli('transfer', '--idss-ma', '8', '--vp-v', '-4', '--output', directory)
            self.assertEqual(result.returncode, 2)
            self.assertIn('error', result.stderr.lower())
            self.assertNotIn('Traceback', result.stderr)


class SelfBiasCliTests(unittest.TestCase):
    def test_j4_and_j5(self):
        for supply, code, label in [('15', 0, 'SATURATION'), ('6', 1, 'WARNING')]:
            result = run_cli('self-bias', '--idss-ma', '8', '--vp-v', '-4',
                             '--vdd-v', supply, '--rd-kohm', '2', '--rs-kohm', '1')
            with self.subTest(supply=supply):
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertIn(label, result.stdout)
                self.assertIn('2.000000 mA', result.stdout)
                if code == 1:
                    self.assertIn('NOT a verified Q-point', result.stdout)

    def test_invalid_circuit_input(self):
        for supply in ['0', 'nan', 'inf']:
            result = run_cli('self-bias', '--idss-ma', '8', '--vp-v', '-4',
                             '--vdd-v', supply, '--rd-kohm', '2', '--rs-kohm', '1')
            self.assertEqual(result.returncode, 2)
            self.assertIn('error', result.stderr.lower())
            self.assertNotIn('Traceback', result.stderr)
