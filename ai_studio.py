"""ChatGPT sign studio: no paid API requests."""
from io import BytesIO
from urllib.parse import quote
import streamlit as st
from PIL import Image, ImageOps, ImageColor

def export_image(raw, w, h, edge, bg):
    ratio = w/h
    dims = (edge, max(1, round(edge/ratio))) if ratio >= 1 else (max(1, round(edge*ratio)), edge)
    with Image.open(BytesIO(raw)) as im:
        fit = ImageOps.contain(im.convert("RGBA"), dims, Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", dims, ImageColor.getrgb(bg)+(255,))
        canvas.alpha_composite(fit, ((dims[0]-fit.width)//2, (dims[1]-fit.height)//2))
        out = BytesIO()
        dpi = round(min(dims[0]*2.54/w, dims[1]*2.54/h), 2)
        canvas.convert("RGB").save(out, format="PNG", dpi=(dpi,dpi))
        return out.getvalue(), dims, dpi

def render():
    st.markdown("""
    <style>
    .block-container{max-width:1450px;padding-top:1.4rem}
    .ai-hero{background:linear-gradient(120deg,#071b42,#104ca3);padding:25px 30px;border-radius:20px;color:#fff;margin:12px 0 22px}
    .ai-hero h1{color:white;margin:0;font-size:clamp(26px,4vw,48px)}
    .ai-hero b{color:#ffda69}
    </style>
    <div class="ai-hero"><b>THANASILP • AI STUDIO</b><h1>ธนศิลป์ AI Design Pro</h1>
    จัดคำสั่งสร้างป้ายด้วย ChatGPT · นำภาพกลับมาส่งออก PNG สำหรับงานพิมพ์</div>
    """, unsafe_allow_html=True)
    st.success("ใช้บัญชี ChatGPT ที่มีอยู่ • ไม่ต้องใช้ API Key • ไม่มีค่าบริการ API เพิ่มจากหน้านี้")
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        st.subheader("01 · ตั้งค่างานออกแบบ")
        kind = st.selectbox("ประเภทงาน", ["ป้ายไวนิล", "ราชการ / โรงเรียน", "งานศพ / ภาพอาลัย",
             "งานบุญ / งานวัด", "ป้ายร้านค้า / เมนู", "สติ๊กเกอร์", "โลโก้ / ตรายาง", "เสื้อพิมพ์ลาย", "ฟื้นฟูภาพ / รีทัช", "ลบพื้นหลัง"])
        a,b = st.columns(2)
        w = a.number_input("กว้าง (ซม.)", min_value=1.0, max_value=2000.0, value=200.0, step=1.0)
        h = b.number_input("สูง (ซม.)", min_value=1.0, max_value=2000.0, value=100.0, step=1.0)
        st.caption(f"{'แนวนอน' if w>h else 'แนวตั้ง' if w<h else 'สี่เหลี่ยมจัตุรัส'} • ขนาดงาน {w:g} × {h:g} ซม.")
        message = st.text_area("ข้อความบนป้าย (ตามต้นฉบับ)", height=150, max_chars=5000)
        no_text = st.checkbox("ไม่ใส่ข้อความ / สร้างเฉพาะภาพ")
        style = st.selectbox("สไตล์", ["เรียบหรู มืออาชีพ", "ราชการ น้ำเงิน–ทอง", "แดง–ขาว อ่านไกล", "ลายไทย", "สีสด", "มินิมอล", "Vector คมชัด", "ตามภาพอ้างอิง"])
        detail = st.text_area("รายละเอียด / สี / สิ่งที่ต้องการแก้", height=95, max_chars=5000)
        st.caption("ถ้ามีรูปบุคคลหรือโลโก้ ให้แนบรูปโดยตรงใน ChatGPT หลังเปิดคำสั่ง")
        prompt = "\n".join([
            f"สร้างภาพงานประเภท {kind} สำหรับงานพิมพ์ ขนาดจริง {w:g} x {h:g} ซม. อัตราส่วน {w/h:.5f}:1",
            f"สไตล์ {style}. จัดองค์ประกอบสมดุล อ่านง่ายจากระยะไกล รักษาสัดส่วนภาพ ไม่บิดเบือน",
            "ห้ามสร้างข้อความหรืออักษรใดๆ" if no_text else "ข้อความบนป้ายตามต้นฉบับทุกตัว ห้ามเปลี่ยนชื่อ วันที่ ตัวเลข และเบอร์โทร:\n"+message,
            "รายละเอียด: "+detail, "รักษาใบหน้าและโลโก้ตามรูปอ้างอิงให้ใกล้เคียงที่สุด ตรวจสระและวรรณยุกต์ไทย ห้ามใส่ลายน้ำหรือข้อความที่ไม่ได้ขอ",
            "หากเป็นป้าย ให้สร้างภาพหน้าตรงเต็มพื้นที่ ไม่ใช่ภาพจำลองติดตั้งป้าย"
        ])
        st.markdown("**ใช้บัญชี ChatGPT เดิม (ไม่ต้องใช้ API Key)**")
        gpt_prompt = prompt + "\nสร้างภาพให้เลย และส่งออก PNG ตามที่ระบบรองรับ"
        gpt_url = "https://chatgpt.com/?q=" + quote(gpt_prompt, safe="")
        if len(gpt_url) <= 25000:
            st.link_button("✦ สร้างป้ายด้วย ChatGPT (ไม่เสียค่า API)", gpt_url, use_container_width=True, type="primary")
        else:
            st.link_button("เปิด ChatGPT", "https://chatgpt.com/", use_container_width=True)
            st.caption("คำสั่งยาวเกินลิงก์ ให้คัดลอกจากช่องดูคำสั่ง AI แล้ววางในแชท")
        st.caption("เปิด ChatGPT โดยใช้บัญชีที่เข้าสู่ระบบอยู่ หากข้อความไม่ขึ้นให้คัดลอกจากช่องดูคำสั่ง AI; ต้องแนบรูปอ้างอิงในแชทใหม่ด้วยตนเอง ภาพจะไม่กลับเข้าเว็บอัตโนมัติ")
        with st.expander("ดูคำสั่ง AI"):
            st.text_area("คำสั่งพร้อมคัดลอก", value=gpt_prompt, height=200)
    with right:
        st.subheader("02 · พื้นที่แสดงผลงาน")
        st.caption("บันทึกภาพที่สร้างเสร็จจาก ChatGPT แล้วอัปโหลดที่นี่ เพื่อแสดงตัวอย่างและดาวน์โหลด PNG")
        upload = st.file_uploader("นำภาพจาก ChatGPT กลับเข้าเว็บ", type=["png","jpg","jpeg","webp"])
        raw = None
        if upload is not None:
            try:
                if upload.size > 20 * 1024 * 1024:
                    raise ValueError("ไฟล์เกิน 20 MB")
                with Image.open(upload) as source:
                    if source.width * source.height > 35_000_000:
                        raise ValueError("ภาพใหญ่เกิน 35 ล้านพิกเซล")
                    buf = BytesIO()
                    ImageOps.exif_transpose(source).convert("RGBA").save(buf, format="PNG")
                    raw = buf.getvalue()
            except Exception:
                st.error("เปิดภาพไม่ได้ หรือไฟล์มีขนาดใหญ่เกินกำหนด")
        if not raw:
            st.markdown('<div style="min-height:320px;border:2px dashed #9ab0cc;border-radius:18px;background:#f2f6fb;display:grid;place-items:center;text-align:center;color:#526783;padding:24px">ภาพป้ายจะแสดงที่นี่หลังอัปโหลด<br>ยังไม่ได้อัปโหลดภาพ</div>', unsafe_allow_html=True)
        else:
            st.image(raw, use_container_width=True)
            with Image.open(BytesIO(raw)) as im:
                st.caption(f"ภาพจาก AI: {im.width} × {im.height} px • กรุณาตรวจข้อความและใบหน้าก่อนพิมพ์")
            st.download_button("⬇ ดาวน์โหลด PNG ต้นฉบับ", raw, "thanasilp_ai_original.png", "image/png", use_container_width=True)
            ew,eh = w,h
            st.write(f"ขนาดงานที่สร้าง {ew:g} × {eh:g} ซม.")
            st.caption("ส่งออกตามสัดส่วนจริง โดยไม่ตัดหรือยืดภาพ (อาจมีขอบสี) • การขยายไม่เพิ่มรายละเอียดจริงเท่าการสร้างภาพความละเอียดสูง")
            bg = st.color_picker("สีขอบพื้นที่ส่วนเกิน", "#ffffff")
            if st.button("เตรียม PNG สัดส่วนจริง 4K", use_container_width=True):
                with st.spinner("กำลังจัดขนาดไฟล์"):
                    data, dims, dpi = export_image(raw,ew,eh,3840,bg)
                st.session_state["ai_studio_export"] = (data,dims,dpi,raw,ew,eh,bg)
            export = st.session_state.get("ai_studio_export")
            if export and len(export) == 7 and export[3:] == (raw,ew,eh,bg):
                data,dims,dpi,*_ = export
                st.caption(f"{dims[0]} × {dims[1]} px • {dpi:g} DPI ที่ขนาดจริง")
                st.download_button("⬇ ดาวน์โหลด PNG 4K",data,"thanasilp_ai_4k.png","image/png",use_container_width=True)
        st.info("สำหรับ 8K / 16K ใช้เครื่องมืออัพสเกลเดิมของร้านต่อได้ โดยดาวน์โหลดภาพแล้วนำเข้าเครื่องมือนั้น")
        st.link_button("เปิดเครื่องมืออัพสเกลเดิม", "https://thanasin-ai-design.streamlit.app/?studio=resize", use_container_width=True)
