"""Worksheet cases, returned as fresh dictionaries for editable studies."""

PAIRS = {
    ('jfet', 'fixed'): 'EE01', ('jfet', 'self'): 'EE02', ('jfet', 'divider'): 'EE03',
    ('dmos', 'fixed'): 'EE04', ('dmos', 'self'): 'EE05', ('dmos', 'divider'): 'EE06',
    ('emos', 'fixed'): 'EE07', ('emos', 'divider'): 'EE08', ('emos', 'feedback'): 'EE09',
}
DEVICE_NAMES = {'jfet': 'JFET', 'dmos': 'd-MOSFET', 'emos': 'e-MOSFET'}
BIAS_NAMES = {'fixed': 'Fixed Bias', 'self': 'Self-Bias',
              'divider': 'Voltage Divider', 'feedback': 'Drain Feedback'}


def presets() -> list[dict]:
    examples = [
        ('jfet', 'fixed', dict(vdd_v=15, rd_kohm=2, vg_v=-2)),
        ('jfet', 'self', dict(vdd_v=15, rd_kohm=2, rs_kohm=1)),
        ('jfet', 'divider', dict(vdd_v=15, rd_kohm=1, rs_kohm=1, r1_kohm=400, r2_kohm=100)),
        ('dmos', 'fixed', dict(vdd_v=15, rd_kohm=0.5, vg_v=1)),
        ('dmos', 'self', dict(vdd_v=15, rd_kohm=0.5, rs_kohm=1)),
        ('dmos', 'divider', dict(vdd_v=15, rd_kohm=0.5, rs_kohm=0.2, r1_kohm=400, r2_kohm=100)),
        ('emos', 'fixed', dict(vdd_v=15, rd_kohm=2, vt_v=2, k_ma_v2=1, vg_v=4)),
        ('emos', 'divider', dict(vdd_v=15, rd_kohm=2, rs_kohm=0.5, vt_v=2, k_ma_v2=0.5,
                                 r1_kohm=200, r2_kohm=100)),
        ('emos', 'feedback', dict(vdd_v=12, rd_kohm=2, vt_v=2, k_ma_v2=1)),
    ]
    output = []
    for device, bias, values in examples:
        params = {'device': device, 'bias': bias, 'rs_kohm': 0, **values}
        if device != 'emos':
            params.update(idss_ma=8, vp_v=-4)
        if bias != 'divider':
            params['rg_kohm'] = 1000
        output.append({'id': PAIRS[(device, bias)],
                       'name': f'{DEVICE_NAMES[device]} · {BIAS_NAMES[bias]}', 'parameters': params})
    return output
