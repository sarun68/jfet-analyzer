# FET Bias & Q-Point Analyzer — Lab 05 → Lab 06

## Lab 06: ต่อจาก Repository Lab 5 เดิม

เว็บหน้าแรกปัจจุบันรองรับ **JFET, d-MOSFET, e-MOSFET ครบ EE01–EE09**: Fixed, Self-Bias, Voltage Divider และ Drain Feedback ตามชนิดอุปกรณ์ ใช้ Python คำนวณจริงและมี schematic, node voltages, Transfer × Bias และ Drain Load Line พร้อม marker ที่แยก Q/candidate/cutoff

```powershell
python -m pip install -r requirements.txt
python -m src.web
```

- เปิด **http://127.0.0.1:8000** แล้วเลือก Device/Bias หรือชุดตัวอย่าง EE01–EE09 จากนั้นกด **โหลดตัวอย่างและคำนวณ**
- ลองเปลี่ยน RS, VG หรือ VT แล้วกดคำนวณใหม่เพื่อสังเกต Q/กราฟ; ปุ่ม VDD ต่ำแสดง Warning โดยไม่อ้าง candidate เป็น Q จริง
- เลือก EE07 แล้วลด VG เหลือ 1 V เพื่อดู Cutoff
- เปิด **http://127.0.0.1:8000/lab05** หากต้องการหน้าเว็บ Lab 5 เดิม; CLI/API เดิมยังใช้ได้
- ดู [Lab 6 Design](docs/lab06/design.md), [ผลตรวจสมการ/หลักฐาน](docs/lab06/validation.md), [แนวทบทวน](docs/lab06/learning-notes.md), [raw HTTP evidence](outputs/lab06/results.json)
- ภาพเว็บจริง: [JFET](outputs/lab06/ee02-jfet.png), [d-MOSFET](outputs/lab06/ee04-dmos.png), [e-MOSFET](outputs/lab06/ee09-emos-feedback.png), [Warning](outputs/lab06/warning-low-vdd.png)

Lab 6 ใช้หน่วย V/kΩ/mA และ K เป็น mA/V² (ไม่มี 1/2); RD>0 เพื่อให้เส้นโหลดมี intercept จำกัด. Fixed/Feedback อ้าง Source ลงกราวด์จึง RS=0; RG มีไว้ตาม topology แต่ไม่มี DC drop เมื่อ IG≈0. ค่าที่อยู่นอกแบบจำลองหรือเกินความแม่นยำตัวเลขจะไม่แสดง false success

งาน Lab 6 อยู่บน branch [`lab06-fet-analyzer`](https://github.com/sarun68/jfet-analyzer/tree/lab06-fet-analyzer) แยกจาก `main` เพื่อรักษางานเดิม ใช้ลิงก์ branch นี้สำหรับตรวจ Lab 6 และดู Commit SHA ด้วย `git rev-parse HEAD`. ผู้เรียนยังต้องตรวจด้วยตนเองตาม checklist ใน validation ก่อนส่งผู้สอน

---

## Lab 05: คู่มือและหลักฐานตั้งต้น

โปรเจกต์ Lab 05: Python CLI พร้อมหน้าเว็บในเครื่อง สำหรับศึกษากราฟ Transfer และตรวจจุดทำงาน DC ของ N-channel JFET ตามแบบจำลอง Shockley ใช้หน่วย **mA, kΩ, V** ทั้งระบบ

## เปิดหน้าเว็บ (แนะนำ)

ใน VS Code เลือก **File → Open Folder** เปิดโฟลเดอร์ `jfet-analyzer` แล้วเลือก **Terminal → New Terminal** จากนั้นรัน:

```powershell
python -m src.web
```

**เปิด [หน้า Lab 5 เดิม](http://127.0.0.1:8000/lab05) ในเบราว์เซอร์** และเปิด Terminal ทิ้งไว้ตลอดการใช้งาน กด Ctrl+C เมื่อต้องการปิดเซิร์ฟเวอร์ ถ้าเปิด URL ก่อนรัน Python หรือปิด Terminal ไปแล้วจะพบ `ERR_CONNECTION_REFUSED` ให้เริ่มเซิร์ฟเวอร์ใหม่แล้ว Refresh

- กรอก IDSS, VP, VGS, VDD, RD, RS แล้วกด **คำนวณวงจร**
- ปุ่ม **15 V · ปกติ** ได้ IDQ=2 mA, VGS=-2 V, VDS=9 V
- ปุ่ม **6 V · Warning** แสดง candidate และคำเตือนว่าโมเดลใช้ไม่ได้
- ถ้าแก้ input ผลเก่าจะซ่อนจนกว่าจะคำนวณใหม่
- Python คำนวณข้อมูลทั้งหมด; JavaScript วาดกราฟจากข้อมูล ไม่เขียนสมการหรือ solver ซ้ำ
- ถ้า port 8000 ใช้อยู่ ให้รัน `python -m src.web --port 8001` แล้วเปิด `http://127.0.0.1:8001`

เว็บเป็น **ส่วนขยายตามคำขอภายหลัง** ไม่ใช่ข้อบังคับใน Lab เดิม ใช้เฉพาะในเครื่องที่รัน Python (`127.0.0.1`) ไม่ใช่เว็บเผยแพร่สาธารณะ ไม่ต้องติดตั้ง Flask/Node.js หรือใช้ Live Server; อย่าเปิด `web/index.html` โดยตรงเพราะจะไม่เชื่อม API

## ติดตั้ง

ต้องใช้ Python 3.10 ขึ้นไป เปิด Terminal ในโฟลเดอร์ `jfet-analyzer`:

```powershell
python --version
python -m pip install -r requirements.txt
```

การคำนวณใช้ Python standard library ส่วนกราฟใช้ matplotlib ไม่ต้องมี Flask, Jupyter หรือ SPICE

## 1. ตรวจ Transfer รายจุด

```powershell
python -m src.cli transfer --idss-ma 8 --vp-v -4 --vgs-v -2
```

ผลรันจริง:

```text
VGS = -2.000000 V; ID = 2.000000 mA
```

ใช้ `ID = IDSS*(1-VGS/VP)^2` เมื่อ `VP < VGS <= 0`; ถ้า `VGS <= VP` ให้กระแสศูนย์ ถ้า `VGS > 0` แจ้ง error และไม่ใช้สมการต่อ

## 2. สร้างกราฟ

```powershell
python -m src.cli transfer --idss-ma 8 --vp-v -4 --points 201 --output outputs/transfer_curve.png
python -m src.cli transfer --idss-ma 10 --vp-v -4 --output outputs/transfer_curve_10ma.png
```

กราฟบันทึก PNG โดยไม่เปิดหน้าต่าง มีแกน VGS (V), ID (mA) และจุดตั้งแต่ VP ถึง 0 V หากไม่ระบุทั้ง `--vgs-v` และ `--output` จะบันทึกที่ `outputs/transfer_curve.png` สามารถระบุ VGS และ output พร้อมกันได้

![Transfer curve, IDSS=8 mA, VP=-4 V](outputs/transfer_curve.png)

## 3. คำนวณ Self-Bias

```powershell
python -m src.cli self-bias --idss-ma 8 --vp-v -4 --vdd-v 15 --rd-kohm 2 --rs-kohm 1
```

ผลรันจริง:

```text
Q-point
ID = 2.000000 mA
VGS = -2.000000 V
VDS = 9.000000 V
Saturation threshold (VGS - VP) = 2.000000 V
Status: SATURATION
```

Gate ต่อกราวด์และ IG ประมาณศูนย์ จึงได้ `VGS=-ID*RS` และ `VDS=VDD-ID*(RD+RS)` ใช้ Bisection เฉพาะช่วงกระแสทางฟิสิกส์ ไม่เลือกคำตอบกำลังสองนอกช่วง `VP <= VGS <= 0` กรณี RS=0 ใช้ ID=IDSS โดยตรง

### กรณีโมเดลใช้ไม่ได้

```powershell
python -m src.cli self-bias --idss-ma 8 --vp-v -4 --vdd-v 6 --rd-kohm 2 --rs-kohm 1
```

```text
Candidate / NOT a verified Q-point
ID = 2.000000 mA
VGS = -2.000000 V
VDS = 0.000000 V
Saturation threshold (VGS - VP) = 2.000000 V
Status: WARNING
Model not applicable: VDS < VGS - VP. Actual operating point outside saturation is not computed.
```

ค่าชุดนี้เป็นเพียง candidate จากสมการ saturation ไม่ใช่จุดทำงานจริงนอก saturation โปรแกรมไม่คำนวณโมเดล Ohmic/Triode และไม่สรุป region จริงจาก candidate ที่อาจไม่สอดคล้องวงจร

## ขอบเขตอินพุตและ Exit Codes

| พารามิเตอร์ | หน่วย | เงื่อนไข |
|---|---|---|
| `--idss-ma` | mA | > 0 |
| `--vp-v` | V | < 0 |
| `--vgs-v` | V | <= 0 |
| `--vdd-v` | V | > 0 |
| `--rd-kohm`, `--rs-kohm` | kΩ | >= 0 |
| `--points` | จุด | จำนวนเต็ม 2–10001, ค่าเริ่มต้น 201 |

ทุกค่าต้อง finite ไม่รับ NaN หรือ Infinity; ผลเกินขอบเขต float หรือ solver ไม่ลู่เข้าจะแสดง error ห้ามใส่ค่า Ω ตรงช่อง kΩ เช่น 2 kΩ ให้ใส่ `2` ไม่ใช่ `2000`

- Exit `0`: สำเร็จ/ผ่านเงื่อนไข saturation
- Exit `1`: Warning โมเดลใช้ไม่ได้ เป็นผลที่คาดหวังของกรณี J5 ไม่ใช่โปรแกรม crash
- Exit `2`: อินพุตผิดหรืออ่าน/เขียนไฟล์ไม่ได้
- ดูรหัสล่าสุดใน PowerShell ด้วย `$LASTEXITCODE`

```powershell
python -m src.cli --help
python -m src.cli transfer --help
python -m src.cli self-bias --help
```

## โครงสร้างและแนวคิด Programming

- `src/jfet_model.py`: ฟังก์ชันรับพารามิเตอร์และคืนกระแส; ใช้ if ตรวจ cutoff/error และ loop/list สร้างจุดกราฟ
- `src/self_bias.py`: loop บีบช่วง Bisection และคืน dictionary ที่มีค่า หน่วยตามชื่อ key และสถานะ
- `src/plotting.py`: รับข้อมูลและเขียนกราฟ PNG
- `src/cli.py`: รับ arguments, เรียก model/solver และจัดผลหรือข้อความ error
- `src/web.py`: เซิร์ฟเวอร์ loopback และ HTTP routes แบบจำกัด
- `src/web_api.py`: ตรวจ JSON input และเรียก Python model/solver เดิม
- `web/`: HTML/CSS/JS สำหรับหน้าเว็บและกราฟ SVG ไม่ใช้ CDN
- `tests/`: unittest ของการคำนวณและคำสั่ง CLI จริง
- `docs/ideas.md`: ข้อความแนวคิดที่ผู้ใช้ส่งมาและ AI Review
- `docs/design.md`: Requirements, Input/Output Contract, Architecture Diagram และ Acceptance Criteria
- `docs/validation.md`: ผลตรวจจริงและการคำนวณอ้างอิง

## ทดสอบ

```powershell
python -m unittest discover -s tests -v
python -m compileall src
```

ผลพัฒนาและ validation รันโดย AI บนเครื่องนี้ ผู้เรียนยังต้องรัน ตรวจสมการ และอธิบายผลด้วยตนเอง ไม่ถือว่าเอกสารนี้เป็นหลักฐานการตรวจส่วนตัวของผู้เรียนแล้ว

## ข้อจำกัด

รองรับเฉพาะ ideal N-channel JFET DC saturation model ไม่ครอบคลุม AC, P-channel, MOSFET, gate current, breakdown, temperature variation หรือ device variation กราฟ Transfer สมมติว่ามี VDS เพียงพอ ไม่ใช่ผล SPICE หรือผลวัดจริง

## ก่อนส่งตาม Step 8

- [x] Transfer และ Self-Bias พร้อม Input Validation/Warning
- [x] กราฟ PNG มีแกนและหน่วย
- [x] เอกสารแนวคิด ออกแบบ และตารางผลรัน
- [ ] นักศึกษาเพิ่มเหตุผลส่วนตัวที่ยอมรับข้อเสนอ AI ใน `docs/ideas.md`
- [ ] นักศึกษารันและตรวจผลด้วยตนเองใน `docs/validation.md`
- [x] Commit และ Push ไปยัง GitHub repository ใหม่ของตนเอง
- [ ] ส่ง Repository URL และ Commit SHA ใน Moodle

GitHub Repository (Public): **https://github.com/sarun68/jfet-analyzer**

ดู Commit SHA ล่าสุดเพื่อส่ง Moodle ด้วย `git rev-parse HEAD` หรือเปิดหน้า Commits ของ Repository การ Push สำเร็จไม่ได้แทนการตรวจผลด้วยตนเองของนักศึกษาในรายการด้านบน
