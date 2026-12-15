# N-Channel JFET DC Transfer & Self-Bias Analyzer

สถานะ: ผู้ใช้ตรวจและอนุมัติ Design ในบทสนทนาแล้ว

> ส่วนขยายภายหลัง: ผู้ใช้ขอหน้าเว็บและเลือกให้เชื่อม Python เดิม รายละเอียดอยู่ใน `superpowers/specs/2026-12-15-jfet-web-design.md` ข้อ Out-of-Scope เรื่อง Web UI ด้านล่างเป็นขอบเขต CLI ตั้งต้น ไม่ใช่ข้อห้ามของส่วนขยายที่ผู้ใช้ขอใหม่ เว็บเรียก model เดิมโดยไม่เปลี่ยนสมการหรือ CLI

## เป้าหมายและ Problem Statement

โปรแกรม Python CLI สำหรับนักศึกษาวิศวกรรมไฟฟ้าปี 2 ใช้ตรวจ Transfer Characteristic และ DC Self-Bias ของ N-channel JFET ตาม Shockley model ช่วยลดความผิดพลาดเรื่องเครื่องหมาย หน่วย และการเลือกราก โดยแสดงข้อจำกัดทางฟิสิกส์อย่างชัดเจน อ้างอิงแนวคิดผู้ใช้ใน `ideas.md`

## Scope และข้อจำกัด

- JFET หนึ่งชุดพารามิเตอร์ต่อการรัน, Gate ต่อกราวด์, IG ประมาณศูนย์
- หน่วยทั้งระบบ: mA, kΩ, V จึงคูณกระแสกับความต้านทานได้แรงดัน V
- มี CLI, กราฟ PNG, การตรวจ Transfer รายจุด และ Self-Bias solver
- ใช้ Python standard library และ matplotlib สำหรับกราฟเท่านั้น
- ไม่ทำ AC analysis, P-channel, MOSFET, Web UI, SPICE หรือโมเดล Ohmic
- ห้ามแสดงผลนอกขอบเขตโมเดลเป็น Q-point ที่เชื่อถือได้
- ไม่สร้างหลักฐานว่าเป็นการตรวจด้วยมือของนักศึกษาหาก AI เป็นผู้รัน; ผลรันอัตโนมัติกับการตรวจของผู้ใช้ต้องแยกกัน

## Approaches และ Design Decisions

1. **CLI + matplotlib (เลือก):** ตรงกับ Scope ของผู้ใช้ รันทดสอบซ้ำง่ายและไม่ต้องใช้ Notebook server; Jupyter เหมาะกับการอ่านสมการต่อเนื่อง แต่เพิ่มเครื่องมือที่ไม่จำเป็นสำหรับขอบเขตนี้
2. **Bisection (ผู้ใช้ยอมรับ):** บีบช่วงกระแสให้อยู่ในขอบเขตฟิสิกส์ตั้งแต่ต้น สูตรกำลังสองใช้ตรวจอ้างอิงในเอกสารได้แต่ต้องกรองรากและระวัง numerical cancellation
3. **Warning เมื่อโมเดลไม่ผ่าน (ผู้ใช้ยอมรับ):** รายงาน candidate เพื่ออธิบายการตรวจเงื่อนไข ไม่คำนวณหรืออ้างจุดทำงานจริงใน Ohmic
4. **Transfer รายจุดและ Input Validation (ผู้ใช้ยอมรับ):** รับ VGS เพิ่มเพื่อทดสอบ J1–J3/J6 ได้ตรงกรณี

รายละเอียด CLI, ชื่อโมดูล และ tolerance ด้านล่างเป็นข้อเสนอของ AI สำหรับให้ผู้ใช้ตรวจใน Design นี้

## Functional Requirements

| ID | Input → Behavior → Output |
|---|---|
| FR-01 | IDSS, VP, VGS → ตรวจค่าก่อนใช้ Shockley → ID (mA) หรือ error |
| FR-02 | IDSS, VP, จำนวนจุด → สร้างข้อมูล VP ถึง 0 รวมปลายทั้งสอง → กราฟ ID (mA) vs VGS (V) เป็น PNG |
| FR-03 | IDSS, VP, VDD, RD, RS → หา Physical Root → IDQ, VGSQ, VDSQ พร้อมหน่วย |
| FR-04 | ผล candidate → ตรวจ VDS >= VGS - VP → SATURATION หรือ WARNING / Model not applicable |
| FR-05 | อินพุตผิด → ข้อความอธิบาย error และ exit code ไม่เป็นศูนย์ ไม่พิมพ์ผลสำเร็จ |

## Non-functional Requirements

- NFR-01: ชื่อพารามิเตอร์ในฟังก์ชัน/CLI และข้อความผลลัพธ์ต้องบอกหน่วยชัดเจน
- NFR-02: แยก model, solver, plot และ CLI เพื่อทดสอบการคำนวณโดยไม่เปิดหน้าต่างกราฟ
- NFR-03: ผลคำนวณชุดตัวอย่างคลาดเคลื่อนจาก reference ไม่เกิน 1e-6 mA / V; แสดงอย่างน้อย 6 ตำแหน่งทศนิยม
- NFR-04: รันได้บน Windows ด้วย Python 3.10+ โดยไม่ต้องมีเว็บหรือ SPICE; ใช้ unittest ใน standard library

## Input Contract

ทุกค่าต้องเป็นตัวเลข finite ไม่รับ NaN/Infinity

| Input | หน่วย | ขอบเขต |
|---|---|---|
| IDSS | mA | > 0 |
| VP | V | < 0 |
| VGS รายจุด | V | <= 0; ถ้า <= VP คืน ID = 0 |
| VDD | V | > 0 |
| RD | kΩ | >= 0 |
| RS | kΩ | >= 0; รองรับ RS = 0 แยกต่างหาก |
| points | จำนวนจุด | จำนวนเต็ม 2–10001; ค่าเริ่มต้น 201 |
| output | path | ตำแหน่ง PNG ที่เขียนได้; สร้าง parent directory หากยังไม่มี |

ค่าผิด, การคำนวณ overflow/non-finite, solver ไม่ลู่เข้า หรือการเขียนกราฟล้มเหลว ต้องจบเป็น error ที่อธิบายได้ ไม่ใช่ success

## สมการและ Solver

- Transfer: ID = IDSS * (1 - VGS/VP)^2 เมื่อ VP < VGS <= 0; VGS <= VP คืน 0 และ VGS > 0 เป็น error
- Curve เป็น ideal saturation transfer characteristic ไม่อ้างว่าใช้ได้ทุก VDS
- Self-Bias: VGS = -ID*RS และ VDS = VDD - ID*(RD+RS)
- เมื่อ RS > 0: bisection บน [0, min(IDSS, -VP/RS)] ของ f(ID) = ID - transfer(IDSS, VP, -ID*RS)
- f ต่อเนื่องและเพิ่มอย่างเคร่งครัดในช่วงฟิสิกส์ มีเครื่องหมายลบ/บวกที่ปลายช่วง จึงมีรากเดียว; รากนอกช่วงไม่ถูกนำมาพิจารณา
- ใช้ tolerance ช่วงกระแส 1e-10 mA, ไม่เกิน 256 iterations; เพิ่มเงื่อนไขความกว้างช่วงแรงดัน <= 1e-9 V และ relative residual |f(ID)/IDSS| <= 1e-10 เพื่อไม่หยุดเร็วเกินไปเมื่อกระแสเล็กและ R ใหญ่ หากได้ราก exact ให้คืนได้ทันที; หาก midpoint ไม่เปลี่ยนและยังไม่ผ่านเกณฑ์ให้ error
- ปฏิเสธช่วงกระแสที่ underflow เป็นศูนย์ ไม่รายงานเป็นรากสำเร็จ การเพิ่มเกณฑ์ความแม่นยำนี้แก้ปัญหาที่พบในการ review โดยคง Scope เดิม
- เมื่อ RS = 0: ID = IDSS, VGS = 0 โดยไม่ใช้ bisection
- ตรวจ Saturation ด้วย VDS >= VGS - VP โดยใช้ค่าที่ไม่ปัดเศษ; equality ผ่าน ไม่บวก tolerance เพื่อให้ผลที่ต่ำกว่าเกณฑ์กลายเป็น valid
- เมื่อไม่ผ่าน คืน candidate และ warning เท่านั้น ไม่แก้สมการ Ohmic หรือสรุป region จริงของวงจรจาก candidate

## Output Contract และ CLI

เสนอคำสั่งรันจาก project root:

```powershell
python -m src.cli transfer --idss-ma 8 --vp-v -4 --vgs-v -2
python -m src.cli transfer --idss-ma 8 --vp-v -4 --points 201 --output outputs/transfer_curve.png
python -m src.cli self-bias --idss-ma 8 --vp-v -4 --vdd-v 15 --rd-kohm 2 --rs-kohm 1
```

- `transfer` ถ้ามี VGS ให้แสดง ID รายจุด; ถ้ามี output ให้สร้างกราฟ; ถ้าไม่ระบุทั้งสองอย่างให้บันทึกกราฟที่ `outputs/transfer_curve.png`
- `self-bias` แสดง ID, VGS, VDS, saturation threshold และ status; กรณี valid ใช้ชื่อ Q-point, กรณี warning ติดป้าย Candidate / NOT a verified Q-point ให้ชัดเจน
- Solver คืน structured result ที่มี id_ma, vgs_v, vds_v, saturation_threshold_v, model_applicable, status และ warning
- Exit code: 0 = valid result/transfer สำเร็จ, 1 = model warning, 2 = invalid input หรือ operational error
- Plot ใช้ backend แบบไม่เปิด GUI บันทึก PNG มีชื่อกราฟ, หน่วยแกน และข้อความว่าเป็น saturation-model curve

## Architecture และหน้าที่โมดูล

```mermaid
flowchart TD
    A[User / CLI arguments] --> B[Validate units and ranges]
    B -->|Transfer| C[jfet_model: current and curve samples]
    B -->|Self-Bias| D[self_bias: physical-root solver]
    D --> E[Check saturation condition]
    C --> F[plotting: PNG with units]
    C --> G[CLI numeric result]
    E --> G
    E --> H[WARNING if model not applicable]
    F --> I[Student verification]
    G --> I
    H --> I
```

| File | หน้าที่ |
|---|---|
| src/__init__.py | ทำให้รันเป็น Python package ได้ |
| src/jfet_model.py | ตรวจพารามิเตอร์, คำนวณ transfer_current, สร้าง curve_samples ด้วย loop |
| src/self_bias.py | ตรวจค่าของวงจร, solve_self_bias และสถานะ operating-model |
| src/plotting.py | รับข้อมูล Transfer และบันทึก PNG โดยไม่ผูกกับ solver |
| src/cli.py | argparse, เรียกฟังก์ชัน, จัดข้อความ/หน่วย/error/exit code |
| tests/ | unittest สำหรับ model, solver และ CLI |
| docs/validation.md | Input → Expected → Observed → PASS/FAIL พร้อม reference และแยกการตรวจของผู้ใช้ |
| README.md | การติดตั้ง คำสั่งรัน ตัวอย่างผลจริง และข้อจำกัด |

## Acceptance Criteria

| Case | Input | Expected Behavior |
|---|---|---|
| J1 | IDSS=8, VP=-4, VGS=0 | ID = 8 mA |
| J2 | IDSS=8, VP=-4, VGS=-4 และ -5 | ID = 0 mA ทั้งสองกรณี |
| J3 | IDSS=8, VP=-4, VGS=-2 | ID = 8*(1-(-2)/(-4))^2 = 2 mA |
| J4 | IDSS=8, VP=-4, VDD=15, RD=2, RS=1 | IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V; 9 >= 2 จึง SATURATION |
| J5 | เหมือน J4 แต่ VDD=6 | candidate ID=2 mA, VGS=-2 V, VDS=0 V; 0 < 2 จึง WARNING, exit 1 |
| J6 | VP=0/positive หรือ VGS>0 | error ไม่มีผลสำเร็จ, exit 2 |
| J7 | NaN/Infinity, IDSS<=0, VDD<=0, R<0, points<2 | error มีข้อความ, exit 2 |
| J8 | RS=0, IDSS=8, VP=-4, VDD=15, RD=1 | IDQ=8 mA, VGSQ=0 V, VDSQ=7 V; SATURATION |
| J9 | สร้างกราฟ IDSS=8 แล้วเปลี่ยนเป็น 10, VP=-4 | PNG มีหน่วยและปลายกราฟที่ VGS=0 เปลี่ยนจาก 8 เป็น 10 mA |

Reference Self-Bias สำหรับ J4: I = 8*(1-I/4)^2 เมื่อ I เป็น mA จัดรูปได้ I^2 - 10I + 16 = 0 จึงได้ I=2 หรือ 8 mA; ราก 8 ให้ VGS=-8 V ต่ำกว่า VP=-4 จึงตัดทิ้ง เหลือ 2 mA

## ลำดับงานและหลักฐาน

1. อนุมัติ Design แล้วจึงเขียนแผน implementation
2. สร้างและทดสอบ Transfer ก่อน รันกราฟ 8 และ 10 mA จริง
3. เพิ่ม Self-Bias และทดสอบ valid/warning/error
4. บันทึกผลรันจริงและสมการ reference ใน validation.md; ให้ผู้ใช้ตรวจเองเพิ่มเติม
5. ตรวจ README และรายการส่งงาน ไม่ commit/push หรือส่ง Moodle จนกว่าผู้ใช้จะสั่ง

## Design Approval

Design reviewed and approved by me

ผู้ใช้อนุมัติเอกสารนี้ในบทสนทนาด้วยข้อความ “อนุมัตื” หลังได้รับสรุปแบบ; เหตุผลส่วนตัวของผู้ใช้ยังไม่ได้ระบุ เหตุผลทางเทคนิคที่ AI เสนอคือแยกโมดูลเพื่อทดสอบทีละส่วน ใช้หน่วยสอดคล้องกัน และไม่รายงานผลนอกขอบเขตโมเดลเป็นผลสำเร็จ
