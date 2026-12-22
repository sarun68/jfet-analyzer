# Lab 06 — แนวทบทวนคำถามท้ายใบงาน

เอกสารนี้ AI จัดทำเพื่อช่วยทบทวน ไม่ใช่คำยืนยันว่าผู้เรียนได้อธิบายด้วยตนเองแล้ว

1. **Transfer × Bias intersection ให้ค่าอะไร?** ได้ IDQ และ VGSQ ที่สอดคล้องทั้ง device equation และวงจร Gate/Source จากนั้นคำนวณ node voltages และ VDSQ ตรวจ saturation ก่อนยืนยัน Q ที่ใช้โมเดลได้ ส่วน Drain Load Line ตรวจ VDS–ID ของวงจร Drain
2. **ทำไม e-MOSFET ต้องพิจารณา VT?** N-channel enhancement MOSFET ไม่มีช่องนำในโมเดลเมื่อ VGS≤VT จึงต้องให้ gate bias สร้าง positive overdrive. Gate-grounded self-bias แบบ JFET ไม่ทำให้ VGS สูงกว่า VT>0 จึงไม่อยู่ในเก้ากรณีบังคับของใบงาน
3. **RS เปลี่ยน Q อย่างไร?** VGS=VG−IDRS; สำหรับ self/divider ที่ VG คงที่ RS เพิ่มจะลด ID และลด VGS สู่ threshold เส้น ID=(VG−VGS)/RS มีความชันแบนลง ผลต่อ VDS ต้องดู ID และ RD+RS ร่วมกัน ตัวอย่าง EE02 RS1→2 ได้ ID2→1.219224 mA
4. **Feedback ต่างจาก Self-Bias อย่างไร?** Self ใช้ VG≈0 และ VS=IDRS; Drain Feedback ใช้ Gate ต่อ Drain ผ่าน RG, VG≈VD และ Source Grounded จึง VGS=VDD−IDRD. RG ไม่ใช่ RS และไม่กำหนด DC current เมื่อ IG≈0
5. **ทำไมรากจากสมการเดียวอาจไม่ใช่ Q จริง?** สมการกำลังสองมีรากนอก device domain ได้ และแม้รากผ่าน domain ก็ยังอาจมี VDS ไม่พอ saturation. ตัวอย่าง EE02 ที่ VDD6 ให้ candidate VDS0<2 V จึงต้องเตือน ไม่ใช่ยืนยันจุดทำงานจริง

## ก่อนสาธิต

เปิด EE02 ดูจุด Q บนทั้งสองกราฟ → เปลี่ยน RS → เปิด EE04 ดู VGS บวกที่ใช้ได้กับ d-MOSFET → เปิด EE09 อธิบาย VG=VD → ลด VG ของ EE07 ให้ต่ำกว่า VT → กดตัวอย่าง VDD ต่ำเพื่ออธิบาย Warning
