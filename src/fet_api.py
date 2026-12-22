"""Lab 06 application boundary; legacy Lab 05 API is kept separately."""

from .fet_bias import solve_bias
from .fet_graphs import build_graphs


def analyze_fet(payload: dict) -> dict:
    result = solve_bias(payload)
    p, q = result['parameters'], result['q_point']
    text = []
    fmt = lambda value: f'{value:.9g}'
    if p['device'] == 'emos':
        text.append(f"ID = K(VGS - VT)^2; K={fmt(p['k_ma_v2'])} mA/V², VT={fmt(p['vt_v'])} V; ID=0 when VGS<=VT")
    else:
        text.append(f"ID = IDSS(1 - VGS/VP)^2; IDSS={fmt(p['idss_ma'])} mA, VP={fmt(p['vp_v'])} V; ID=0 when VGS<=VP")
    a, b = result['bias_a_v'], result['bias_b_kohm']
    if p['bias'] == 'divider':
        text.append(f"VG = VDD R2/(R1+R2) = {fmt(p['vdd_v'])}*{fmt(p['r2_kohm'])}/({fmt(p['r1_kohm'])}+{fmt(p['r2_kohm'])}) = {fmt(a)} V")
    if p['bias'] == 'feedback':
        text.append('Gate connected to Drain through RG: IG≈0, VG=VD, Source grounded')
    text.append(f'VGS = {fmt(a)} V - ID(mA)*{fmt(b)} kΩ')
    text.append(f"VDS = {fmt(p['vdd_v'])} V - ID(mA)*({fmt(p['rd_kohm'])}+{fmt(p['rs_kohm'])}) kΩ")
    if 'rg_kohm' in p:
        text.append(f"RG={fmt(p['rg_kohm'])} kΩ: IG≈0 so ideal DC drop across RG is 0 V; RG does not set ID")
    if q:
        text.append(f"ID={fmt(q['id_ma'])} mA; VG={fmt(q['vg_v'])} V; VS={fmt(q['vs_v'])} V; VD={fmt(q['vd_v'])} V")
        boundary = p.get('vt_v', p.get('vp_v'))
        text.append(f"VGS={fmt(q['vg_v'])}-{fmt(q['vs_v'])}={fmt(q['vgs_v'])} V; VDS={fmt(q['vd_v'])}-{fmt(q['vs_v'])}={fmt(q['vds_v'])} V")
        if result['status'] == 'CUTOFF':
            text.append(f"VGS={fmt(q['vgs_v'])} V <= {fmt(boundary)} V: Cutoff, ID=0 mA")
        else:
            text.append(f"Saturation check: VDS={fmt(q['vds_v'])} V >= VGS-threshold={fmt(q['saturation_threshold_v'])} V ? {result['status']}")
    result['equations'] = text
    result['graphs'] = build_graphs(result)
    return result
