# Lab 06 — FET Bias & Q-Point Analyzer

พัฒนาต่อจาก Lab 5 commit `14b70e7` ใน Repository เดิม ผู้ใช้อนุมัติขอบเขตและให้ตัดสินใจรายละเอียดพร้อมลงมือทำ เว็บภาษาไทย/HTTPServer/Python เดิมยังใช้ต่อ ไม่เพิ่ม Framework หรือสมการใน JavaScript

## Requirements / Acceptance

- ER-01: เปลี่ยน device/bias/parameter แล้วคำนวณใหม่จากอินพุตปัจจุบัน ซ่อนผลเก่าทันทีที่แก้ค่า
- ER-02: แยก MODEL_VALID, CUTOFF, MODEL_WARNING, NO_PHYSICAL_ROOT และ input error ไม่อ้าง saturation candidate เป็น Q จริง
- ER-03: แสดง IDQ/VGSQ/VDSQ และ VG/VS/VD, หน่วย mA/kΩ/V; K เป็น mA/V² (นิยามนี้ไม่มีตัวประกอบ 1/2)
- ER-04: กราฟ Transfer × Bias บน VGS–ID และ Drain Load Line บน VDS–ID; marker มาจากผลเดียวกัน ระบุ candidate/cutoff ต่างจาก Q ที่ผ่านเงื่อนไข
- ER-05: เลือก JFET/d-MOSFET/e-MOSFET และวงจร EE01–EE09, แสดงเฉพาะ inputs ที่เกี่ยวข้องและ schematic ที่ตรงกับ topology
- ER-06: ตัวอย่างครบ 9 กรณี, reference substitution ทั้งสามตระกูล, sensitivity และ model limits พร้อมหลักฐานการรันจริง แยกจากการตรวจส่วนตัวของนักศึกษา

## Coverage

| Case | Device | Bias |
|---|---|---|
| EE01/EE02/EE03 | JFET | fixed/self/divider |
| EE04/EE05/EE06 | d-MOSFET | fixed/self/divider |
| EE07/EE08/EE09 | e-MOSFET | fixed/divider/feedback |

EE01 เลือก VG=-2 V, VDD=15 V, RD=2 kΩ, IDSS=8 mA, VP=-4 V เพื่อเทียบ Transfer รายจุดจาก Lab 5; EE05 เลือกชุด EE02 แต่ RD=0.5 kΩ เพื่อเทียบการทำงาน depletion self-bias ทั้งคู่เป็นค่าที่ AI เสนอ ไม่อ้างว่าผู้เรียนเป็นผู้เลือกเอง

## Model and solver

Shockley สำหรับ JFET/d-MOSFET เมื่อ VGS>VP; ที่ VGS<=VP เป็น cutoff. JFET จำกัด VGS<=0 แต่ d-MOSFET รองรับค่าบวก e-MOSFET ใช้ K(VGS-VT)^2 เมื่อ VGS>VT เท่านั้น

ใช้ bias relation รูป `VGS=a-b*ID`:
- fixed: a=VG, b=0, Source grounded
- self: a=0, b=RS
- divider: a=VDD*R2/(R1+R2), b=RS
- feedback: a=VDD, b=RD, Source grounded และ VG=VD ผ่าน RG เมื่อ IG≈0

เลือก physical branch โดยแก้ใน overdrive u=VGS-threshold>=0: `u+b*I(u)=a-threshold`. ใช้ Bisection ในช่วงที่ monotonic โดย JFET จำกัด u<=-VP; ถ้าจุดปลายไม่คร่อมรากให้ NO_PHYSICAL_ROOT ไม่ขยาย Shockley ไป VGS บวก ถ้า a<=threshold ได้ cutoff ตรง ๆ กรณี b=0 ใช้ transfer รายจุด

ตรวจ finite arithmetic, การลู่เข้า และความสอดคล้องของ bias voltage; เงื่อนไข saturation ใช้ VDS>=VGS-VP หรือ VDS>=VGS-VT จากค่าที่ไม่ปัดเศษ เมื่อไม่ผ่านแสดง candidate ไม่แก้โมเดล Ohmic/Triode

## Contract and boundaries

Lab 6 endpoint `POST /api/fet/analyze` รับ JSON device/bias และ numeric fields ที่เกี่ยวข้องเท่านั้น `GET /api/fet/presets` คืนชุด EE01–EE09. คง `POST /api/analyze` ของ Lab 5 และ CLI เดิมไว้

- finite numeric, ไม่รับ boolean/string/null เป็นตัวเลข
- VDD>0, RD>0 สำหรับ Lab 6 เพื่อให้ Drain Load Line มี intercept จำกัด; RS>=0 และต้องเป็น 0 ใน fixed/feedback
- R1,R2>0 สำหรับ divider; RG>0 สำหรับ fixed/self/feedback (ค่าเริ่มต้น 1000 kΩ); RG ไม่มีผลต่อ ideal DC เพราะ IG≈0
- IDSS>0, VP<0 หรือ K>0, VT>0 ตาม device; VG เป็นแรงดัน signed อ้างกราวด์
- ค่าที่ทำให้ numeric/graph arithmetic ใช้ไม่ได้ให้ input error ไม่คืน NaN/Infinity
- Response มี device/bias/case_id/parameters, status/reason, q_point หรือ null, equations และ graphs ที่มี axes/series/marker ชัดเจน
- เพิ่มแยกโมดูล device model, bias solver และ graph builder; ไม่แก้ numerical API ของ Lab 5
- เก็บเอกสาร Lab 5 ไว้ เพิ่ม docs/lab06; ไม่ commit/push หรือ deploy จนกว่าผู้ใช้สั่งใหม่

## UI and architecture

คงรูปแบบกรมท่า/teal เดิม เพิ่มตัวเลือก device/bias และรายการตัวอย่าง EE01–EE09. ช่องกรอกและวงจรเปลี่ยนตาม topology; result cards แสดง node voltages และสมการแทนค่า; SVG graphs สองใบ ไม่ใช้ CDN. JFET สัญลักษณ์ Gate arrow แตะ channel, MOSFET มี insulated gate gap และ channel แยก depletion/enhancement

`Browser → HTTP validation → FET model/bias solver → result + graph data → SVG/UI` ข้อมูลกราฟทั้งหมดคำนวณใน Python; JavaScript แปลงพิกัดและจัดหน้าจอเท่านั้น

## Definition of done

ทดสอบ regressions Lab 5, ตัวเลข EE01–EE09 และสมการ/กราฟ, cutoff/warning/no-root/invalid, sensitivity, browser desktop/mobile, screenshot หลักฐาน; README วิธีเปิดเดิม `python -m src.web`; บันทึกผลจริงใน validation โดยไม่อ้างนักศึกษาได้รันเอง
