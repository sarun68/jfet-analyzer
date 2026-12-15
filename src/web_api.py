"""JSON adapter; all physics stays in the existing Python model."""

from .jfet_model import curve_samples, require_finite, transfer_current
from .self_bias import solve_self_bias


def analyze(payload: dict) -> dict:
    """Validate browser inputs and return transfer data and self-bias status."""
    if not isinstance(payload, dict):
        raise ValueError('Expected a JSON object')
    values = {}
    for name in ('idss_ma', 'vp_v', 'vgs_v', 'vdd_v', 'rd_kohm', 'rs_kohm'):
        value = payload.get(name)
        if type(value) not in (int, float):
            raise ValueError(f'{name} must be a number')
        try:
            values[name] = float(value)
        except (ValueError, OverflowError) as exc:
            raise ValueError(f'{name} is outside the numeric range') from exc
    require_finite(**values)
    idss, vp, vgs = values['idss_ma'], values['vp_v'], values['vgs_v']
    current = transfer_current(idss, vp, vgs)
    voltages, currents = curve_samples(idss, vp)
    bias = solve_self_bias(idss, vp, values['vdd_v'], values['rd_kohm'], values['rs_kohm'])
    return {'transfer': {'vgs_v': vgs, 'id_ma': current},
            'curve': {'vgs_v': voltages, 'id_ma': currents}, 'self_bias': bias}
