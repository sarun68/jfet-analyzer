export function format(value) {
  if (!Number.isFinite(value)) return '—';
  if (value === 0) return '0';
  if (Math.abs(value) >= 1e6 || Math.abs(value) < 1e-4) return value.toExponential(3);
  return value.toFixed(6).replace(/\.?0+$/, '');
}

export function node(tag, attributes = {}, text) {
  const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, String(value));
  if (text !== undefined) element.textContent = text;
  return element;
}

export function renderPlot(svg, graph) {
  const { x_min: lo, x_max: hi, y_max: top } = graph;
  if (![lo, hi, top, hi - lo].every(Number.isFinite) || hi <= lo || top <= 0) throw new Error('ช่วงกราฟไม่ถูกต้อง');
  const group = node('g');
  const px = value => 78 + ((value - lo) / (hi - lo)) * 642;
  const py = value => 284 - (value / top) * 246;
  group.append(node('title', {}, `${graph.x_label} / ${graph.y_label}`));
  for (let i = 0; i <= 4; i += 1) {
    const t = i / 4, x = 78 + t * 642, y = 284 - t * 246;
    group.append(node('line', { x1: x, y1: 38, x2: x, y2: 284, stroke: '#e3eaed' }));
    group.append(node('line', { x1: 78, y1: y, x2: 720, y2: y, stroke: '#e3eaed' }));
    group.append(node('text', { x, y: 308, 'text-anchor': 'middle' }, format(lo * (1 - t) + hi * t)));
    group.append(node('text', { x: 65, y: y + 4, 'text-anchor': 'end' }, format(top * t)));
  }
  group.append(node('text', { x: 78, y: 20 }, graph.y_label));
  group.append(node('text', { x: 720, y: 338, 'text-anchor': 'end' }, graph.x_label));
  const colors = { device: '#087b70', bias: '#bc7c34', load: '#517eaa' };
  for (const series of graph.series) {
    const path = series.points.map((p, i) => {
      if (![p.x, p.y, px(p.x), py(p.y)].every(Number.isFinite)) throw new Error('ข้อมูลกราฟเกินช่วงตัวเลข');
      return `${i === 0 ? 'M' : 'L'}${px(p.x)},${py(p.y)}`;
    }).join(' ');
    group.append(node('path', { d: path, fill: 'none', stroke: colors[series.kind] || '#647a88',
      'stroke-width': series.kind === 'device' ? 3 : 2, 'stroke-dasharray': series.kind === 'bias' ? '8 4' : 'none' }));
  }
  if (graph.marker) {
    const p = graph.marker, x = px(p.x), y = py(p.y);
    if (![x, y].every(Number.isFinite)) throw new Error('ตำแหน่งจุดทำงานไม่ถูกต้อง');
    const candidate = p.kind === 'candidate';
    const color = p.kind === 'q' ? '#173b51' : p.kind === 'cutoff' ? '#7b8892' : '#bf792a';
    group.append(node('path', { d: `M${x},284V${y}H78`, fill: 'none', stroke: '#90a6b1', 'stroke-dasharray': '4 4' }));
    const circle = node('circle', { cx: x, cy: y, r: 6, fill: candidate ? 'white' : color,
      stroke: candidate ? color : 'white', 'stroke-width': 3, 'stroke-dasharray': candidate ? '3 2' : 'none' });
    circle.append(node('title', {}, `${p.kind}: ${format(p.x)} V, ${format(p.y)} mA`));
    group.append(circle);
    group.append(node('text', { x: Math.max(85, Math.min(x + 10, 640)), y: Math.max(30, y - 13), fill: color },
      candidate ? 'Candidate' : p.kind === 'cutoff' ? 'Cutoff' : 'Q'));
  }
  svg.replaceChildren(group);
}
