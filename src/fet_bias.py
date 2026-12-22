"""Physical-branch bias solver for the nine Lab 06 device/bias pairs."""

import math

from .fet_cases import PAIRS
from .fet_model import number, threshold, transfer_current


def configuration(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise ValueError('Expected a JSON object')
    device, bias = payload.get('device'), payload.get('bias')
    if not isinstance(device, str) or not isinstance(bias, str) or (device, bias) not in PAIRS:
        raise ValueError('Unsupported device/bias pair (see EE01–EE09)')
    p = {'device': device, 'bias': bias,
         'vdd_v': number(payload, 'vdd_v', positive=True),
         'rd_kohm': number(payload, 'rd_kohm', positive=True),
         'rs_kohm': number({'rs_kohm': 0, **payload}, 'rs_kohm', nonnegative=True)}
    for name in (('vt_v', 'k_ma_v2') if device == 'emos' else ('idss_ma', 'vp_v')):
        p[name] = number(payload, name)
    threshold(device, p)
    if bias in ('fixed', 'feedback') and p['rs_kohm'] != 0:
        raise ValueError('Fixed and drain-feedback cases require RS = 0 (source grounded)')
    if bias == 'fixed':
        p['vg_v'] = number(payload, 'vg_v')
    if bias == 'divider':
        p['r1_kohm'] = number(payload, 'r1_kohm', positive=True)
        p['r2_kohm'] = number(payload, 'r2_kohm', positive=True)
    else:
        p['rg_kohm'] = number(payload if 'rg_kohm' in payload else {'rg_kohm': 1000}, 'rg_kohm', positive=True)
    return p


def bias_relation(p: dict) -> tuple[float, float]:
    """Return a (V), b (kOhm) for VGS = a - b*ID (mA)."""
    if p['bias'] == 'fixed':
        return p['vg_v'], 0.0
    if p['bias'] == 'self':
        return 0.0, p['rs_kohm']
    if p['bias'] == 'divider':
        # Ratio avoids overflow in R1+R2 when both are large.
        scale = max(p['r1_kohm'], p['r2_kohm'])
        ratio = (p['r2_kohm'] / scale) / (p['r1_kohm'] / scale + p['r2_kohm'] / scale)
        return p['vdd_v'] * ratio, p['rs_kohm']
    return p['vdd_v'], p['rd_kohm']


def _current(p, a, b, boundary):
    model = {key: value for key, value in p.items() if key != 'device'}
    if a <= boundary:
        return 0.0
    if b == 0:
        return None if p['device'] == 'jfet' and a > 0 else transfer_current(p['device'], a, **model)
    available = a - boundary
    if not math.isfinite(available):
        raise ValueError('Bias voltage exceeds numerical range')
    low, high = 0.0, min(available, -boundary) if p['device'] == 'jfet' else available

    def current(u):
        return transfer_current(p['device'], min(0, u + boundary) if p['device'] == 'jfet' else u + boundary, **model)

    def residual(u):
        value = u + b * current(u) - available
        if not math.isfinite(value):
            raise ValueError('Bias arithmetic exceeds numerical range')
        return value

    if residual(high) < 0:
        return None
    for _ in range(256):
        middle = low + (high - low) / 2
        error = residual(middle)
        if error == 0 or (abs(error) <= 1e-10 and high - low <= 1e-10
                         and abs(current(high) - current(low)) * (p['rd_kohm'] + p['rs_kohm']) <= 1e-8):
            return current(middle)
        if middle == low or middle == high:
            break
        if error > 0:
            high = middle
        else:
            low = middle
    raise ValueError('No numerically resolved physical root; check parameter scales')


def solve_bias(payload: dict) -> dict:
    """Solve a saturation candidate, then independently check its region."""
    p = configuration(payload)
    a, b = bias_relation(p)
    boundary = threshold(p['device'], p)
    current = _current(p, a, b, boundary)
    result = {'device': p['device'], 'bias': p['bias'], 'case_id': PAIRS[(p['device'], p['bias'])],
              'parameters': p, 'bias_a_v': a, 'bias_b_kohm': b, 'q_point': None}
    if current is None:
        return result | {'status': 'NO_PHYSICAL_ROOT', 'reason': 'No root within JFET VGS <= 0 V; do not forward-bias the gate in this model.'}
    vs = current * p['rs_kohm']
    vd = p['vdd_v'] - current * p['rd_kohm']
    vg = vd if p['bias'] == 'feedback' else a
    vgs, vds = vg - vs, vd - vs
    q = dict(id_ma=current, vgs_v=vgs, vds_v=vds, vg_v=vg, vs_v=vs, vd_v=vd,
             saturation_threshold_v=vgs - boundary)
    if not all(math.isfinite(value) for value in q.values()):
        raise ValueError('Circuit result exceeds numerical range')
    if p['device'] == 'jfet' and vgs > 1e-9:
        raise ValueError('Numerical result violates the JFET gate range')
    if a <= boundary:
        status, reason = 'CUTOFF', 'VGS <= threshold/off voltage: ID = 0; the saturation conduction equation is not applied.'
    elif vds >= q['saturation_threshold_v']:
        status, reason = 'MODEL_VALID', 'Physical root and VDS >= VGS - threshold; ideal saturation model applies.'
    else:
        status, reason = 'MODEL_WARNING', 'VDS < VGS - threshold: candidate only, NOT a verified Q-point. Actual ohmic/triode operating point is not computed.'
    return result | {'q_point': q, 'status': status, 'reason': reason}
