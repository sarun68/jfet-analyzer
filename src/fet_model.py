"""N-channel ideal saturation device models, mA/V units (K in mA/V²)."""

import math


def number(values: dict, name: str, *, positive=False, nonnegative=False) -> float:
    value = values.get(name)
    if type(value) not in (int, float):
        raise ValueError(f'{name} must be a finite number')
    try:
        value = float(value)
    except OverflowError as exc:
        raise ValueError(f'{name} is outside the numeric range') from exc
    if not math.isfinite(value):
        raise ValueError(f'{name} must be finite')
    if positive and value <= 0:
        raise ValueError(f'{name} must be > 0')
    if nonnegative and value < 0:
        raise ValueError(f'{name} must be >= 0')
    return value


def threshold(device: str, parameters: dict) -> float:
    if device in ('jfet', 'dmos'):
        number(parameters, 'idss_ma', positive=True)
        vp = number(parameters, 'vp_v')
        if vp >= 0:
            raise ValueError('VP = VGS(off) must be < 0 V')
        return vp
    if device == 'emos':
        number(parameters, 'k_ma_v2', positive=True)
        return number(parameters, 'vt_v', positive=True)
    raise ValueError('Unsupported device')


def transfer_current(device: str, vgs_v: float, **parameters: float) -> float:
    """Return ID (mA); no triode/channel-length modulation/breakdown model."""
    boundary = threshold(device, parameters)
    vgs = number({'vgs_v': vgs_v}, 'vgs_v')
    if device == 'jfet' and vgs > 0:
        raise ValueError('JFET VGS > 0 V is outside the reverse-biased gate model')
    if vgs <= boundary:
        return 0.0
    try:
        overdrive = vgs - boundary
        current = (parameters['k_ma_v2'] * overdrive ** 2 if device == 'emos'
                   else parameters['idss_ma'] * (overdrive / -boundary) ** 2)
    except (OverflowError, ZeroDivisionError) as exc:
        raise ValueError('Device arithmetic exceeds floating-point range') from exc
    if not math.isfinite(current):
        raise ValueError('Device arithmetic exceeds floating-point range')
    return current
