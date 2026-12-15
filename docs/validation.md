# Verification Results — Lab 05 JFET

## แหล่งหลักฐาน

ผลต่อไปนี้เป็น **การรันโดย AI ผ่าน Terminal จริงบนเครื่องนี้** (Python 3.12.7, matplotlib 3.11.1) ไม่ใช่การอ้างว่านักศึกษาได้ตรวจด้วยตนเองแล้ว

ค่าพื้นฐาน: IDSS=8 mA, VP=-4 V; Self-Bias ใช้ RD=2 kΩ, RS=1 kΩ ยกเว้นระบุเป็นอย่างอื่น ทุกแถว PASS หมายถึงโปรแกรมทำตาม Expected รวมถึงกรณีที่ต้องคืน Warning/Error

## Input → Expected → Observed → Result

| Case | Input | Expected | Observed จาก CLI | Exit | ผล |
|---|---|---|---|---|---|
| J1 | VGS=0 V | ID=IDSS=8 mA | ID=8.000000 mA | 0 | PASS |
| J2 | VGS=-4 V | ID=0 ที่ cutoff | ID=0.000000 mA | 0 | PASS |
| J2-below | VGS=-5 V | ID=0 ไม่ extrapolate กำลังสอง | ID=0.000000 mA | 0 | PASS |
| J3 | VGS=-2 V | ID=2 mA | ID=2.000000 mA | 0 | PASS |
| J4 | VDD=15 V | IDQ=2 mA, VGSQ=-2 V, VDSQ=9 V, 9>=2 | 2.000000 mA, -2.000000 V, 9.000000 V; SATURATION | 0 | PASS |
| J5 | VDD=6 V | Candidate=(2,-2,0); 0<2 ต้องเตือน | Candidate / NOT a verified Q-point; WARNING / Model not applicable | 1 | PASS |
| J6-VP | VP=0 V | ปฏิเสธ VP>=0 | error: VP must be < 0 V for an N-channel JFET | 2 | PASS |
| J6-VGS | VGS=1 V | ปฏิเสธ VGS>0 | error: VGS > 0 V is outside this model | 2 | PASS |
| J7-NaN | IDSS=nan | ปฏิเสธ non-finite | error: idss_ma must be finite | 2 | PASS |
| J7-points | points=1 | ปฏิเสธจำนวนจุดน้อยกว่า 2 | error: points must be an integer from 2 to 10001 | 2 | PASS |
| J8 | VDD=15, RD=1, RS=0 | ID=8 mA, VGS=0 V, VDS=7 V, threshold=4 V | 8.000000 mA, -0.000000 V, 7.000000 V; SATURATION | 0 | PASS |
| J9 | สร้างกราฟ IDSS=8 และ 10 mA | ปลายกราฟที่ VGS=0 เป็น 8 และ 10 mA; มีหน่วย | เขียน PNG ทั้งสองสำเร็จและ AI เปิดดูภาพจริง แกน VGS (V), ID (mA) ถูกต้อง | 0 ทั้งคู่ | PASS |

`-0.000000 V` เป็น signed zero ของ float มีค่าเท่ากับ 0 V ไม่ใช่แรงดันติดลบที่มีขนาดจริง

## คำสั่งทำซ้ำ

```powershell
python -m src.cli transfer --idss-ma 8 --vp-v -4 --vgs-v 0
python -m src.cli transfer --idss-ma 8 --vp-v -4 --vgs-v -4
python -m src.cli transfer --idss-ma 8 --vp-v -4 --vgs-v -5
python -m src.cli transfer --idss-ma 8 --vp-v -4 --vgs-v -2
python -m src.cli self-bias --idss-ma 8 --vp-v -4 --vdd-v 15 --rd-kohm 2 --rs-kohm 1
python -m src.cli self-bias --idss-ma 8 --vp-v -4 --vdd-v 6 --rd-kohm 2 --rs-kohm 1
python -m src.cli transfer --idss-ma 8 --vp-v 0 --vgs-v -2
python -m src.cli transfer --idss-ma 8 --vp-v -4 --vgs-v 1
python -m src.cli transfer --idss-ma nan --vp-v -4 --vgs-v -2
python -m src.cli transfer --idss-ma 8 --vp-v -4 --points 1
python -m src.cli self-bias --idss-ma 8 --vp-v -4 --vdd-v 15 --rd-kohm 1 --rs-kohm 0
python -m src.cli transfer --idss-ma 8 --vp-v -4 --output outputs/transfer_curve.png
python -m src.cli transfer --idss-ma 10 --vp-v -4 --output outputs/transfer_curve_10ma.png
```

ใช้ `$LASTEXITCODE` หลังแต่ละคำสั่งใน PowerShell เพื่อตรวจ exit code

## Reference: Transfer (J3)

การแทนค่าอ้างอิงที่ AI จัดทำเพื่อให้ผู้เรียนตรวจ:

```text
ID = IDSS * (1 - VGS/VP)^2
   = 8 * (1 - (-2)/(-4))^2
   = 8 * (0.5)^2
   = 2 mA
```

อยู่ในช่วง -4 <= -2 <= 0 V จึงใช้สมการ Transfer ได้ภายใต้สมมติฐาน saturation

## Reference: Self-Bias และการเลือกราก (J4)

เมื่อ I มีหน่วย mA และ RS=1 kΩ จะได้ VGS=-I V:

```text
I = 8 * (1 - (-I)/(-4))^2
I = 8 * (1 - I/4)^2
I^2 - 10I + 16 = 0
(I - 2)(I - 8) = 0
```

- I=8 mA ให้ VGS=-8 V ต่ำกว่า VP=-4 V จึงเป็นรากนอกช่วงฟิสิกส์ ต้องตัดทิ้ง
- I=2 mA ให้ VGS=-2 V อยู่ในช่วงฟิสิกส์
- VDS=15-2*(2+1)=9 V
- VGS-VP=-2-(-4)=2 V และ 9>=2 จึงผ่าน saturation-model check

โปรแกรมไม่ได้ใช้สูตรกำลังสองเลือกคำตอบ แต่ Bisection บนช่วง [0,min(8,4/1)]=[0,4] mA ของ f(I)=I-Shockley(-I*RS) ซึ่ง f เพิ่มอย่างเคร่งครัดในช่วงนี้และมีรากเดียว ตัดราก 8 mA ออกจากช่วงตั้งแต่ต้น

สำหรับ J5 ใช้ candidate กระแสเดิมจากสมการ แต่ VDS=6-2*3=0 V ต่ำกว่า threshold 2 V จึงใช้ candidate เป็นจุดทำงานจริงไม่ได้ โปรแกรมไม่คำนวณจุดทำงานนอก saturation

## Automated Test Evidence

คำสั่ง `python -m unittest discover -s tests -v` ผ่าน **26 tests** หลังแก้ปัญหาจากการ review ครอบคลุม model, PNG, CLI, NaN/Infinity, ช่วงอินพุต, RS=0, boundary saturation, overflow และ solver precision failure; `python -m compileall src` ผ่าน

กรณี regression เพิ่มเติมที่รันจริง:

- IDSS=1e-12 mA, VP=-4 V, VDD=4.6 V, RD=RS=1e12 kΩ: ต้องไม่หยุดที่ midpoint แรกจนสรุป saturation ผิด; ทดสอบ VGS≈-0.686291501 V, VDS≈3.227416998 V และ model warning
- ช่วงกระแสที่ underflow เป็นศูนย์: ต้อง error ไม่อ้างว่ากระแสศูนย์เป็นคำตอบสำเร็จ
- กราฟที่มี IDSS หรือขนาด VP ใกล้ค่าสูงสุดของ float: เมื่อการ render overflow ต้อง error แทนการสร้างกราฟที่แกนผิดแล้วรายงานสำเร็จ

## การตรวจส่วนตัวของนักศึกษา (ยังรอ)

- [ ] รัน J1/J3/J4/J5 ด้วยตนเองและตรวจค่ากับเครื่องคิดเลข
- [ ] เปิดกราฟทั้งสองและตรวจหน่วย/การเปลี่ยน IDSS
- [ ] อธิบายเหตุผลการตัดราก 8 mA และข้อจำกัด Shockley ได้
- [ ] เพิ่มบันทึกผลที่ตรวจเอง วันที่ และข้อสังเกต โดยไม่คัดลอกเป็นหลักฐานว่าตนรันแล้ว

## Web Extension — ผลรันโดย AI

ส่วนนี้เป็นหลักฐานเพิ่มจากหน้าเว็บที่ผู้ใช้ร้องขอภายหลัง ไม่เปลี่ยนผล CLI ตั้งต้น

รัน `python -m src.web` แล้วเปิด `http://127.0.0.1:8000` ในเบราว์เซอร์จริง:

| ตรวจ | ผลที่สังเกต | สถานะ |
|---|---|---|
| ตัวอย่าง 15 V | SATURATION, ID=2 mA, VGS=-2 V, VDS=9 V, กราฟมี Q marker | PASS |
| ตัวอย่าง 6 V | WARNING, candidate=(2,-2,0), ซ่อน Q marker | PASS |
| เปลี่ยน IDSS เป็น 10 mA | ผลเก่าซ่อน แล้วคำนวณได้ ID≈2.1467 mA; กราฟเปลี่ยนตาม Python | PASS |
| VP=0 V | API คืน 400, แสดง error และซ่อนผลเดิม | PASS |
| VP=-1e-3 V | ป้อน scientific notation ในฟอร์มได้และคำนวณสำเร็จ | PASS |
| VP=-1e308 V | กราฟไม่มี NaN/Infinity และสถานะเป็น model warning | PASS |
| จำลอง fetch ไม่สำเร็จแล้วคืน fetch เดิม | แสดงวิธีตรวจ Python Terminal, ซ่อนผลเก่า และคำนวณตัวอย่างได้อีกครั้ง | PASS |
| Desktop | เปิดดู screenshot จริง มีฟอร์ม กราฟ หน่วยและผลครบ ไม่มี horizontal overflow | PASS |
| Mobile viewport 390×844 | รันใน browser viewport จริง: scrollWidth=375 <= innerWidth=390; คำนวณ ID=2 mA ได้ | PASS |

Console หลังทดสอบพบเฉพาะ HTTP 400 ที่ตั้งใจส่งเพื่อทดสอบ VP=0 ไม่มี JavaScript exception จากการใช้งานปกติ ไม่ได้บันทึก screenshot mobile เพราะเครื่องมือปฏิเสธ path ที่ขอ และไม่ได้เปลี่ยนสิทธิ์เพื่อข้ามข้อจำกัด

HTTP/unit tests เพิ่มตรวจ static assets, J3/J4/J5 ผ่าน API, malformed JSON, boolean/string/null/missing/non-finite, Host/Origin ที่ไม่อนุญาต, 8192-byte limit, Content-Type และ path traversal; suite รวมก่อน final review **35 tests ผ่าน**

หลัง review เพิ่ม regression test ส่ง POST ที่ต้องถูกปฏิเสธซ้ำกรณีละ 25 ครั้ง (413/415/403) พบ Windows TCP reset ก่อนแก้ และผ่านหลังแก้ graceful close; **suite รอบสุดท้าย 36 tests ผ่าน** ข้อจำกัดเล็กน้อยที่ยังเหลือ: JSON ซ้อนลึกหลายพันชั้นอาจทำให้ request นั้นหลุดแทน HTTP 400 แต่ไม่หยุด server และฟอร์มเว็บไม่สร้าง payload แบบนั้น
