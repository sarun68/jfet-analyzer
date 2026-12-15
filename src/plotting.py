"""Save ideal saturation-model transfer data without opening a GUI."""

from pathlib import Path
import warnings

import matplotlib

matplotlib.use('Agg')
from matplotlib import pyplot as plt


def save_transfer_plot(vgs_values: list[float], id_values: list[float],
                       output: str) -> None:
    path = Path(output)
    if path.is_dir():
        raise ValueError('output must be a PNG file, not a directory')
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    try:
        with warnings.catch_warnings():
            # Autoscaling can overflow even when the data itself is finite.
            # Never certify a clipped/incorrect graph as a successful result.
            warnings.simplefilter('error', RuntimeWarning)
            ax.plot(vgs_values, id_values, color='teal', linewidth=2)
            ax.set(xlabel='VGS (V)', ylabel='ID (mA)',
                   title='N-channel JFET transfer: ideal saturation-model curve')
            ax.grid(True, alpha=0.3)
            fig.tight_layout()
            fig.savefig(path, format='png', dpi=160)
    except RuntimeWarning as exc:
        raise ValueError('Values exceed reliable plotting range; use smaller parameters') from exc
    finally:
        plt.close(fig)
