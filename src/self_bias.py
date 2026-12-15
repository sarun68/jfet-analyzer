"""Physical-root self-bias calculation, using mA, kOhm and V."""

from .jfet_model import require_finite, transfer_current, validate_device


def _physical_current(idss_ma: float, vp_v: float,
                      rd_kohm: float, rs_kohm: float) -> float:
    if rs_kohm == 0:
        return idss_ma
    low, high = 0.0, min(idss_ma, -vp_v / rs_kohm)
    if high <= 0:
        raise ValueError('Physical current bracket is below floating-point precision')
    total_r = rd_kohm + rs_kohm
    require_finite(total_resistance_kohm=total_r)
    for _ in range(256):
        middle = low + (high - low) / 2
        vgs = -middle * rs_kohm
        require_finite(vgs_v=vgs)
        residual = middle - transfer_current(idss_ma, vp_v, vgs)
        # A small current error can become a large voltage error through R.
        # Scale residual to IDSS and bound uncertainty in both derived voltages.
        accurate = (abs(residual / idss_ma) <= 1e-10
                    and high - low <= 1e-10
                    and (high - low) * total_r <= 1e-9)
        if residual == 0 or accurate:
            return middle
        if middle == low or middle == high:
            break
        if residual > 0:
            high = middle
        else:
            low = middle
    raise ValueError('Self-bias solver did not converge at floating-point precision')


def solve_self_bias(idss_ma: float, vp_v: float, vdd_v: float,
                    rd_kohm: float, rs_kohm: float) -> dict[str, float | bool | str | None]:
    """Return a Q-point in saturation, otherwise a clearly flagged candidate."""
    validate_device(idss_ma, vp_v)
    require_finite(vdd_v=vdd_v, rd_kohm=rd_kohm, rs_kohm=rs_kohm)
    if vdd_v <= 0:
        raise ValueError('VDD must be > 0 V')
    if rd_kohm < 0 or rs_kohm < 0:
        raise ValueError('RD and RS must be >= 0 kOhm')
    current = _physical_current(idss_ma, vp_v, rd_kohm, rs_kohm)
    vgs = -current * rs_kohm
    vds = vdd_v - current * (rd_kohm + rs_kohm)
    threshold = vgs - vp_v
    require_finite(id_ma=current, vgs_v=vgs, vds_v=vds, threshold_v=threshold)
    if not vp_v <= vgs <= 0:
        raise ValueError('Solver result is outside the physical VGS range')
    applicable = vds >= threshold
    return {
        'id_ma': current,
        'vgs_v': vgs,
        'vds_v': vds,
        'saturation_threshold_v': threshold,
        'model_applicable': applicable,
        'status': 'SATURATION' if applicable else 'WARNING',
        'warning': None if applicable else (
            'Model not applicable: VDS < VGS - VP. '
            'Actual operating point outside saturation is not computed.'
        ),
    }
