# JFET Local Web UI — Design

## Intent and approval

เพิ่มหน้าเว็บภาษาไทยสำหรับกรอกค่าและดูผลจาก Python model เดิม ผู้ใช้เลือก “เชื่อมpythonเดิมเลย” หลังได้รับแบบหน้าเดียวที่มี inputs, กราฟ Transfer, Q-point/Warning และตัวอย่าง 15 V/6 V จึงอนุมัติแนวทางและขอบเขตย่อดังกล่าวแล้ว รายละเอียดเทคนิคด้านล่างเป็นการตัดสินใจของ AI

## Approaches

- **เลือก: เว็บเชื่อม Python เดิม** เรียก `transfer_current`, `curve_samples`, `solve_self_bias` โดยตรง ไม่เขียนสมการซ้ำใน JavaScript ต้องเริ่ม local server ก่อนใช้
- **ไม่เลือก: HTML คำนวณใน browser** เปิดได้ทันทีแต่เพิ่มสมการอีกชุดและความเสี่ยงผลไม่ตรงกับ CLI
- ใช้ Python standard library HTTPServer ไม่เพิ่ม Flask เพราะเป็นเว็บส่วนตัวในเครื่อง ไม่ใช่ production service

## Scope and constraints

- เว็บหนึ่งหน้า responsive ภาษาไทย มี IDSS (mA), VP/VGS/VDD (V), RD/RS (kΩ) ปุ่มคำนวณและปุ่มตัวอย่าง 15 V/6 V; ค่าเริ่มต้น 8,-4,-2,15,2,1
- ใช้หลักฟิสิกส์และ validation เดิม, สถานะ warning ต้องบอกว่าเป็น candidate ไม่ใช่ Q-point จริง; ไม่วาง Q-point ที่เชื่อถือได้บนกราฟเมื่อโมเดลไม่ผ่าน
- เก็บ CLI และผล PNG เดิมไว้ ไม่เปลี่ยน API model เดิม ไม่ทำ user accounts, database, deploy หรือ expose บน LAN
- เปิดเฉพาะ `127.0.0.1:8000` ด้วย `python -m src.web`; เลือก port ได้ด้วย `--port`; Ctrl+C ปิดอย่างสะอาดและแจ้งข้อความเมื่อ port ใช้งานอยู่
- หน้าเว็บ/JS/CSS ไม่มี CDN หรือ analytics; ไม่ต้องใช้อินเทอร์เน็ตหลังติดตั้ง Python
- ไม่ commit/push ตามข้อกำหนดเดิม

## Data flow and UI

```text
Browser form → POST /api/analyze → Python validation adapter
    → jfet_model + self_bias → JSON → numeric cards + SVG transfer graph
```

รูปแบบหน้า (ข้อเสนอ AI): พื้นหลังสว่าง สีกรมท่า/เขียว teal, หัวข้อ JFET Analyzer พร้อมป้าย Python Connected; ซ้ายเป็นแบบฟอร์ม ขวาเป็นสถานะ/ผลลัพธ์/กราฟ, หน้าจอเล็กเรียงลงด้านล่าง มีหน่วยและคำอธิบายข้อจำกัดใต้กราฟ

กราฟ SVG แสดงข้อมูลจาก Python เท่านั้น JavaScript ทำเพียง map พิกัด, สร้างแกนและ label, แสดงจุด VGS รายจุด และ Q-point เฉพาะกรณี applicable; คำนวณ scale จากอัตราส่วนเพื่อลด overflow และไม่แสดงข้อมูล non-finite

## HTTP / JSON contract

- `GET /`, `/app.js`, `/styles.css`: serve เฉพาะสามไฟล์จากโฟลเดอร์ `web/`; URL อื่น 404 ไม่เปิด directory listing หรือ arbitrary filesystem paths
- `POST /api/analyze`: JSON object ที่มี numeric fields idss_ma, vp_v, vgs_v, vdd_v, rd_kohm, rs_kohm ครบทุกค่า; ไม่รับ strings, booleans, null, missing หรือ non-finite values; curve ใช้ 201 จุดคงที่
- สำเร็จ HTTP 200: `{transfer: {vgs_v, id_ma}, curve: {vgs_v: [], id_ma: []}, self_bias: {...existing solver keys...}}`
- warning ของ model ยังเป็น HTTP 200 พร้อม model_applicable=false ไม่ถือว่า HTTP ล้มเหลว
- malformed JSON/input/solver precision failures: HTTP 400 JSON `{error: "..."}`; ขนาด body สูงสุด 8192 bytes เกินให้ 413; content type ไม่ใช่ application/json ให้ 415; unknown POST route 404
- ปฏิเสธ POST จาก Origin อื่นที่ไม่ใช่ origin ของ local server; ไม่เปิด CORS; ตรวจ Host ตรงกับ loopback address/localhost และ port ของ server เพื่อป้องกัน DNS rebinding; JSON allow_nan=False
- ใช้ single-threaded server เพื่อ scope local PoC; ไม่เรียก matplotlib จาก request และไม่เขียนไฟล์ผลลัพธ์เมื่อคำนวณ

## UI states and acceptance

- หน้าเริ่มต้นยังไม่แสดงผลคำนวณล่วงหน้า; กดคำนวณแล้ว loading, disable submit; เมื่อสำเร็จค่อยแสดงผล
- เมื่อแก้ input ต้องทำเครื่องหมายว่าผลเก่าแล้วหรือซ่อนผล ไม่คง status สำเร็จเหมือนข้อมูลล่าสุด
- ปุ่มตัวอย่างเติมค่าครบแล้วคำนวณผ่าน API; เมื่อโหลดไม่สำเร็จ/response ผิดให้ข้อความไทยและล้างผลเก่า ใช้ textContent ไม่ใส่ error ผ่าน innerHTML
- Labels ผูกกับ inputs, keyboard ใช้งานได้, error/status ใช้ aria-live และไม่สื่อสถานะด้วยสีอย่างเดียว
- ค่า 15 V ต้องแสดง (2 mA,-2 V,9 V), saturation; ค่า 6 V แสดง candidate (2,-2,0) และ warning; VGS=-2 ได้ 2 mA และเปลี่ยน IDSS แล้วกราฟเปลี่ยนจริง
- Backend tests รันผ่าน unittest พร้อม suite เดิม; browser smoke test จริงทั้ง desktop/mobile, warning, invalid input และไม่พบ console errors

## Files and documentation

`src/web.py` รับผิดชอบ server, `src/web_api.py` เป็น JSON adapter ที่ทดสอบได้, `web/index.html`, `web/styles.css`, `web/app.js` เป็น UI; `tests/test_web.py` เป็น tests ที่ใช้ ephemeral port ไม่ชน server ผู้ใช้ อัปเดต README/validation/design เพื่อแยกส่วนขยายเว็บจากงาน CLI เดิม ไม่อ้างว่านักศึกษาทดสอบเองแล้ว
