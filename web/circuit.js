import { node, format } from '/plots.js';

export function renderCircuit(svg, p) {
  const g = node('g', { fill: 'none', stroke: '#385e73', 'stroke-width': 2, 'stroke-linejoin': 'round' });
  const wire = d => g.append(node('path', { d }));
  const text = (x, y, content, anchor = 'start') => g.append(node('text', { x, y, fill: '#294d60', stroke: 'none', 'text-anchor': anchor }, content));
  const resistor = (x, y, name, value) => {
    g.append(node('rect', { x: x - 9, y, width: 18, height: 40, fill: 'white' }));
    text(x + 17, y + 18, name); text(x + 17, y + 33, `${format(Number(value))} kΩ`);
  };
  const ground = (x, y) => { wire(`M${x},${y}v7m-13,0h26m-22,5h18m-14,5h10`); };
  // Common drain/source topology. RD is always between VDD and Drain.
  wire('M350,34V60'); resistor(350, 60, 'RD', p.rd_kohm); wire('M350,100V155');
  text(350, 22, `+VDD ${format(Number(p.vdd_v))} V`, 'middle');
  wire('M350,155V165M350,225V250');
  text(368, 148, 'D'); text(368, 248, 'S'); text(286, 178, 'G');
  if (p.device === 'jfet') {
    wire('M350,165V225M280,195H350');
    g.append(node('path', { d: 'M330,187L350,195L330,203Z', fill: '#385e73', stroke: 'none' }));
    text(380, 200, 'N-JFET');
  } else {
    wire('M280,195H320M320,172V218');
    g.append(node('path', { d: 'M350,165V225', 'stroke-width': 3,
      'stroke-dasharray': p.device === 'emos' ? '12 8' : 'none' }));
    text(375, 197, p.device === 'emos' ? 'N-eMOS' : 'N-dMOS');
    text(375, 214, 'IG ≈ 0');
  }
  // All ground references share the same bottom conductor.
  const sourceResistor = p.bias === 'self' || p.bias === 'divider';
  if (sourceResistor) {
    wire('M350,250V280'); resistor(350, 280, 'RS', p.rs_kohm); wire('M350,320V378');
  } else {
    wire('M350,250V378'); text(365, 300, 'RS = 0');
  }
  ground(350, 378); text(350, 414, 'GND', 'middle');
  if (p.bias === 'divider') {
    wire('M350,40H175V75'); resistor(175, 75, 'R1', p.r1_kohm);
    wire('M175,115V195H280M175,195V280'); resistor(175, 280, 'R2', p.r2_kohm);
    wire('M175,320V378H350');
    g.append(node('circle', { cx: 175, cy: 195, r: 3, fill: '#385e73' }));
    text(160, 186, 'VG', 'end');
  } else if (p.bias === 'feedback') {
    wire('M350,135H265M215,135H120V195H280');
    g.append(node('rect', { x: 215, y: 126, width: 50, height: 18, fill: 'white' }));
    text(240, 115, `RG ${format(Number(p.rg_kohm))} kΩ`, 'middle');
    g.append(node('circle', { cx: 350, cy: 135, r: 3, fill: '#385e73' }));
    text(120, 243, 'Gate → Drain'); text(120, 264, 'VG ≈ VD');
  } else {
    wire('M280,195H175V245'); resistor(175, 245, 'RG', p.rg_kohm);
    if (p.bias === 'fixed') {
      wire('M175,285V312');
      g.append(node('circle', { cx: 175, cy: 332, r: 20, fill: 'white' }));
      text(175, 328, '+', 'middle'); text(175, 344, '−', 'middle');
      text(110, 337, `VG ${format(Number(p.vg_v))} V`, 'end');
      wire('M175,352V378H350');
    } else {
      wire('M175,285V378H350'); text(95, 335, 'VG ≈ 0 V');
    }
  }
  svg.replaceChildren(node('title', {}, `${p.device} ${p.bias} bias circuit`), g);
}
