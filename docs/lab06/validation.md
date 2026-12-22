# Lab 06 — Engineering Validation

## แหล่งหลักฐานและขอบเขต

ผลในเอกสารนี้เป็น **การรันโดย AI บนเครื่องจริง** ผ่าน Python HTTP API และ Web UI ไม่ได้อ้างว่านักศึกษาได้ตรวจเองแล้ว ใช้ N-channel ideal DC saturation models เท่านั้น ไม่ครอบคลุม Ohmic/Triode, breakdown, channel-length modulation, gate leakage หรืออุณหภูมิ

หน่วย: V, kΩ, mA; e-MOSFET นิยาม `ID = K(VGS−VT)^2` โดย K เป็น mA/V² **ไม่มีตัวประกอบ 1/2**. ค่า VP คือ VGS(off)<0

หลักฐาน raw inputs/results/equations/graph data จาก HTTP จริง: [`outputs/lab06/results.json`](../../outputs/lab06/results.json) จำนวน 15 cases พร้อม timestamp และ expected/observed. ผลอ้างอิงใน tests เป็น literal จากการจัดรูปสมการแยกจาก solver ไม่ใช้ solver สร้าง expected ของตัวเอง

## Coverage — EE01–EE09

Input ทุกรายการดูได้ใน preset บนเว็บ, `src/fet_cases.py` และ raw evidence. ตารางนี้ใช้ค่าตามใบงาน ยกเว้น EE01/EE05 ที่เลือกเพิ่มตามที่ใบงานอนุญาต

| Case / Device / Bias | ID reference → observed (mA) | VGS observed (V) | VDS observed (V) | Status / Result |
|---|---|---|---|---|
| EE01 JFET Fixed | 2 → 2.000000 | −2.000000 | 11.000000 | MODEL_VALID / PASS |
| EE02 JFET Self | 2 → 2.000000 | −2.000000 | 9.000000 | MODEL_VALID / PASS |
| EE03 JFET Divider | 4.127016654 → 4.127016654 | −1.127016654 | 6.745966692 | MODEL_VALID / PASS |
| EE04 d-MOSFET Fixed | 12.5 → 12.500000 | +1.000000 | 8.750000 | MODEL_VALID / PASS |
| EE05 d-MOSFET Self | 2 → 2.000000 | −2.000000 | 12.000000 | MODEL_VALID / PASS |
| EE06 d-MOSFET Divider | 11.266028276 → 11.266028276 | +0.746794345 | 7.113780207 | MODEL_VALID / PASS |
| EE07 e-MOSFET Fixed | 4 → 4.000000 | 4.000000 | 7.000000 | MODEL_VALID / PASS |
| EE08 e-MOSFET Divider | 2 → 2.000000 | 4.000000 | 10.000000 | MODEL_VALID / PASS |
| EE09 e-MOSFET Feedback | 4 → 4.000000 | 4.000000 | 4.000000 | MODEL_VALID / PASS |

Numeric tests ใช้ tolerance 1e-7 mA/V; Web UI ปัดตัวเลขเพื่อแสดงผล แต่ status และกราฟใช้ค่าคำนวณที่ยังไม่ปัดเศษ

EE01: VDD15, RD2, RS0, IDSS8, VP−4, VG−2; เลือกเพื่อเชื่อม Transfer รายจุดของ Lab 5 กับ Fixed Bias

EE05: VDD15, RD0.5, RS1, IDSS8, VP−4; เลือกเพื่อเทียบ source feedback กับ EE02 และเห็นผล RD ต่อ Drain Voltage ทั้งสองเป็นข้อเสนอของ AI ไม่ระบุแทนว่านักศึกษาเลือกเอง

## Equation consistency: JFET (EE02)

```text
VG = 0, RS = 1 kΩ; ให้ I เป็น mA ⇒ VGS = −I V
I = 8(1 − (−I)/(−4))² = 8(1 − I/4)²
I² − 10I + 16 = 0 ⇒ I = 2 หรือ 8 mA
```

ตัด I=8 เพราะ VGS=−8 V < VP=−4 V เหลือ I=2 mA, VGS=−2 V

```text
VS = 2×1 = 2 V
VD = 15−2×2 = 11 V
VDS = VD−VS = 9 V
VGS−VP = −2−(−4) = 2 V; 9≥2 ⇒ saturation model applicable
```

Transfer marker=(-2 V,2 mA) อยู่บน Shockley และเส้น `ID=−VGS/RS`; drain marker=(9 V,2 mA) อยู่บน `VDS=15−3ID` ไม่ใช่นำเส้นที่แกนต่างกันมาตัดกัน

## Equation consistency: d-MOSFET (EE04)

```text
Source grounded: RS=0, VG=VGS=+1 V
ID = 8(1−1/(−4))² = 8(1.25)² = 12.5 mA
VS=0 V, VD=15−12.5×0.5=8.75 V, VDS=8.75 V
VGS−VP=1−(−4)=5 V; 8.75≥5 ⇒ applicable
```

กรณีนี้มี VGS บวกและ ID>IDSS ได้ เพราะเป็น depletion MOSFET ที่มี insulated gate ไม่ใช่ JFET reverse-biased gate. Bias ในกราฟ Transfer เป็นเส้นตั้ง VGS=+1 V

## Equation consistency: e-MOSFET (EE09)

```text
IG≈0 ⇒ RG ไม่มี DC drop ⇒ VG=VD, RS=0
VGS=VDS=12−2I; VT=2 V, K=1 mA/V²
I=(12−2I−2)²=(10−2I)²
4I²−41I+100=0 ⇒ I=4 หรือ 6.25 mA
```

ราก I=6.25 ให้ VGS=−0.5 V ต่ำกว่า VT จึงไม่ใช่รากบน conducting branch ของ square-law ตัดทิ้ง

```text
I=4 mA ⇒ VG=VD=VGS=VDS=4 V, VS=0 V
VGS−VT=2 V; VDS=4≥2 V ⇒ applicable
```

Feedback bias relation `ID=(12−VGS)/2` และ Drain Load Line มีสมการเชิงพีชคณิตคล้ายกันในกรณี source-grounded/diode-connected นี้ แต่แสดงเป็นกราฟคนละแกนและสื่อหน้าที่ต่างกัน

## Sensitivity and model limits — รันจริง

| ทดลอง | Expected | Observed | ผล |
|---|---|---|---|
| EE02 RS 1→2 kΩ | ID ลดลง, VGS ติดลบมากขึ้น | ID 2→1.219223594 mA; VGS −2→−2.438447187 V; VDS 9→10.123105626 V | PASS |
| EE07 VT 2→3 V (VG4 คงที่) | overdrive ลด, ID ลด | ID 4→1 mA, VGS4 V, VDS7→13 V | PASS |
| EE07 VG4→1 V | VG≤VT เป็น cutoff | ID0, VG=VGS1 V, VS0, VD=VDS15 V; CUTOFF | PASS |
| EE02 VDD15→6 V | candidate ไม่ผ่าน region | ID2, VGS−2, VDS0 < threshold2 V; MODEL_WARNING | PASS |
| EE03 RS1→0 kΩ | VG3 V ทำให้ JFET VGS บวก ไม่มีรากในช่วงที่รองรับ | NO_PHYSICAL_ROOT; q_point=null; ไม่มี Q marker | PASS |
| VP=0 หรือ input ชนิดผิด | ไม่แสดงผลเก่า/false success | HTTP400/error; ซ่อนผลและกราฟเก่า | PASS |
| เปลี่ยน RG ของ EE09 | ideal DC ไม่เปลี่ยนเพราะ IG≈0 | ทดสอบ RG10/10000 kΩ ให้ q_point เท่ากัน | PASS |

เมื่อ RS เพิ่ม เส้น `ID=(VG−VGS)/RS` มีความชัน −1/RS ที่แบนลง สำหรับ self-bias จุดตัดเคลื่อนไป ID ต่ำและ VGS ติดลบมากขึ้น แต่ทิศทาง VDS ต้องพิจารณาทั้ง ID และ RD+RS ไม่ควรสรุปเหมือนกันทุกวงจร

## Web UI and graphical evidence

ภาพต่อไปนี้เป็น screenshot ของเว็บจริง ไม่ใช่ภาพตัวอย่างที่ AI วาดแทนผลคำนวณ:

- [JFET Self-Bias / EE02](../../outputs/lab06/ee02-jfet.png)
- [d-MOSFET +1 V Fixed / EE04](../../outputs/lab06/ee04-dmos.png)
- [e-MOSFET Drain Feedback / EE09](../../outputs/lab06/ee09-emos-feedback.png)
- [Low-VDD Warning](../../outputs/lab06/warning-low-vdd.png)
- [Mobile viewport / EE08](../../outputs/lab06/mobile-ee08.png)

รัน UI ครบ EE01–EE09 แล้ว ผลตรงตารางข้างต้น กราฟไม่คืน NaN/Infinity, schematic/inputs เปลี่ยนตามวงจร และ node voltages มาจากชุดเดียวกับกราฟ

ตรวจ browser เพิ่มเติม: เปลี่ยนค่าแล้วซ่อนผลเก่า, คำนวณ sensitivity, warning/cutoff/no-root, VP ผิด, จำลอง fetch failure แล้วคืนการเชื่อมต่อและรันสำเร็จ Mobile 390×844 มี page width375≤viewport390 ไม่เลื่อนแนวนอนทั้งหน้า; กราฟมี scroll ภายในเพื่ออ่านแกนได้ชัด

Console ขณะทดสอบ invalid input มี HTTP400 ที่ตั้งใจส่ง ไม่พบ JavaScript exception ในการรันปกติ

## Automated checks / reviewer

```powershell
python -m unittest discover -s tests -v
python -m compileall src
```

Suite รวม Lab 5 และ Lab 6: **52 tests ผ่าน**. มีการตรวจโค้ด read-only โดย reviewer อีกตัว ไม่พบข้อผิดพลาด Critical/Important; reviewer รัน 52 tests ผ่านเอง และรายงานการเทียบกับ reference อีกชุดในช่วงพารามิเตอร์ที่สุ่มตรวจ หลักฐานดังกล่าวไม่แทนการยืนยัน operating region ทุกค่าที่เป็นไปได้หรือผลตรวจด้วยตนเองของผู้เรียน

## Student verification — รอผู้เรียนตรวจเอง

- [ ] เปิดเว็บและทดลอง EE01–EE09 ด้วยตนเอง
- [ ] แทนสมการด้วยเครื่องคิดเลขอย่างน้อยหนึ่งกรณีต่อ device family
- [ ] อธิบายการเลือกรากและสมมติฐาน saturation ของผลที่ได้
- [ ] ทดลองเปลี่ยน RS/VT/Gate Voltage แล้วบันทึกข้อสังเกตส่วนตัว
- [ ] แสดง cutoff และ warning พร้อมอธิบายว่าทำไมไม่ควรอ้าง candidate เป็น Q จริง
- [ ] อ่านคำตอบทบทวนใน learning-notes แล้วอธิบายด้วยคำของตนเอง
