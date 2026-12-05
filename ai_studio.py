"""ChatGPT sign studio: no paid API requests."""
import base64
import re
import secrets
import time
import requests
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

def bridge_config():
    try:
        endpoint = str(st.secrets.get("BRIDGE_URL", "")).strip()
        secret = str(st.secrets.get("BRIDGE_SECRET", "")).strip()
        gpt = str(st.secrets.get("BRIDGE_GPT_URL", "")).strip()
        if re.fullmatch(r"https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec", endpoint) and len(secret)>=32 and re.fullmatch(r"https://chatgpt\.com/g/g-[A-Za-z0-9_-]+",gpt):
            return endpoint,secret,gpt
    except Exception:
        pass
    return None

def bridge_request(config, operation, job):
    response = requests.post(config[0],json={"operation":operation,"job":job,"secret":config[1]},timeout=(5,15))
    response.raise_for_status()
    return response.json()

def normalize_bridge_image(data):
    if len(data)>8*1024*1024:
        raise ValueError("Image too large")
    with Image.open(BytesIO(data)) as im:
        if im.width*im.height>35_000_000:
            raise ValueError("Image too large")
        b=BytesIO()
        ImageOps.exif_transpose(im).convert("RGBA").save(b,format="PNG")
        return b.getvalue()

def bridge_status(config):
    active=bool(config and st.session_state.get("bridge_job") and not st.session_state.get("bridge_raw"))
    @st.fragment(run_every="5s" if active else None)
    def poll():
        if not config or not st.session_state.get("bridge_job") or st.session_state.get("bridge_raw"):
            return
        if time.time()>st.session_state.get("bridge_expires",0):
            st.warning("หมดเวลารับภาพ กรุณาสร้างงานใหม่")
            return
        try:
            result=bridge_request(config,"retrieve",st.session_state["bridge_job"])
            if result.get("ok") and result.get("ready"):
                st.session_state["bridge_raw"]=normalize_bridge_image(base64.b64decode(result["base64"],validate=True))
                st.rerun()
            elif result.get("ok"):
                st.info("รอภาพจาก ChatGPT • ระบบตรวจรับภาพทุก 5 วินาทีขณะเปิดหน้าเว็บ")
            else:
                st.warning("ยังรับภาพไม่ได้: งานอาจหมดอายุหรือยังไม่ได้ลงทะเบียน")
        except Exception:
            st.warning("ยังเชื่อมต่อระบบรับภาพไม่ได้ จะตรวจใหม่เมื่อหน้าเว็บเปิดอยู่")
    poll()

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
    config = bridge_config()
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
        st.markdown("**ส่งภาพกลับเว็บไซต์อัตโนมัติ • AI Bridge (ทดลอง)**")
        if config:
            if st.button("เริ่มงานรับภาพอัตโนมัติ",type="primary",use_container_width=True):
                try:
                    job=secrets.token_hex(32)
                    if not bridge_request(config,"register",job).get("ok"):
                        raise ValueError("Registration failed")
                    st.session_state["bridge_job"]=job
                    st.session_state["bridge_expires"]=time.time()+30*60
                    st.session_state["bridge_raw"]=None
                    st.session_state["bridge_dims"]=(w,h)
                    st.session_state["bridge_prompt"]=prompt
                except Exception:
                    st.error("ลงทะเบียนงานไม่สำเร็จ กรุณาตรวจการตั้งค่าระบบรับภาพ")
            if st.session_state.get("bridge_job") and time.time()<st.session_state.get("bridge_expires",0):
                transfer_prompt=st.session_state["bridge_prompt"]+"\nสร้างภาพให้เลย เมื่อเสร็จแล้วให้ส่งภาพล่าสุดด้วย Action upload ไปยังธนศิลป์ AI Bridge โดยใช้ job: "+st.session_state["bridge_job"]+" หลังฉันอนุญาตให้ส่งภาพ"
                st.link_button("เปิด GPT ธนศิลป์ เพื่อสร้างและส่งภาพ",config[2],use_container_width=True)
                st.text_area("คัดลอกคำสั่งนี้ไปวางใน GPT ธนศิลป์",value=transfer_prompt,height=180)
                st.caption("งานรับภาพมีอายุ 30 นาที อาจต้องกดยืนยันใน ChatGPT ก่อนส่งภาพ")
        else:
            st.info("ระบบรับภาพอัตโนมัติยังไม่เปิดใช้งานบนเซิร์ฟเวอร์ ระหว่างนี้ใช้ปุ่ม ChatGPT และอัปโหลดภาพเองได้ตามเดิม")
        st.divider()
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
        bridge_status(config)
        if st.session_state.get("bridge_raw"):
            st.success("ได้รับภาพจาก ChatGPT ผ่าน AI Bridge แล้ว")
        st.caption("หรือบันทึกภาพที่สร้างเสร็จจาก ChatGPT แล้วอัปโหลดที่นี่ด้วยตนเอง")
        upload = st.file_uploader("นำภาพจาก ChatGPT กลับเข้าเว็บ", type=["png","jpg","jpeg","webp"])
        raw = st.session_state.get("bridge_raw")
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
            ew,eh = st.session_state.get("bridge_dims",(w,h)) if upload is None and st.session_state.get("bridge_raw") else (w,h)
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
