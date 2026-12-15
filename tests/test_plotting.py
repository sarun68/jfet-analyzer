from pathlib import Path
import sys
import tempfile
import unittest

from src.plotting import save_transfer_plot


class PlotTests(unittest.TestCase):
    def test_extreme_data_does_not_silently_create_clipped_graph(self):
        huge = sys.float_info.max
        with tempfile.TemporaryDirectory() as directory:
            for voltages, currents in [([-4, 0], [0, huge]), ([-huge, 0], [0, 8])]:
                with self.subTest(voltages=voltages), self.assertRaises(ValueError):
                    save_transfer_plot(voltages, currents, str(Path(directory) / 'extreme.png'))

    def test_png_with_parents(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'nested/curve.png'
            save_transfer_plot([-4, -2, 0], [0, 2, 8], str(path))
            self.assertEqual(path.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')

    def test_output_directory_is_error(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises((OSError, ValueError)):
                save_transfer_plot([-4, 0], [0, 8], directory)
