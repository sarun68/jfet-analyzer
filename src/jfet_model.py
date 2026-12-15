"""Ideal saturation transfer model. Currents: mA; voltages: V."""

import math


def require_finite(**values: float) -> None:
    """Reject non-finite numeric inputs with a named error."""
    for name, value in values.items():
        if not math.isfinite(value):
            raise ValueError(f'{name} must be finite')


def validate_device(idss_ma: float, vp_v: float) -> None:
    require_finite(idss_ma=idss_ma, vp_v=vp_v)
    if idss_ma <= 0:
        raise ValueError('IDSS must be > 0 mA')
    if vp_v >= 0:
        raise ValueError('VP must be < 0 V for an N-channel JFET')


def transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return ID (mA); cutoff below VP, reject forward gate bias."""
    validate_device(idss_ma, vp_v)
    require_finite(vgs_v=vgs_v)
    if vgs_v > 0:
        raise ValueError('VGS > 0 V is outside this model')
    if vgs_v <= vp_v:
        return 0.0
    return idss_ma * (1 - vgs_v / vp_v) ** 2


def curve_samples(idss_ma: float, vp_v: float,
                  points: int = 201) -> tuple[list[float], list[float]]:
    """Return VGS (V), ID (mA) lists including VP and zero."""
    validate_device(idss_ma, vp_v)
    if type(points) is not int or not 2 <= points <= 10001:
        raise ValueError('points must be an integer from 2 to 10001')
    voltages = [vp_v * (1 - index / (points - 1)) for index in range(points)]
    currents = [transfer_current(idss_ma, vp_v, v) for v in voltages]
    return voltages, currents
