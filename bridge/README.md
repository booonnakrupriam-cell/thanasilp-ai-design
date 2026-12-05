# ธนศิลป์ AI Bridge — รุ่นทดลอง
ไม่เรียก Image API แบบเสียเงิน ภาพสร้างใน Custom GPT ที่มีเครื่องมือสร้างภาพและ Action จากนั้นเว็บตรวจรับไฟล์ตามหมายเลขงานชั่วคราว

## เปิดใช้งาน (เจ้าของบัญชีทำเอง)
1. สร้างโฟลเดอร์ส่วนตัวใน Google Drive ไม่แชร์สาธารณะ แล้วคัดลอก folder ID.
2. สร้างโปรเจกต์ที่ https://script.google.com/ แล้ววาง bridge/Code.gs.
3. Project Settings > Script properties: BRIDGE_SECRET (สุ่มอย่างน้อย 32 ตัว) และ BRIDGE_FOLDER_ID (ID โฟลเดอร์ส่วนตัว). ห้ามใส่ค่าจริงใน GitHub.
4. ตั้ง Trigger แบบ time-driven สำหรับ cleanup ทุก 15 นาที (ย้ายไฟล์หมดอายุไปถังขยะ). Deploy > New deployment > Web app > Execute as Me > Who has access: Anyone (ถ้าบัญชีอนุญาต). คัดลอก URL /exec. ระบบป้องกันด้วยหมายเลขงานชั่วคราวที่สร้างจากเว็บและ secret ฝั่งเซิร์ฟเวอร์.
5. สร้าง GPT ส่วนตัวใน ChatGPT เปิด Image generation และเพิ่ม Action จาก bridge/openapi.yaml โดยแทน REPLACE_WITH_DEPLOYMENT_ID ด้วย ID จริงของ Web app. ตั้ง authentication เป็น None (หมายเลขงานเป็น capability สำหรับการส่งครั้งเดียว). Instructions: สร้างภาพก่อน ส่งเฉพาะภาพที่ผู้ใช้ยืนยันไปยัง Action upload โดยใช้ job ที่ผู้ใช้ให้มา และรายงานสำเร็จเมื่อ ok=true เท่านั้น. ตั้ง GPT เป็น Only me. คัดลอก URL ของ GPT.
6. Streamlit Cloud > Manage app > Settings > Secrets เพิ่ม BRIDGE_URL (URL /exec), BRIDGE_SECRET (ค่าเดียวกับ Script properties) และ BRIDGE_GPT_URL (URL https://chatgpt.com/g/g-...). ไม่ต้องตั้ง OpenAI API Key.
7. เปิดเว็บ ?studio=ai กดเริ่มงานรับภาพอัตโนมัติ เปิด GPT แล้วคัดลอกคำสั่งไปวาง แนบภาพอ้างอิงในแชทถ้าต้องการ เมื่อสร้างเสร็จ ยืนยันการส่งไฟล์ กลับมาหน้าเว็บ ภาพควรปรากฏภายในรอบตรวจรับขณะเว็บเปิดอยู่

## ข้อจำกัด
ยังไม่ได้ deploy หรือทดสอบแบบ end-to-end. GPT Actions อาจไม่รองรับ redirect ของ Apps Script หรือไฟล์รูปจากบางโมเดล ต้องทดลองจริงก่อน. หากไม่สำเร็จใช้ upload PNG ด้วยตนเองได้ตามเดิม. ไม่รับไฟล์เกิน 8 MB; ลิงก์ไฟล์รองรับเฉพาะโดเมน files.oaiusercontent.com และ files.openai.com. งานหมดอายุใน 30 นาทีและเก็บใน Drive ส่วนตัวชั่วคราวจน cleanup ย้ายไปถังขยะ (เจ้าของล้างถังขยะเอง). หน้าเว็บเป็นสาธารณะ ผู้เข้าชมอาจสร้างงานชั่วคราวและใช้โควตา Google; ควรจำกัดสิทธิ์เข้าถึงเว็บก่อนใช้ข้อมูลลูกค้า. ค่า API สร้างภาพไม่มี แต่ Google/Streamlit มีโควตาและเงื่อนไขบริการ; Plus มีขีดจำกัดของตนเอง.
