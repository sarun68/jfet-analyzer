import { format, renderPlot } from '/plots.js';
import { renderCircuit } from '/circuit.js';

const $ = selector => document.querySelector(selector);
const form = $('#fet-form');
const names = { jfet: 'JFET', dmos: 'd-MOSFET', emos: 'e-MOSFET', fixed: 'Fixed Bias',
  self: 'Self-Bias', divider: 'Voltage Divider', feedback: 'Drain Feedback' };
const descriptions = { fixed: 'Source อ้างกราวด์ · VGS = VG', self: 'Gate อ้างกราวด์ · VGS = −ID × RS',
  divider: 'VG จาก R1/R2 · VGS = VG − ID × RS', feedback: 'Gate เชื่อม Drain ผ่าน RG · VG ≈ VD' };
const messages = {
  MODEL_VALID: ['success', 'MODEL_VALID · Saturation', 'พบ Physical Root และผ่านเงื่อนไข Saturation ตาม ideal model'],
  CUTOFF: ['neutral', 'CUTOFF · อุปกรณ์ไม่นำกระแส', 'VGS ไม่เกินแรงดันเปิด/ปิดที่กำหนด จึงให้ ID = 0 ไม่ใช้สมการนำกระแสต่อไป'],
  MODEL_WARNING: ['warning', 'WARNING · Candidate เท่านั้น', 'VDS ต่ำกว่า VGS − threshold ผลนี้ไม่ใช่ Q-point จริงนอก Saturation และยังไม่ได้แก้โมเดล Ohmic/Triode'],
  NO_PHYSICAL_ROOT: ['warning', 'NO_PHYSICAL_ROOT · ไม่พบรากในช่วงที่รองรับ', 'วงจรนี้ไม่มีรากที่ทำให้ JFET มี VGS ≤ 0 V ห้ามขยาย Shockley ไปช่วง Gate forward bias'],
};
let examples = [], sequence = 0, controller;

function status(kind, title, message) {
  $('#status').className = `status ${kind}`;
  $('#status-title').textContent = title;
  $('#status-message').textContent = message;
}
function busy(value) {
  $('#calculate').disabled = value || examples.length === 0;
  $('#load-preset').disabled = value;
  $('#warning-demo').disabled = value;
  form.setAttribute('aria-busy', String(value));
}
function clear() {
  $('#results').hidden = true; $('#graph-content').hidden = true; $('#graph-empty').hidden = false;
  $('#equations').replaceChildren(); $('#equation-empty').hidden = false;
}
function parameters() {
  const values = Object.fromEntries(new FormData(form));
  for (const key of Object.keys(values)) if (!['device', 'bias'].includes(key)) values[key] = Number(values[key]);
  if (!('rs_kohm' in values)) values.rs_kohm = 0;
  return values;
}
function invalidate() {
  sequence += 1; controller?.abort(); busy(false); clear();
  status('neutral', 'Input เปลี่ยนแล้ว · รอคำนวณใหม่', 'ผลเก่าถูกซ่อนเพื่อไม่ให้สับสนกับชุดพารามิเตอร์ปัจจุบัน');
  renderCircuit($('#circuit'), parameters());
}
function setGroups() {
  const device = $('#device').value, bias = $('#bias').value;
  const shown = { depletion: device !== 'emos', enhancement: device === 'emos', source: ['self', 'divider'].includes(bias),
    fixed: bias === 'fixed', divider: bias === 'divider', gate: bias !== 'divider' };
  for (const fieldset of form.querySelectorAll('[data-group]')) {
    fieldset.hidden = !shown[fieldset.dataset.group]; fieldset.disabled = fieldset.hidden;
  }
  const example = examples.find(e => e.parameters.device === device && e.parameters.bias === bias);
  $('#case-label').textContent = example?.id || '—';
  $('#preset').value = example?.id || '';
  $('#bias-summary').textContent = descriptions[bias];
  $('#schematic-label').textContent = `${names[device]} · ${names[bias]}`;
}
function applyExample(example) {
  $('#device').value = example.parameters.device;
  const choices = examples.filter(e => e.parameters.device === example.parameters.device);
  $('#bias').replaceChildren(...choices.map(e => new Option(names[e.parameters.bias], e.parameters.bias)));
  $('#bias').value = example.parameters.bias;
  for (const [name, value] of Object.entries(example.parameters)) {
    const field = form.elements.namedItem(name); if (field) field.value = value;
  }
  setGroups(); invalidate();
}
$('#device').addEventListener('change', () => {
  const device = $('#device').value;
  const choice = examples.find(e => e.parameters.device === device && e.parameters.bias === $('#bias').value)
    || examples.find(e => e.parameters.device === device);
  if (choice) applyExample(choice);
});
$('#bias').addEventListener('change', () => {
  const choice = examples.find(e => e.parameters.device === $('#device').value && e.parameters.bias === $('#bias').value);
  if (choice) applyExample(choice);
});
form.addEventListener('input', () => { if (examples.length) invalidate(); });
form.addEventListener('invalid', () => {
  invalidate(); status('error', 'กรุณาตรวจสอบค่าที่กรอก', 'ต้องกรอกตัวเลขให้ครบตามวงจรที่เลือก และอยู่ในขอบเขตที่ระบุ');
}, true);

function show(data) {
  const message = messages[data.status];
  if (!message || !data.graphs || !Array.isArray(data.equations)) throw new Error('ข้อมูลตอบกลับจาก Python ไม่ถูกต้อง');
  const q = data.q_point;
  if (q && !Object.values(q).every(Number.isFinite)) throw new Error('ผลคำนวณเกินช่วงตัวเลข');
  renderPlot($('#transfer-graph'), data.graphs.transfer);
  renderPlot($('#drain-graph'), data.graphs.drain);
  $('#graph-content').hidden = false; $('#graph-empty').hidden = true;
  $('#results').hidden = !q;
  if (q) {
    for (const key of ['id', 'vgs', 'vds', 'vg', 'vs', 'vd']) {
      const value = q[key === 'id' ? 'id_ma' : `${key}_v`];
      $(`#${key}-result`).textContent = `${format(value)}${['vg', 'vs', 'vd'].includes(key) ? ' V' : ''}`;
    }
    $('#result-case').textContent = `${data.case_id} / ${names[data.device]} · ${names[data.bias]}`;
    $('#point-type').textContent = data.status === 'MODEL_VALID' ? 'Q-point' : data.status === 'CUTOFF' ? 'Cutoff operating point' : 'Candidate / NOT a verified Q-point';
    $('#region-equation').textContent = data.status === 'CUTOFF' ? 'ID = 0 · Cutoff' : `${format(q.vds_v)} V ${data.status === 'MODEL_VALID' ? '≥' : '<'} ${format(q.saturation_threshold_v)} V`;
  }
  const label = data.status === 'MODEL_VALID' ? '● Q-point คำนวณจริง' : data.status === 'CUTOFF' ? '● Cutoff (ID = 0)' : data.status === 'MODEL_WARNING' ? '◌ Candidate · ไม่ใช่ Q จริง' : 'ไม่มี Physical Root';
  document.querySelectorAll('.marker-label').forEach(el => { el.textContent = label; });
  $('#equations').replaceChildren(...data.equations.map(equation => {
    const li = document.createElement('li'); li.textContent = equation; return li;
  }));
  $('#equation-empty').hidden = true;
  renderCircuit($('#circuit'), data.parameters);
  status(...message);
}

form.addEventListener('submit', async event => {
  event.preventDefault(); controller?.abort(); controller = new AbortController();
  const current = ++sequence, payload = parameters();
  clear(); busy(true); status('neutral', 'กำลังคำนวณด้วย Python…', 'ตรวจ Device Model, Physical Root และ Operating Region');
  try {
    const response = await fetch('/api/fet/analyze', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload), signal: controller.signal });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'ไม่สามารถคำนวณชุดข้อมูลนี้ได้');
    if (current === sequence) show(data);
  } catch (error) {
    if (error.name === 'AbortError' || current !== sequence) return;
    clear(); status('error', 'ยังคำนวณไม่ได้', error instanceof TypeError
      ? 'เชื่อมต่อ Python ไม่ได้ กรุณาตรวจว่า Terminal ยังรัน python -m src.web แล้วลองอีกครั้ง' : error.message);
  } finally { if (current === sequence) busy(false); }
});

async function initialize() {
  try {
    const response = await fetch('/api/fet/presets');
    if (!response.ok) throw new Error('โหลดกรณีศึกษาไม่สำเร็จ');
    examples = (await response.json()).presets;
    if (!Array.isArray(examples) || examples.length !== 9) throw new Error('ข้อมูลกรณีศึกษาไม่ครบ');
    $('#preset').replaceChildren(...examples.map(e => new Option(`${e.id} · ${e.name}`, e.id)));
    applyExample(examples.find(e => e.id === 'EE02')); busy(false);
    status('neutral', 'พร้อมสำรวจ FET ทั้งสามชนิด', 'เลือกวงจร กรอกค่า แล้วกดคำนวณ หรือโหลดตัวอย่าง EE01–EE09');
  } catch (error) { examples = []; busy(false); status('error', 'โหลดระบบไม่สำเร็จ', `${error.message} · ตรวจ Python แล้วกดโหลดตัวอย่างเพื่อลองใหม่`); }
}
$('#load-preset').addEventListener('click', async () => {
  if (!examples.length) { await initialize(); return; }
  const example = examples.find(e => e.id === $('#preset').value);
  if (example) { applyExample(example); form.requestSubmit(); }
});
$('#warning-demo').addEventListener('click', () => {
  const example = examples.find(e => e.id === 'EE02');
  if (!example) return;
  applyExample(example); $('#vdd_v').value = 6; invalidate(); form.requestSubmit();
});
renderCircuit($('#circuit'), parameters());
initialize();
