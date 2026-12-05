"""Direct AI image studio for Thanasilp AI Design."""
import base64
import math
import os
import time
from io import BytesIO
from urllib.parse import quote

import requests
import streamlit as st
from PIL import Image, ImageOps, ImageColor

API = "https://api.openai.com/v1/images"
MODELS = {"ละเอียด • Sunburst": "gpt-image-2.6-sunburst",
          "รวดเร็ว • Flare": "gpt-image-2.6-flare"}

def secret(name):
    try:
        return str(st.secrets.get(name, os.getenv(name, ""))).strip()
    except Exception:
        return os.getenv(name, "").strip()

def size_for(w, h):
    ratio = max(1/3, min(3, w/h))
    # Stay below experimental resolution limits; multiples of 16.
    if ratio >= 1:
        return f"1536x{max(512, round(1536/ratio/16)*16)}"
    return f"{max(512, round(1536*ratio/16)*16)}x1536"

def prepare(upload):
    if upload.size > 15*1024*1024:
        raise ValueError("ไฟล์อ้างอิงต้องไม่เกิน 15 MB ต่อภาพ")
    with Image.open(upload) as im:
        if im.width * im.height > 30_000_000:
            raise ValueError("รูปอ้างอิงใหญ่เกิน 30 ล้านพิกเซล")
        im = ImageOps.exif_transpose(im).convert("RGBA")
        im.thumbnail((2048, 2048), Image.Resampling.LANCZOS)
        out = BytesIO()
        im.save(out, format="PNG")
        return out.getvalue()

def request_image(key, prompt, model, quality, size, refs):
    fields = dict(model=model, prompt=prompt, quality=quality,
                  size=size, output_format="png", n=1)
    headers = {"Authorization": "Bearer " + key}
    if refs:
        files = [("image[]", (f"reference-{i}.png", b, "image/png"))
                 for i, b in enumerate(refs)]
        res = requests.post(API + "/edits", headers=headers,
                            data={k:str(v) for k,v in fields.items()},
                            files=files, timeout=(15, 240))
    else:
        res = requests.post(API + "/generations", headers=headers,
                            json=fields, timeout=(15, 240))
    if not res.ok:
        status = res.status_code
        messages = {401:"API Key ไม่ถูกต้อง", 403:"บัญชียังไม่มีสิทธิ์ใช้โมเดล หรือยังไม่ได้ยืนยันองค์กร",
                    429:"เกินขีดจำกัด API หรือเครดิตไม่เพียงพอ",
                    400:"คำขอไม่ผ่านการตรวจสอบ กรุณาตรวจข้อความและรูปอ้างอิง"}
        raise ValueError(f"API {status}: " + messages.get(status, "ระบบ AI ขัดข้อง กรุณาตรวจสอบบัญชี API"))
    raw = base64.b64decode(res.json()["data"][0]["b64_json"], validate=True)
    with Image.open(BytesIO(raw)) as im:
        out = BytesIO()
        im.save(out, format="PNG")
        return out.getvalue()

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
    สร้างป้ายและแก้ไขภาพในเว็บไซต์เดียว · ส่งออก PNG สำหรับงานพิมพ์</div>
    """, unsafe_allow_html=True)
    # No studio password. Shared billing is deliberately opt-in on a public site.
    server_key = secret("OPENAI_API_KEY")
    shared_enabled = secret("AI_STUDIO_ALLOW_SHARED_KEY").lower() in ("true", "1", "yes")
    key = server_key if shared_enabled else ""
    if not key:
        st.info("ไม่ต้องเข้าสู่ระบบหรือกรอกรหัสผ่านเว็บไซต์ • ยังไม่ได้เปิดเครดิต AI ของร้าน")
        with st.expander("ตั้งค่าการเชื่อมต่อ AI สำหรับเจ้าของร้าน"):
            st.write("Streamlit Cloud → Manage app → Settings → Secrets")
            st.code('OPENAI_API_KEY = "ใส่คีย์ของคุณที่นี่"\nAI_STUDIO_ALLOW_SHARED_KEY = true', language="toml")
            st.warning("เปิดใช้เครดิตร่วมเฉพาะเมื่อจำกัดสิทธิ์เข้าถึงแอปแล้ว หรือยอมรับว่าผู้เข้าชมเว็บไซต์สาธารณะทุกคนสามารถใช้เครดิตร้านได้ ห้ามใส่คีย์จริงใน GitHub หรือแชท")
            st.link_button("สร้าง API Key", "https://platform.openai.com/api-keys")
            st.link_button("ตั้งค่าการชำระเงิน API", "https://platform.openai.com/settings/organization/billing/overview")
        key = st.text_input("API Key ของผู้ใช้งาน (ถ้าต้องการใช้เครดิตของตนเอง)", type="password", key="ai_studio_personal_key", help="ไม่ใช่รหัสผ่านเว็บไซต์ ใช้เฉพาะคีย์ของบัญชี OpenAI API ที่คุณเป็นเจ้าของ").strip()
    else:
        st.caption("เปิดใช้งาน AI ด้วยเครดิตของร้านแล้ว • ไม่ต้องกรอกรหัสผ่าน")
    authorized = bool(key)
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
        uploads = st.file_uploader("แนบภาพลูกค้า โลโก้ หรือป้ายต้นฉบับ (ไม่เกิน 3 ภาพ)", type=["png","jpg","jpeg","webp"], accept_multiple_files=True)
        use_previous = st.checkbox("ใช้ภาพที่สร้างล่าสุดเป็นต้นฉบับสำหรับแก้ไข", disabled=not bool(st.session_state.get("ai_studio_image")))
        model_label = st.selectbox("โมเดล AI", list(MODELS))
        quality_label = st.selectbox("คุณภาพการสร้าง", ["สูง", "กลาง", "ร่างประหยัด"])
        quality = {"สูง":"high","กลาง":"medium","ร่างประหยัด":"low"}[quality_label]
        size = size_for(w,h)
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
            st.link_button("เปิด ChatGPT พร้อมคำสั่งสร้างป้าย", gpt_url, use_container_width=True)
        else:
            st.link_button("เปิด ChatGPT", "https://chatgpt.com/", use_container_width=True)
            st.caption("คำสั่งยาวเกินลิงก์ ให้คัดลอกจากช่องดูคำสั่ง AI แล้ววางในแชท")
        st.caption("เปิด ChatGPT โดยใช้บัญชีที่เข้าสู่ระบบอยู่ หากข้อความไม่ขึ้นให้คัดลอกจากช่องดูคำสั่ง AI; ต้องแนบรูปอ้างอิงในแชทใหม่ด้วยตนเอง ภาพจะไม่กลับเข้าเว็บอัตโนมัติ")
        st.divider()
        st.markdown("**สร้างภาพในเว็บไซต์ด้วย OpenAI API (ทางเลือก)**")
        st.caption("การสร้าง/แก้ไขส่งข้อมูลและรูปอ้างอิงไปยัง OpenAI และคิดค่าบริการ API ต่อครั้ง")
        clicked = st.button("✦ สร้าง / แก้ไขป้าย AI", type="primary", use_container_width=True, disabled=not authorized)
        if clicked and authorized:
            if len(uploads)>3:
                st.error("แนบได้ไม่เกิน 3 ภาพ")
            elif not (message.strip() or detail.strip() or uploads or use_previous or no_text):
                st.error("กรุณากรอกข้อความ รายละเอียด หรือแนบภาพ")
            elif time.monotonic()-st.session_state.get("ai_studio_last_call", -10000)<10:
                st.warning("กรุณาเว้นระยะก่อนสร้างภาพครั้งถัดไป")
            else:
                try:
                    refs = [prepare(u) for u in uploads]
                    if use_previous:
                        refs.insert(0, st.session_state["ai_studio_image"])
                    st.session_state["ai_studio_last_call"] = time.monotonic()
                    with st.spinner("กำลังสร้างภาพด้วย AI..."):
                        raw = request_image(key,prompt,MODELS[model_label],quality,size,refs)
                    st.session_state["ai_studio_image"] = raw
                    st.session_state["ai_studio_dimensions"] = (w,h)
                    st.success("สร้างภาพสำเร็จ")
                except ValueError as exc:
                    st.error(str(exc))
                except requests.RequestException:
                    st.error("เชื่อมต่อ API ไม่สำเร็จ หรือใช้เวลานานเกินกำหนด โปรดตรวจสถานะก่อนลองใหม่")
                except Exception:
                    st.error("ประมวลผลภาพไม่สำเร็จ กรุณาตรวจรูปและลองใหม่")
        with st.expander("ดูคำสั่ง AI"):
            st.text_area("คำสั่งพร้อมคัดลอก", value=prompt, height=200, disabled=True)
    with right:
        st.subheader("02 · พื้นที่แสดงผลงาน")
        raw = st.session_state.get("ai_studio_image")
        if not raw:
            st.markdown('<div style="min-height:320px;border:2px dashed #9ab0cc;border-radius:18px;background:#f2f6fb;display:grid;place-items:center;text-align:center;color:#526783;padding:24px">ภาพป้ายที่สร้างด้วย AI จะแสดงที่นี่<br>ยังไม่มีภาพที่สร้าง</div>', unsafe_allow_html=True)
        else:
            st.image(raw, use_container_width=True)
            with Image.open(BytesIO(raw)) as im:
                st.caption(f"ภาพจาก AI: {im.width} × {im.height} px • กรุณาตรวจข้อความและใบหน้าก่อนพิมพ์")
            st.download_button("⬇ ดาวน์โหลด PNG ต้นฉบับ", raw, "thanasilp_ai_original.png", "image/png", use_container_width=True)
            ew,eh = st.session_state["ai_studio_dimensions"]
            st.write(f"ขนาดงานที่สร้าง {ew:g} × {eh:g} ซม.")
            st.caption("ส่งออกตามสัดส่วนจริง โดยไม่ตัดหรือยืดภาพ (อาจมีขอบสี) • การขยายไม่เพิ่มรายละเอียดจริงเท่าการสร้างภาพความละเอียดสูง")
            bg = st.color_picker("สีขอบพื้นที่ส่วนเกิน", "#ffffff")
            if st.button("เตรียม PNG สัดส่วนจริง 4K", use_container_width=True):
                with st.spinner("กำลังจัดขนาดไฟล์"):
                    data, dims, dpi = export_image(raw,ew,eh,3840,bg)
                st.session_state["ai_studio_export"] = (data,dims,dpi,raw)
            export = st.session_state.get("ai_studio_export")
            if export and export[3] == raw:
                data,dims,dpi,_ = export
                st.caption(f"{dims[0]} × {dims[1]} px • {dpi:g} DPI ที่ขนาดจริง")
                st.download_button("⬇ ดาวน์โหลด PNG 4K",data,"thanasilp_ai_4k.png","image/png",use_container_width=True)
        st.info("สำหรับ 8K / 16K ใช้เครื่องมืออัพสเกลเดิมของร้านต่อได้ โดยดาวน์โหลดภาพแล้วนำเข้าเครื่องมือนั้น")
        st.link_button("เปิดเครื่องมืออัพสเกลเดิม", "https://thanasin-ai-design.streamlit.app/?studio=resize", use_container_width=True)
