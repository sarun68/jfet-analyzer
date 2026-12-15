'use strict';

const form = document.querySelector('#analyzer-form');
const statusBox = document.querySelector('#status');
const buttons = [...form.querySelectorAll('button')];
const results = document.querySelector('#results');
const graphContent = document.querySelector('#graph-content');
const graphEmpty = document.querySelector('#graph-empty');
let requestNumber = 0;
let controller;

function status(kind, title, message) {
  statusBox.className = `status ${kind}`;
  document.querySelector('#status-title').textContent = title;
  document.querySelector('#status-message').textContent = message;
}

function clearResults() {
  results.hidden = true;
  graphContent.hidden = true;
  graphEmpty.hidden = false;
}

function busy(value) {
  buttons.forEach(button => { button.disabled = value; });
  form.setAttribute('aria-busy', String(value));
}

function invalidate() {
  requestNumber += 1;
  controller?.abort();
  busy(false);
  clearResults();
  status('neutral', 'ข้อมูลเปลี่ยนแล้ว · รอคำนวณใหม่', 'กดคำนวณเพื่อดูผลจากค่าล่าสุด');
}

form.addEventListener('input', invalidate);
form.addEventListener('invalid', () => {
  invalidate();
  status('error', 'กรุณาตรวจสอบค่าที่กรอก', 'กรอกตัวเลขให้ครบและอยู่ในขอบเขตของแต่ละพารามิเตอร์');
}, true);

function number(value) {
  if (value === 0) return '0';
  if (Math.abs(value) >= 1e6 || Math.abs(value) < 1e-4) return value.toExponential(3);
  return value.toFixed(6).replace(/\.?0+$/, '');
}

function svgElement(tag, attributes, text) {
  const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  if (text !== undefined) element.textContent = text;
  return element;
}

function drawGraph(data) {
  const svg = document.querySelector('#transfer-graph');
  svg.querySelectorAll(':scope > g').forEach(group => group.remove());
  const group = svgElement('g', {});
  const xs = data.curve.vgs_v, ys = data.curve.id_ma;
  const vp = xs[0], idss = ys[ys.length - 1];
  // Only coordinates are calculated here; curve/point currents come from Python.
  const x = v => 68 + (1 - v / vp) * 660;
  const y = i => 290 - (i / idss) * 252;
  for (let tick = 0; tick <= 4; tick += 1) {
    const fraction = tick / 4;
    const px = 68 + fraction * 660, py = 290 - fraction * 252;
    group.append(svgElement('line', { x1: px, y1: 38, x2: px, y2: 290, stroke: '#e7edef' }));
    group.append(svgElement('line', { x1: 68, y1: py, x2: 728, y2: py, stroke: '#e7edef' }));
    group.append(svgElement('text', { x: px, y: 312, 'text-anchor': 'middle' }, number(vp * (1 - fraction))));
    group.append(svgElement('text', { x: 57, y: py + 4, 'text-anchor': 'end' }, number(idss * fraction)));
  }
  group.append(svgElement('text', { x: 68, y: 20 }, 'ID (mA)'));
  group.append(svgElement('text', { x: 728, y: 341, 'text-anchor': 'end' }, 'VGS (V)'));
  const path = xs.map((v, i) => `${i === 0 ? 'M' : 'L'}${x(v)},${y(ys[i])}`).join(' ');
  group.append(svgElement('path', { d: path, fill: 'none', stroke: '#087b70', 'stroke-width': 3 }));
  function marker(vgs, current, color, radius) {
    if (vgs < vp || vgs > 0) return;
    const circle = svgElement('circle', { cx: x(vgs), cy: y(current), r: radius, fill: color, stroke: 'white', 'stroke-width': 2 });
    circle.append(svgElement('title', {}, `VGS ${number(vgs)} V; ID ${number(current)} mA`));
    group.append(circle);
  }
  const q = data.self_bias;
  if (q.model_applicable) marker(q.vgs_v, q.id_ma, '#d09438', 8);
  marker(data.transfer.vgs_v, data.transfer.id_ma, '#517eaa', 4);
  document.querySelector('#q-legend').hidden = !q.model_applicable;
  document.querySelector('#probe-result').textContent = `${number(data.transfer.id_ma)} mA`;
  svg.append(group);
}

function validateResponse(data) {
  const curve = data?.curve, q = data?.self_bias, point = data?.transfer;
  if (!Array.isArray(curve?.vgs_v) || !Array.isArray(curve?.id_ma) || curve.vgs_v.length < 2 ||
      curve.vgs_v.length !== curve.id_ma.length || typeof q?.model_applicable !== 'boolean' ||
      ![...curve.vgs_v, ...curve.id_ma, point?.id_ma, point?.vgs_v,
        q?.id_ma, q?.vgs_v, q?.vds_v, q?.saturation_threshold_v].every(Number.isFinite) ||
      curve.vgs_v[0] >= 0 || curve.id_ma.at(-1) <= 0) {
    throw new Error('ข้อมูลตอบกลับจาก Python ไม่ถูกต้อง กรุณาลองคำนวณอีกครั้ง');
  }
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  controller?.abort();
  controller = new AbortController();
  const currentRequest = ++requestNumber;
  const payload = Object.fromEntries(new FormData(form).entries());
  for (const key of Object.keys(payload)) payload[key] = Number(payload[key]);
  clearResults();
  busy(true);
  status('neutral', 'กำลังคำนวณด้วย Python…', 'กำลังตรวจ Physical Root และเงื่อนไข Saturation');
  try {
    const response = await fetch('/api/analyze', { method: 'POST',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload), signal: controller.signal });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Python ไม่สามารถคำนวณชุดข้อมูลนี้ได้');
    validateResponse(data);
    if (currentRequest !== requestNumber) return;
    const q = data.self_bias;
    document.querySelector('#id-result').textContent = number(q.id_ma);
    document.querySelector('#vgs-result').textContent = number(q.vgs_v);
    document.querySelector('#vds-result').textContent = number(q.vds_v);
    document.querySelector('#current-label').textContent = q.model_applicable ? 'IDQ' : 'ID · candidate';
    document.querySelector('#region-equation').textContent = `${number(q.vds_v)} V ${q.model_applicable ? '≥' : '<'} ${number(q.saturation_threshold_v)} V`;
    drawGraph(data);
    results.hidden = false;
    graphContent.hidden = false;
    graphEmpty.hidden = true;
    if (q.model_applicable) {
      status('success', 'SATURATION · ใช้แบบจำลองได้', 'พบ Q-point ในช่วงทางฟิสิกส์ และ VDS ≥ VGS − VP');
    } else {
      status('warning', 'WARNING · Model not applicable', 'ค่าที่แสดงเป็น Candidate ไม่ใช่ Q-point จริง เพราะ VDS < VGS − VP โปรแกรมไม่คำนวณจุดทำงานนอก Saturation');
    }
  } catch (error) {
    if (error.name === 'AbortError' || currentRequest !== requestNumber) return;
    clearResults();
    status('error', 'ยังคำนวณไม่ได้', error instanceof TypeError
      ? 'เชื่อมต่อ Python ไม่ได้ ตรวจว่า Terminal ยังรัน python -m src.web อยู่ แล้วลองอีกครั้ง'
      : error.message);
  } finally {
    if (currentRequest === requestNumber) busy(false);
  }
});

document.querySelectorAll('[data-preset]').forEach(button => {
  button.addEventListener('click', () => {
    invalidate();
    const values = { idss_ma: 8, vp_v: -4, vgs_v: -2, vdd_v: Number(button.dataset.preset), rd_kohm: 2, rs_kohm: 1 };
    for (const [key, value] of Object.entries(values)) form.elements.namedItem(key).value = value;
    form.requestSubmit();
  });
});
