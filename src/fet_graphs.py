"""Engineering graph data on separate VGS–ID and VDS–ID coordinates."""

import math

from .fet_model import threshold, transfer_current


def _point(x, y):
    if not math.isfinite(x) or not math.isfinite(y):
        raise ValueError('Graph values exceed floating-point range')
    return {'x': x, 'y': y}


def _graph(x_min, x_max, y_max, x_label, series, marker):
    if not all(math.isfinite(v) for v in [x_min, x_max, y_max, x_max - x_min]):
        raise ValueError('Graph range exceeds floating-point precision')
    if x_max <= x_min or y_max <= 0:
        raise ValueError('Graph range is not numerically resolvable')
    return dict(x_min=x_min, x_max=x_max, y_max=y_max, x_label=x_label,
                y_label='ID (mA)', series=series, marker=marker)


def build_graphs(result: dict) -> dict:
    p, q = result['parameters'], result['q_point']
    device = p['device']
    model = {key: value for key, value in p.items() if key != 'device'}
    boundary = threshold(device, p)
    a, b = result['bias_a_v'], result['bias_b_kohm']
    qvgs = q['vgs_v'] if q else boundary
    if device == 'jfet':
        end = 0.0
    elif device == 'dmos':
        end = max(1.0, qvgs + abs(boundary) * 0.25)
    else:
        end = max(boundary * 2, qvgs + boundary * 0.5)
    start = min(0.0, boundary * 1.2, qvgs)
    xs = [start * (1 - i / 200) + end * (i / 200) for i in range(201)]
    if q and not (device == 'jfet' and qvgs > 0):
        xs = sorted(set(xs + [qvgs]))
    curve = [_point(x, transfer_current(device, x, **model)) for x in xs]
    ymax = max(max(point['y'] for point in curve), q['id_ma'] if q else 0, 1e-9) * 1.15
    xmin, xmax = min(start, a), max(end, a)
    if b == 0:
        bias = [_point(a, 0), _point(a, ymax)]
    else:
        first = max(0.0, (a - xmax) / b)
        last = min(ymax, (a - xmin) / b)
        bias = [_point(a - b * first, first), _point(a - b * last, last)]
    kind = {'MODEL_VALID': 'q', 'CUTOFF': 'cutoff', 'MODEL_WARNING': 'candidate'}.get(result['status'])
    marker = _point(qvgs, q['id_ma']) | {'kind': kind} if q else None
    transfer = _graph(xmin, xmax, ymax, 'VGS (V)',
                      [{'name': 'Device transfer', 'kind': 'device', 'points': curve},
                       {'name': 'Circuit bias relation', 'kind': 'bias', 'points': bias}], marker)
    total_r = p['rd_kohm'] + p['rs_kohm']
    minimum = min(0.0, q['vds_v']) if q else 0.0
    load = [_point(minimum, (p['vdd_v'] - minimum) / total_r), _point(p['vdd_v'], 0)]
    drain_marker = _point(q['vds_v'], q['id_ma']) | {'kind': kind} if q else None
    drain = _graph(minimum, p['vdd_v'], max(load[0]['y'], 1e-9) * 1.15,
                   'VDS (V)', [{'name': 'DC drain load line', 'kind': 'load', 'points': load}], drain_marker)
    return {'transfer': transfer, 'drain': drain}
