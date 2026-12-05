import html
from urllib.parse import quote

import streamlit as st
import streamlit.components.v1 as components
from photo_presets import GROUPS as PHOTO_PRESET_GROUPS, options_for as photo_preset_options, preset_instruction

st.set_page_config(page_title="ธนศิลป์ AI Design", page_icon="🟠", layout="wide")

# Private direct AI studio; keep all existing tools unchanged.
if st.query_params.get("studio") == "ai":
    st.link_button("🏠 กลับเว็บไซต์หลัก", "https://thanasin-ai-design.streamlit.app/")
    try:
        from ai_studio import render
        render()
    except Exception as exc:
        st.error("เปิดสตูดิโอ AI ไม่สำเร็จ: " + type(exc).__name__)
        st.caption("เครื่องมือเดิมยังใช้งานจากหน้าหลักได้")
    st.stop()

# Standalone PNG converter (does not change existing design tools).
if st.query_params.get("studio") == "png":
    from png_converter import render_png_converter
    st.link_button("🏠 กลับเว็บไซต์หลัก", "https://thanasin-ai-design.streamlit.app/")
    render_png_converter()
    st.stop()


# Retired memorial/template entry links now open the image upscale tool.
# The main prompt builder and separate PNG converter remain available.
# Independent Smart Re-layout entry: does not depend on the large print-studio module.
if st.query_params.get("studio") == "smart":
    st.title("🛡️ ธนศิลป์ • เปลี่ยนขนาดไม่ตัดภาพ / ให้ AI ออกแบบใหม่ทั้งงาน")
    st.link_button("🏠 กลับเว็บไซต์หลัก", "https://thanasin-ai-design.streamlit.app/")
    try:
        from io import BytesIO
        from PIL import Image, ImageOps
        from smart_relayout import render_smart_relayout
        smart_upload = st.file_uploader(
            "อัปโหลดภาพป้ายต้นฉบับ PNG / JPG / TIFF",
            type=["png", "jpg", "jpeg", "tif", "tiff"],
            key="smart_direct_upload",
        )
        source_image = None
        if smart_upload is not None:
            if smart_upload.name.lower().startswith("thanasilp_smart_relayout"):
                st.warning("ไฟล์นี้ดูเหมือนผลลัพธ์จัดบล็อกเวอร์ชันเก่า ซึ่งอาจมีรอยตัดเป็นแถบติดอยู่ในภาพแล้ว "
                           "กรุณาอัปโหลดไฟล์ต้นฉบับก่อนแก้แทน เพราะส่วนที่ถูกตัดหายไปไม่สามารถกู้คืนด้วยการย่อ–ขยายธรรมดา")
            elif smart_upload.name.lower().startswith("thanasilp_no_cut"):
                st.warning("ไฟล์นี้เป็นผลลัพธ์ที่อาจมีพื้นหลัง/ขอบสีเทาถูกรวมไว้ในภาพแล้ว "
                           "หากต้องการงานเต็มขอบจริง ควรอัปโหลดภาพต้นฉบับก่อนทำขอบ "
                           "ไม่เช่นนั้นขอบเดิมอาจยังปรากฏอยู่แม้เลือกโหมดเต็มขอบ")
            if smart_upload.size > 30 * 1024 * 1024:
                st.error("ไฟล์ใหญ่เกิน 30 MB กรุณาลดขนาดไฟล์")
            else:
                try:
                    with Image.open(BytesIO(smart_upload.getvalue())) as input_image:
                        if input_image.width * input_image.height > 35_000_000:
                            st.error("รูปต้นฉบับใหญ่เกิน 35 ล้านพิกเซล กรุณาลดขนาดก่อน")
                        else:
                            source_image = ImageOps.exif_transpose(input_image).convert("RGBA")
                except (OSError, ValueError):
                    st.error("เปิดภาพไม่ได้ กรุณาลองไฟล์ PNG, JPG หรือ TIFF ที่สมบูรณ์")
        render_smart_relayout(source_image)
    except Exception as exc:
        st.error("เครื่องมือจัดองค์ประกอบใหม่มีข้อผิดพลาด: " + type(exc).__name__)
        st.caption("เครื่องมือสร้างคำสั่งและสตูดิโอเดิมยังเปิดจากหน้าหลักได้")
    st.stop()

# Direct entry to resize/DPI, sharpening presets and an immediately visible before/after slider.
if st.query_params.get("studio") in ("resize", "workshop", "templates", "memorial", "memorial-classic", "all-templates"):
    st.title("🔎 ธนศิลป์ • อัพสเกลภาพ / ปรับความคม / ลากก่อน–หลัง")
    st.link_button("🏠 กลับหน้าเว็บไซต์หลัก", "https://thanasin-ai-design.streamlit.app/")
    try:
        # Streamlit can keep imported Python modules cached across page reruns.
        # Re-import the current file so resize reflects the latest deployed commit.
        import importlib
        import print_studio
        importlib.reload(print_studio)
        st.caption("✅ รุ่นล่าสุด: ปรับขนาดไม่เสียรูปทรง | 150×200 → 100×200 | 12 พ.ย. 2569")
        print_studio._tool_resize()
    except Exception as exc:
        st.warning("เกิดปัญหาเปิดระบบอัพสเกลหลัก กำลังแสดงเครื่องมือเปรียบเทียบสำรอง กรุณาอย่าใช้พรีวิวสำรองแทนไฟล์พิมพ์")
        st.error("รหัสข้อผิดพลาดของเครื่องมืออัพสเกล: " + type(exc).__name__ + " (ส่งภาพข้อความนี้มาได้ หากยังพบปัญหา)")
        from print_preview import render_quality_from_images
        from PIL import Image, ImageOps, ImageEnhance
        from io import BytesIO
        image_upload = st.file_uploader("อัปโหลดภาพสำหรับดูความคมชัด", type=["jpg", "jpeg", "png"], key="resize_fallback_upload")
        if image_upload is not None:
            with Image.open(BytesIO(image_upload.getvalue())) as source:
                im = ImageOps.exif_transpose(source).convert("RGB")
                im.thumbnail((1400, 900))
                sharp = ImageEnhance.Sharpness(im).enhance(2.0)
                render_quality_from_images(im, sharp, title="ลากดูการปรับคมเบื้องต้นบนภาพของคุณ")
        st.caption("หน้าเครื่องมือสำรองเป็นตัวดูภาพเท่านั้น หากยังพบหน้านี้ กรุณาส่งภาพหน้าจอข้อผิดพลาดมา")
    st.stop()

# Only load the selected tool when required; a broken optional editor must
# never take the entire sign-design site offline.
if st.query_params.get("studio") == "compare":
    st.title("🔍 ธนศิลป์ • ลากเส้นดูความคมชัด ก่อน–หลัง")
    st.link_button("🏠 กลับหน้าเว็บไซต์หลัก", "https://thanasin-ai-design.streamlit.app/")
    try:
        import importlib
        import print_studio
        importlib.reload(print_studio)
        print_studio._tool_quality_comparison()
    except Exception:
        # Independent comparison fallback, no advanced-editor dependencies.
        from PIL import Image, ImageOps
        from io import BytesIO

        st.warning("โหมดสตูดิโอกำลังปรับปรุง แต่ยังใช้พรีวิวกับภาพจริงสองไฟล์ได้")
        left, right = st.columns(2)
        with left:
            source_before = st.file_uploader("ก่อนแก้", type=["png","jpg","jpeg"], key="fallback_before")
        with right:
            source_after = st.file_uploader("หลังแก้", type=["png","jpg","jpeg"], key="fallback_after")
        if source_before is not None and source_after is not None:
            with Image.open(BytesIO(source_before.getvalue())) as im_before:
                before_image = ImageOps.exif_transpose(im_before).copy()
            with Image.open(BytesIO(source_after.getvalue())) as im_after:
                after_image = ImageOps.exif_transpose(im_after).copy()
            from print_preview import render_quality_from_images
            render_quality_from_images(before_image, after_image)
    st.stop()

st.markdown("""
<style>
.block-container{max-width:1480px;padding-top:1.05rem;padding-bottom:2.4rem}
.t-header{
 position:relative;isolation:isolate;overflow:hidden;text-align:center;
 background:
 radial-gradient(ellipse at 48% 0%,rgba(0,155,255,.65),transparent 38%),
 radial-gradient(circle at 91% 60%,rgba(0,159,255,.45),transparent 32%),
 linear-gradient(135deg,#00143c 0%,#004cc7 38%,#033fbd 62%,#001038 100%);
 border:2px solid #2379e8;border-radius:22px;padding:23px 30px 22px;margin:0 0 23px;
 box-shadow:inset 0 0 46px #006bff8c,0 14px 28px #001a4c3a;
}
.t-header:before{
 content:"";position:absolute;inset:-25% -12%;pointer-events:none;z-index:-1;
 background:repeating-linear-gradient(135deg,transparent 0,transparent 130px,#00c6ff24 131px,#009dff11 148px,transparent 161px);
 transform:skewY(-5deg);
}
.t-header:after{
 content:"";position:absolute;inset:0;pointer-events:none;z-index:-1;
 background:radial-gradient(circle at 8% 17%,#00bbff44,transparent 21%),radial-gradient(circle at 98% 85%,#00baff55,transparent 25%);
}
.t-title{font-size:clamp(37px,6.3vw,88px);font-weight:1000;line-height:1.21;margin:0 0 14px;letter-spacing:-1.3px;filter:drop-shadow(0 5px 2px #00102e)}
.t-title .brand,.t-title .design{color:#f8fcff;-webkit-text-stroke:1px #91c8ff;text-shadow:1px 3px 0 #1258bc,3px 6px 0 #001e68,0 0 19px #36b6ff}
.t-title .ai{color:#ffcf35;-webkit-text-stroke:1px #fff2a9;text-shadow:1px 3px 0 #e89000,3px 6px 0 #704000,0 0 24px #ffdd40}
.t-title .design{font-style:italic}
.t-sub{font-size:clamp(17px,2.15vw,30px);font-weight:850;color:#fff;line-height:1.42;margin:10px auto 14px;padding:13px 18px;max-width:1120px;border-radius:65px;background:linear-gradient(95deg,#001849de,#031451d9);border:2px solid #00c5ff;box-shadow:0 0 17px #00c8ffb0,inset 0 0 22px #004fce}
.t-accent{color:#ffcf32;font-weight:1000;text-shadow:0 1px 7px #b26b00}
.t-ai-names{color:#14e4ff;font-weight:950;text-shadow:0 0 8px #009ad1}
.t-shop-offer{max-width:1110px;margin:20px auto 14px;padding:13px 20px;border-radius:20px;line-height:1.3;background:linear-gradient(180deg,#fff5ad,#ffcf23 50%,#fba911);border:3px solid #ffe977;box-shadow:inset 0 0 9px #ffffffbb,0 5px 0 #a66400,0 8px 21px #020e2b8c;color:#052c80;font-size:clamp(20px,3vw,42px);font-weight:1000;text-shadow:1px 1px 0 #fff7bd}
.t-service-highlight{color:#05286c;font-weight:1000}
.t-shop-offer strong{color:#d20f14;font-weight:1000;text-shadow:1px 1px #fff}
.t-shop-contact{display:table;max-width:100%;margin:12px auto 14px;padding:9px 20px;color:white;background:#002057;border-radius:50px;border:2px solid #23d5ff;box-shadow:0 0 15px #00ccff99;font-size:clamp(19px,2.3vw,31px);font-weight:850}
.t-shop-contact a{display:inline-block;margin-left:8px;padding:1px 16px;border-radius:28px;background:linear-gradient(#fff59e,#ffc02c);color:#002969!important;text-decoration:none;font-weight:1000;font-size:1.12em;box-shadow:inset 0 0 9px #fff,0 3px 0 #b17100}
.t-shop-buttons{display:flex;justify-content:center;gap:11px;flex-wrap:wrap;margin:14px 0 8px}
.t-contact-call,.t-contact-line{display:inline-block;padding:10px 17px;border-radius:12px;font-weight:800;text-decoration:none!important;color:white!important}
.t-contact-call{background:linear-gradient(120deg,#e96d12,#ff9d26);border:1px solid #ffd58a}
.t-contact-line{background:#07a74e;border:1px solid #74da96}
.t-tags{display:flex;justify-content:center;gap:9px;flex-wrap:wrap;margin-top:12px}
.t-tag{padding:6px 13px;border-radius:999px;font-size:12px;font-weight:800;color:#fff;background:#052e74bb;border:1px solid #5ba9f8}
.t-tag.orange{background:linear-gradient(120deg,#f66e20,#ffa43b);border-color:#ffe39b}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px}
div.stLinkButton a{border-radius:11px;font-weight:750}
h2,h3{color:#0e3a7a}
.form-section-title{font-size:22px!important;line-height:1.35;font-weight:850;color:#0a3679;margin:2px 0 11px;letter-spacing:0}
@media(max-width:700px){
 .t-header{padding:17px 10px;border-radius:15px}
 .t-title{font-size:clamp(31px,8.2vw,49px)}
 .t-sub{font-size:clamp(14px,4.1vw,19px);border-radius:19px;padding:12px 10px}
 .t-shop-offer{font-size:clamp(18px,5vw,25px);padding:11px 8px;border-radius:13px}
 .t-shop-contact{font-size:clamp(15px,4.3vw,22px);padding:8px}
 .t-shop-contact a{margin-left:3px;padding:2px 6px}
 .t-tags{gap:6px}.t-tag{font-size:11px;padding:6px 9px}
}

/* Reference-inspired feature cards and responsive form workspace */
body,[data-testid="stAppViewContainer"]{background:linear-gradient(180deg,#e9f5ff 0,#f4f9ff 420px,#ffffff 100%)}
.th-nav{background:linear-gradient(90deg,#001848,#0745a5);color:white;padding:12px 22px;border-radius:14px;margin-bottom:12px;display:flex;align-items:center;justify-content:space-between;gap:15px;flex-wrap:wrap;border-bottom:2px solid #11d5ff;font-size:15px;font-weight:750}
.th-nav strong{font-size:20px;color:#ffe075}.th-nav a{color:#fff5ce;text-decoration:none}
.th-features{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px;margin:0 0 20px}
.th-feature{background:linear-gradient(155deg,#fff,#eaf4ff);border:1px solid #d1e3f9;border-radius:17px;padding:16px 13px;display:flex;gap:12px;align-items:center;box-shadow:0 5px 14px #002b6d18}
.th-feature-icon{font-size:28px;background:#0759e9;color:white;border-radius:12px;padding:9px 12px}
.th-feature:nth-child(2) .th-feature-icon{background:#f43877}.th-feature:nth-child(3) .th-feature-icon{background:#0cac6d}.th-feature:nth-child(4) .th-feature-icon{background:#f27617}
.th-feature b{font-size:15px;color:#042e77}.th-feature span{color:#607089;font-size:12px;line-height:1.5}
.th-section-h{background:linear-gradient(100deg,#063b9c,#0060e0);border-radius:11px;padding:13px 17px;color:white;font-size:19px;font-weight:850;margin:4px 0 18px}
.form-section-title{font-size:19px!important;border-left:5px solid #1766e9;padding-left:9px;line-height:1.4;margin:5px 0 10px}
.th-preview{background:linear-gradient(120deg,#120902,#7b3c04 55%,#291303);min-height:280px;border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff;box-shadow:inset 0 0 70px #e2aa3566;margin:11px 0 8px;overflow:hidden}
.th-preview .coffee{font-size:68px;filter:drop-shadow(2px 5px 6px #0009)}
.th-preview .coffee-title{color:#ffdf8f;font-size:clamp(34px,3.3vw,55px);font-weight:950;text-shadow:0 4px 2px #290d00}
.th-preview .coffee-sub{font-size:20px;font-weight:750}.th-preview .price{font-size:25px;color:#ffdc62;font-weight:950}
.th-foot{background:linear-gradient(105deg,#00246c,#0752b3,#00246c);border-radius:16px;color:white;display:flex;flex-wrap:wrap;justify-content:space-around;gap:14px;padding:19px;margin-top:27px;font-weight:750;text-align:center}
@media(max-width:950px){.th-features{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:570px){.th-features{grid-template-columns:1fr}.th-nav{font-size:12px}.th-feature{padding:12px}}
</style>
""",unsafe_allow_html=True)

# LINE URL can be configured in Streamlit Cloud Settings > Secrets.
# Do not insert a guessed LINE account: it might send customers to the wrong person.
try:
    line_url = str(st.secrets.get("LINE_CONTACT_URL", "")).strip()
except Exception:
    line_url = ""
line_ok = line_url.startswith(("https://lin.ee/", "https://line.me/", "https://page.line.me/"))
line_html = (
    '<a class="t-contact-line" href="' + html.escape(line_url, quote=True) +
    '" target="_blank" rel="noopener noreferrer">💬 รับออเดอร์ออกแบบ / พิมพ์ป้ายผ่าน LINE</a>'
    if line_ok else ""
)
st.markdown("""
<div class="th-nav"><strong>✦ ธนศิลป์ AI Design</strong><span>หน้าแรก　 ·　 สร้างคำสั่ง AI　 ·　 บริการงานพิมพ์</span><a href="tel:0913675929">☎ 091-367-5929</a></div>
""", unsafe_allow_html=True)

st.markdown("""
<section class="t-header">
  <div class="t-title"><span class="brand">ธนศิลป์</span> <span class="ai">AI</span> <span class="design">Design</span></div>
  <div class="t-sub">เครื่องมือสร้างคำสั่งออกแบบป้าย <span class="t-accent">สวย คมชัด อ่านง่าย</span> พร้อมนำไปสร้างภาพใน <span class="t-ai-names">ChatGPT และ Gemini</span></div>
  <div class="t-shop-offer"><span class="t-service-highlight">รับพิมพ์งานสิ่งพิมพ์ทุกชนิด</span> <strong>จัดส่งทั่วไทย</strong></div>
  <div class="t-shop-contact">สอบถามราคา <a href="tel:0913675929">091-367-5929</a></div>
  <div class="t-shop-buttons">
    <a class="t-contact-call" href="tel:0913675929">📞 โทรสอบถามราคา</a>
    """ + line_html + """
  </div>
  <div class="t-tags">
    <span class="t-tag orange">✦ ใช้งานฟรี</span>
    <span class="t-tag">ไม่ต้องใช้ API Key</span>
  </div>
</section>
""", unsafe_allow_html=True)

st.markdown("""
<div class="th-features">
<div class="th-feature"><div class="th-feature-icon">✦</div><div><b>สร้างคำสั่ง AI ได้ทันที</b><br><span>ใช้กับ ChatGPT และ Gemini</span></div></div>
<div class="th-feature"><div class="th-feature-icon">▣</div><div><b>สวย คมชัด อ่านง่าย</b><br><span>คำสั่งออกแบบหลายประเภท</span></div></div>
<div class="th-feature"><div class="th-feature-icon">▤</div><div><b>บริการงานพิมพ์จริง</b><br><span>สอบถามงานพิมพ์กับร้านโดยตรง</span></div></div>
<div class="th-feature"><div class="th-feature-icon">🚚</div><div><b>จัดส่งทั่วไทย</b><br><span>บริการจัดส่งงานสิ่งพิมพ์</span></div></div>
</div>
""", unsafe_allow_html=True)

st.link_button(
    "✦ สร้างป้าย AI โดยตรง • ธนศิลป์ AI Design Pro",
    "https://thanasin-ai-design.streamlit.app/?studio=ai",
    use_container_width=True,
    type="primary",
)
st.caption("สตูดิโอส่วนตัวของร้าน: สร้างภาพ แก้ไขภาพ และดาวน์โหลด PNG ภายในเว็บ (ต้องตั้งค่า API และรหัสผ่านก่อน)")

# One unified homepage entry for both existing image workflows.
st.link_button(
    "🔎 อัพสเกลภาพ / ปรับความคมชัด / เปรียบเทียบก่อน–หลัง",
    "https://thanasin-ai-design.streamlit.app/?studio=resize",
    use_container_width=True,
    type="primary",
)
st.caption("อัปโหลดภาพเพื่อปรับขนาดและเพิ่มความคมชัดสำหรับงานพิมพ์ พร้อมเปรียบเทียบก่อน–หลัง")

def section_title(title):
    st.markdown(f'<div class="form-section-title">{html.escape(title)}</div>', unsafe_allow_html=True)

WORK = ['ออกแบบป้ายใหม่','ฟื้นฟูภาพบุคคล / ภาพเก่า','แก้ไขภาพเดิม','ปรับคุณภาพ Ultra-Sharp','แปลงเป็นเวกเตอร์','ลบข้อความคงพื้นหลัง','เปลี่ยนสีและองค์ประกอบ','ปรับขนาดภาพ','สร้างพื้นหลังเปล่า','Depth Map / CNC']
TYPES = ['ร้านค้า / อาหาร / บริการ','งานบุญ / กฐิน / วัด','ราชการ / โรงเรียน / โครงการ','งานศพ / อาลัย','เกษียณ / แสดงความยินดี','งานวิชาการ / ประชาสัมพันธ์','ป้ายชื่อหน่วยงาน','อื่น ๆ']
STYLES = ['เรียบหรู มืออาชีพ','สุภาพ เป็นทางการ','โมเดิร์น ทันสมัย','ลายไทยประยุกต์','มินิมอล สะอาดตา','สีสันสดใส โดดเด่น','ตัวหนังสือสามมิติ','ตามภาพตัวอย่าง']

tab_sign,tab_photo,tab_graphic,tab_shirt,tab_relief,tab_print_studio,tab_extra=st.tabs(['🪧 ออกแบบป้าย','📸 แต่งภาพบุคคล','🎨 ออกแบบกราฟิก','👕 เสื้อพิมพ์ลาย','🗿 รูปนูน 2.5D / 3D','🖨️ สตูดิโองานพิมพ์','🧰 เครื่องมือพิเศษ'])

with tab_sign:
    st.markdown('<div class="th-section-h">✦ สร้างคำสั่งออกแบบป้ายด้วย AI</div>',unsafe_allow_html=True)
    st.caption('เลือกประเภทงาน ขนาดป้าย และรูปแบบ แล้วนำคำสั่งไปใช้ใน ChatGPT หรือ Gemini')

    with st.container(border=True):
        first,second=st.columns(2)
        with first:
            section_title('1. ประเภทงาน')
            work=st.selectbox('ประเภทงาน',WORK,label_visibility='collapsed')
        with second:
            section_title('2. ประเภทป้าย')
            kind=st.selectbox('ประเภทป้าย',TYPES,label_visibility='collapsed')

        cs1,cs2=st.columns([1.15,1])
        with cs1:
            section_title('3. ขนาดและทิศทางป้าย')
            direction=st.radio('ทิศทาง',['แนวนอน','แนวตั้ง','สี่เหลี่ยมจัตุรัส','ตามสัดส่วนต้นฉบับ'],horizontal=False)
            preset=st.selectbox('ขนาดสำเร็จรูป (ซม.)',['กำหนดเอง','200 × 100','300 × 150','400 × 200','120 × 240'])
        with cs2:
            section_title('4. สไตล์')
            style=st.selectbox('สไตล์',STYLES,label_visibility='collapsed')
            st.caption('เลือกสไตล์การออกแบบให้เหมาะกับงาน')
            st.info('แนบรูปตัวอย่างใน ChatGPT หรือ Gemini ได้โดยตรง',icon='🎨')
        dims={'200 × 100':(200,100),'300 × 150':(300,150),'400 × 200':(400,200),'120 × 240':(120,240)}
        if preset != 'กำหนดเอง':
            a,b=dims[preset]
            if direction=='แนวตั้ง' and a>b: a,b=b,a
            if direction=='แนวนอน' and a<b: a,b=b,a
            if direction=='สี่เหลี่ยมจัตุรัส': a=b=max(a,b)
            if st.session_state.get('_last_preset')!=(preset,direction):
                st.session_state['width_cm']=float(a)
                st.session_state['height_cm']=float(b)
                st.session_state['_last_preset']=(preset,direction)
        cw,ch=st.columns(2)
        with cw: w=st.number_input('กว้าง (ซม.)',min_value=1.0,value=300.0,step=10.0,key='width_cm')
        with ch: h=st.number_input('สูง (ซม.)',min_value=1.0,value=150.0,step=10.0,key='height_cm')
        actual='แนวนอน' if w>h else 'แนวตั้ง' if h>w else 'สี่เหลี่ยมจัตุรัส'
        if direction in ['แนวนอน','แนวตั้ง','สี่เหลี่ยมจัตุรัส'] and direction!=actual:
            st.warning(f'ขนาดที่กรอกเป็น{actual} แต่เลือก {direction} โปรดแก้ให้ตรงกัน')
        section_title('5. ข้อความบนป้าย')
        textless=st.checkbox('ไม่ใส่ข้อความ จะเพิ่มเอง')
        wording=st.text_area('ข้อความบนป้าย',label_visibility='collapsed',height=125,disabled=textless,placeholder='พิมพ์ข้อความที่ต้องการให้ปรากฏบนป้าย')
        section_title('6. รายละเอียดเพิ่มเติม')
        opts=st.multiselect('ตัวเลือกพิเศษ',['Ultra-Sharp','เน้นข้อความให้อ่านชัด','พร้อมสำหรับงานพิมพ์','เน้นรูปภาพ','คงโครงสร้างเดิม','ตกแต่งเพิ่มเติมอัตโนมัติ','ไม่ใส่ตาไก่','เพิ่มพื้นที่ว่างสำหรับข้อความ','คงใบหน้าบุคคลตามต้นฉบับ','ลบโลโก้เดิม'],default=['Ultra-Sharp','เน้นข้อความให้อ่านชัด','พร้อมสำหรับงานพิมพ์','ตกแต่งเพิ่มเติมอัตโนมัติ'])
        extra=st.text_area('รายละเอียดเพิ่มเติม (ถ้ามี)',height=83)


with tab_photo:
    st.markdown('### 📸 แต่งภาพบุคคล / ฟื้นฟูภาพ')
    st.caption('เลือกงานแล้วแนบรูปต้นฉบับใน ChatGPT หรือ Gemini เพื่อใช้เป็นภาพอ้างอิง')
    photo_task=st.selectbox('ประเภทงานแต่งภาพ', ['ฟื้นฟูภาพเก่า / เพิ่มความคมชัด','ภาพชุดแต่งงาน (ใช้ใบหน้าอ้างอิง)','ภาพครอบครัว (ใช้ใบหน้าหลายภาพ)','เปลี่ยนพื้นหลัง / สถานที่ทั่วโลก','เปลี่ยนชุดไทย / ชุดสูท / ชุดอื่น ๆ','ลบคนหรือสิ่งของออกจากภาพ','รูปงานบวช / ภาพนาค','แต่งสีผิว รูปร่าง ดวงตา รอยยิ้ม','ภาพติดบัตร / ภาพหน้าตรง','ภาพเหมือนถ่ายในสตูดิโอ'],key='photo_task')
    photo_details=st.text_area('รายละเอียดภาพที่ต้องการ เช่น ชุด สถานที่ จำนวนคน ฉากหลัง',height=110,key='photo_details')
    photo_ratio=st.selectbox('สัดส่วนภาพ',['คงสัดส่วนต้นฉบับ','3:4 แนวตั้ง','4:3 แนวนอน','1:1 สี่เหลี่ยม','9:16 แนวตั้ง','16:9 แนวนอน'],key='photo_ratio')
    photo_real=st.checkbox('รักษาใบหน้าและเอกลักษณ์บุคคลตามภาพต้นฉบับ',value=True,key='photo_real')
    st.markdown("#### 🎨 คลังเอฟเฟกต์แต่งภาพ 100 แบบ")
    photo_preset_category=st.selectbox("หมวดเอฟเฟกต์สำหรับบุคคล",PHOTO_PRESET_GROUPS,key="photo_preset_category")
    photo_preset_map=photo_preset_options(PHOTO_PRESET_GROUPS.index(photo_preset_category),mode="photo")
    photo_preset_choice=st.selectbox("เอฟเฟกต์ที่ต้องการ",["ไม่ใช้เอฟเฟกต์เพิ่มเติม"]+list(photo_preset_map),key="photo_preset_choice")
    photo_selected_preset=photo_preset_map.get(photo_preset_choice)
    st.caption("ใช้รูปต้นฉบับเป็นหลัก • รหัส / เป็นชื่อสไตล์ ไม่ใช่คำสั่งพิเศษของ ChatGPT หรือ Gemini")

    st.caption('ภาพ AI อาจไม่เหมือนต้นฉบับทุกจุด และต้องแนบภาพบุคคลด้วยตนเองในบริการ AI ที่เลือก')
with tab_graphic:
    st.markdown('### ✨ ออกแบบกราฟิก')
    graphic_task=st.selectbox('ประเภทงานกราฟิก',['ออกแบบโลโก้','ออกแบบกรอบ QR Code','ออกแบบป้ายขายของ','ออกแบบตารางเรียน / ตารางกิจกรรม','ออกแบบงานกราฟิกอื่น ๆ'],key='graphic_task')
    graphic_text=st.text_area('ข้อความ / รายการ / ชื่อร้าน / ตารางเรียน',height=130,key='graphic_text')
    graphic_details=st.text_area('รายละเอียด สี รูปแบบ ขนาด และข้อมูลอื่น ๆ',height=95,key='graphic_details')
    st.markdown("#### 🖼️ เอฟเฟกต์ภาพสินค้า ฉากหลัง และสี")
    graphic_preset_category=st.selectbox("หมวดเอฟเฟกต์กราฟิก",PHOTO_PRESET_GROUPS[1:],key="graphic_preset_category")
    graphic_preset_map=photo_preset_options(PHOTO_PRESET_GROUPS.index(graphic_preset_category),mode="graphic")
    graphic_preset_choice=st.selectbox("เอฟเฟกต์ที่ต้องการ",["ไม่ใช้เอฟเฟกต์เพิ่มเติม"]+list(graphic_preset_map),key="graphic_preset_choice")
    graphic_selected_preset=graphic_preset_map.get(graphic_preset_choice)

    if graphic_task=='ออกแบบกรอบ QR Code':
        st.info('เพื่อให้สแกนได้จริง ให้นำ QR Code ที่สร้างจากลิงก์จริงมาใส่ในกรอบที่ออกแบบ ไม่ใช้ QR Code ที่ AI วาดขึ้น')


with tab_print_studio:
    try:
        import importlib
        import print_studio
        importlib.reload(print_studio)
        print_studio.render_print_studio()
    except Exception:
        st.error("มีปัญหาโหลดเครื่องมือสตูดิโอบางส่วน แต่หน้าเว็บและหมวดสร้างคำสั่ง AI ยังใช้ได้ครับ")
        st.link_button("🔍 เปิดเครื่องมือลากเส้นดูภาพก่อน–หลัง", "https://thanasin-ai-design.streamlit.app/?studio=compare")

with tab_extra:
    st.markdown('### 🧰 เครื่องมือพิเศษสำหรับงานออกแบบ')
    st.caption('เลือกงานที่ต้องการ กรอกข้อความ แล้วเลือกหมวดเครื่องมือพิเศษก่อนส่งคำสั่งในข้อ 7')
    special_categories={
        'ตัวหนังสือ / ไดคัท':['ตัวหนังสือ 3D / ไดคัท'],
        'ปรับปรุงรูปถ่าย':['ซ่อมภาพเก่า / ภาพขาด'],
        'เวกเตอร์ / งานผลิต':['เวกเตอร์ / CNC / เลเซอร์','เวกเตอร์ความละเอียดสูง Ultra-Sharp'],
        'ออกแบบสินค้า':['ออกแบบลายเสื้อ','เสื้อพิมพ์ลาย','ออกแบบเมนูอาหาร'],
        'ภาพและสื่อออนไลน์':['ภาพอาลัย / กรอบรูปงานศพ','โพสต์ Facebook / TikTok'],
        'งานนูน / Relief 3D':['แปลงรูปนูน 2.5D / 3D'],
        'คำสั่งสำเร็จรูป':['คำสั่งสำเร็จรูป']
    }
    special_category=st.selectbox('หมวดงาน',list(special_categories),key='special_category')
    special_task=st.selectbox('ฟังก์ชัน',special_categories[special_category],key='special_task')
    relief_mode=''
    relief_view=''
    shirt_style=''
    shirt_view=''
    if special_task=='แปลงรูปนูน 2.5D / 3D':
        relief_mode=st.selectbox('ประเภทงานนูน',['2.5D Bas-Relief','3D Sculpture / Multi-view'],key='relief_mode')
        relief_view=st.selectbox('มุมมอง',['หน้าตรง Orthographic','หน้า + ซ้าย + ขวา','หน้า + ซ้าย + ขวา + หลัง','หลายมุม Orthographic (แยกภาพแต่ละมุม)'],key='relief_view')
    if special_task=='เสื้อพิมพ์ลาย':
        shirt_style=st.selectbox('ชนิดเสื้อ',['เสื้อคอกลม','เสื้อโปโล','เสื้อกีฬา','เสื้อทีม','เสื้อแฟชั่น'],key='shirt_style')
        shirt_view=st.selectbox('ด้านของเสื้อ',['ด้านหน้า','ด้านหลัง','ด้านหน้าและด้านหลัง','รอบตัว'],key='shirt_view')
        special_shirt_print_tech=st.selectbox('เทคนิคงานพิมพ์',['ลายพิมพ์ทั่วไป / ยังไม่กำหนด','DTF (พิมพ์ฟิล์มรีดเสื้อ)','ซับลิเมชัน (Sublimation)','สกรีนสี (Screen Printing)'],key='special_shirt_print_tech')
        special_shirt_placement=st.selectbox('ตำแหน่งลาย',['เต็มตัว / รอบตัว','ครึ่งตัว (บน)','หน้าอกกลาง','หน้าอกซ้าย','หน้าอกขวา','เต็มหน้า','เต็มหลัง','แขนซ้าย','แขนขวา','ตามภาพอ้างอิง'],key='special_shirt_placement')
    special_template=''
    if special_task=='คำสั่งสำเร็จรูป':
        special_template=st.selectbox('เลือกคำสั่งด่วน',[
            'ทำภาพคมชัด คงใบหน้าเดิม','ลบข้อความ คงพื้นหลัง',
            'เปลี่ยนฉากหลัง คงบุคคล','ทำภาพสีสมจริงจากภาพเก่า',
            'ตัวหนังสือ 3D เด่นชัด','ป้ายสำหรับพิมพ์ ไม่ใส่ตาไก่',
            'รูปติดบัตรหน้าตรง','ทำลายเส้นขาวดำสำหรับเวกเตอร์'
        ],key='special_template')
    special_text=st.text_area('ข้อความบนภาพ / ชื่อร้าน / รายละเอียดหลัก (ถ้ามี)',height=105,key='special_text')
    special_details=st.text_area('รายละเอียดเพิ่มเติม เช่น สี ขนาด ชุด ฉาก องค์ประกอบ',height=90,key='special_details')
    special_ratio=st.selectbox('สัดส่วน', ['ตามต้นฉบับ / ตามรายละเอียด','แนวนอน 16:9','แนวตั้ง 3:4','สี่เหลี่ยม 1:1','แนวนอน 2:1'],key='special_ratio')
    st.caption('หากใช้อ้างอิงภาพหรือใบหน้า ให้นำภาพไปแนบใน ChatGPT หรือ Gemini หลังเปิดแชท')


with tab_shirt:
    st.markdown('### 👕 เสื้อพิมพ์ลาย')
    st.caption('ออกแบบลายแนวรูปภาพที่คมเหมือนเวกเตอร์ พร้อมเลือกเทคนิคการพิมพ์และตำแหน่งลาย')
    direct_shirt=st.selectbox('ชนิดเสื้อ',['เสื้อคอกลม','เสื้อโปโล','เสื้อกีฬา','เสื้อทีม','เสื้อแฟชั่น'],key='direct_shirt')
    direct_view=st.selectbox('ด้านที่ต้องการ',['ด้านหน้า','ด้านหลัง','ด้านหน้าและด้านหลัง','รอบตัว'],key='direct_shirt_view')
    shirt_print_tech=st.selectbox('เทคนิคงานพิมพ์',['ลายพิมพ์ทั่วไป / ยังไม่กำหนด','DTF (พิมพ์ฟิล์มรีดเสื้อ)','ซับลิเมชัน (Sublimation)','สกรีนสี (Screen Printing)'],key='direct_shirt_print_tech')
    shirt_placement=st.selectbox('ตำแหน่งลาย',['เต็มตัว / รอบตัว','ครึ่งตัว (บน)','หน้าอกกลาง','หน้าอกซ้าย','หน้าอกขวา','เต็มหน้า','เต็มหลัง','แขนซ้าย','แขนขวา','ตามภาพอ้างอิง'],key='direct_shirt_placement')
    shirt_background=st.selectbox('รูปแบบไฟล์ลาย',['ลายแบนพื้นหลังโปร่งใส (ถ้าระบบรองรับ)','ลายแบนพื้นหลังสีทึบ','ลายพิมพ์เต็มตัวตามแพตเทิร์น'],key='direct_shirt_background')
    shirt_text=st.text_area('ข้อความ / ลวดลายบนเสื้อ',height=110,key='shirt_text')
    shirt_details=st.text_area('รายละเอียดเสื้อ สี ลวดลาย และขนาด',height=110,key='shirt_details')
    st.caption('เลือกหมวดคำสั่ง “เสื้อพิมพ์ลาย” ในส่วนส่งคำสั่ง เพื่อใช้ข้อมูลชุดนี้')

with tab_relief:
    st.markdown('### 🗿 แปลงรูปนูน 2.5D / 3D')
    direct_relief=st.selectbox('รูปแบบงานนูน',['2.5D Bas-Relief','3D Sculpture / Multi-view'],key='direct_relief')
    direct_relief_view=st.selectbox('มุมมอง',['หน้าตรง Orthographic','หน้า + ซ้าย + ขวา','หน้า + ซ้าย + ขวา + หลัง','หลายมุม Orthographic แยกภาพ'],key='direct_relief_view')
    relief_text=st.text_area('สิ่งที่ต้องการทำเป็นรูปนูน',height=110,key='relief_text')
    relief_details=st.text_area('รายละเอียดลวดลาย ความลึก และขนาด',height=90,key='relief_details')
    st.caption('ที่หัวข้อส่งคำสั่ง เลือก “รูปนูน 2.5D / 3D” เพื่อใช้ข้อมูลจากแท็บนี้')

def get_font_guideline(kind, style):
    """เลือกแนวทางจัดฟอนต์อัตโนมัติ ให้หัวเรื่องและรายละเอียดแตกต่างแต่ยังอ่านง่าย"""
    if any(term in kind for term in ('งานบุญ', 'กฐิน', 'วัด')):
        theme='หัวเรื่องฟอนต์ไทยอ่อนช้อยสง่างาม มีกลิ่นอายลายไทยประยุกต์เล็กน้อย; ข้อความรองใช้ฟอนต์สุภาพ; กำหนดการใช้ฟอนต์เรียบชัด'
    elif any(term in kind for term in ('ราชการ', 'โรงเรียน', 'โครงการ', 'หน่วยงาน')):
        theme='หัวเรื่องฟอนต์ไทยทางการเด่นชัด; ชื่อหน่วยงานและเนื้อหาใช้ฟอนต์มาตรฐานสุภาพ อ่านง่าย'
    elif any(term in kind for term in ('ร้านค้า', 'อาหาร', 'บริการ')):
        theme='ชื่อร้านใช้ฟอนต์โดดเด่นมีเอกลักษณ์หรือตัวอักษรมีมิติ; เมนูและโปรโมชั่นใช้ฟอนต์หนาชัด; รายละเอียดติดต่อใช้ฟอนต์เรียบ'
    elif any(term in kind for term in ('งานศพ', 'อาลัย')):
        theme='หัวเรื่องฟอนต์ไทยเรียบหรู สำรวม; ชื่อบุคคลเด่นชัด; รายละเอียดใช้ฟอนต์สุภาพอ่านง่าย'
    elif any(term in kind for term in ('เกษียณ', 'แสดงความยินดี')):
        theme='หัวเรื่องฟอนต์ไทยอบอุ่นนุ่มนวลและสง่างาม; ชื่อบุคคลเด่น; ข้อมูลรองใช้ฟอนต์อ่านง่าย'
    else:
        theme='หัวเรื่องใช้ฟอนต์เด่นเข้ากับประเภทงาน; ข้อความรองและรายละเอียดใช้ฟอนต์อ่านง่าย'
    return (
        'แนวทางฟอนต์ตามงาน ('+style+'): '+theme+
        '; ไม่ใช้ฟอนต์รูปแบบเดียวทั้งป้าย ให้จับคู่ฟอนต์ 2–3 บุคลิกที่เข้ากัน '+
        'แยกหัวเรื่อง ข้อความรอง และรายละเอียดด้วยขนาด น้ำหนัก สี และลวดลายอย่างสมดุล '+
        'หัวเรื่องเพิ่มมิติ เงา หรือเส้นขอบได้ตามสมควร แต่ห้ามลดความอ่านง่าย '+
        'รักษาตัวสะกด ช ซ ด ต ถ ฮ สระ วรรณยุกต์ และช่องไฟให้ถูกต้อง'
    )

font_guideline = get_font_guideline(kind, style)

portrait_restore_guideline = (
    'ฟื้นฟูภาพบุคคลที่แนบให้เป็นภาพสีสมจริงแบบ Hyperrealism โดยยึดใบหน้าเดิมต้นฉบับอย่างเคร่งครัด '
    'รักษาเอกลักษณ์และสัดส่วนใบหน้า ตา จมูก ปาก รูปหน้า และทรงผม ห้ามเปลี่ยนเป็นคนอื่นหรือแต่งโครงหน้าใหม่ '
    'คงท่าทาง เสื้อผ้า และฉากต้นฉบับให้ใกล้เคียงที่สุด พร้อมฟื้นฟูสี แสง รายละเอียดเส้นผม ผิว และเนื้อผ้าอย่างเป็นธรรมชาติ '
    'แต่งหน้าอ่อน ๆ เฉพาะเมื่อเหมาะสมและไม่ขัดกับบุคคลหรือความต้องการเดิม: แก้มพีช ปากนู้ด ผิวพอร์ซเลนแบบสมจริง '
    'โทนภาพเหมือนถ่ายด้วย Canon EOS R5, 85mm f/1.2 ฉากหลังละลายอย่างพอดีเฉพาะเมื่อไม่ทำให้ฉากเดิมสูญหาย '
    'เน้นคุณภาพภาพระดับ 4K เท่าที่ระบบรองรับ; ใช้อัตราส่วน 3:4 เฉพาะเมื่อผู้ใช้ไม่ระบุขนาดหรือสัดส่วนอื่น '
    'ห้ามอ้างว่ารักษาใบหน้าได้ 100% หากภาพต้นฉบับไม่ชัด และห้ามสร้างรายละเอียดใบหน้าที่ไม่สามารถยืนยันได้เป็นข้อเท็จจริง'
)
is_portrait_restore = (work == 'ฟื้นฟูภาพบุคคล / ภาพเก่า')
portrait_instruction = portrait_restore_guideline if is_portrait_restore else ''

# The three tabs share the same output controls, but generate prompts for their own work type.
TASK_GUIDES = {
    "ฟื้นฟูภาพเก่า / เพิ่มความคมชัด": "คืนสีและรายละเอียดที่ยังตรวจสอบได้ ลดรอยขีดข่วนและความพร่า ไม่สร้างหรือเปลี่ยนใบหน้าใหม่",
    "ภาพชุดแต่งงาน (ใช้ใบหน้าอ้างอิง)": "ใช้ใบหน้าจากภาพอ้างอิง สร้างชุดแต่งงานและฉากงานแต่ง โดยรักษาเอกลักษณ์บุคคลเดิม",
    "ภาพครอบครัว (ใช้ใบหน้าหลายภาพ)": "นำบุคคลจากภาพอ้างอิงแต่ละใบมารวมเป็นภาพครอบครัว จัดตำแหน่งและแสงให้สอดคล้อง ห้ามสลับใบหน้า",
    "เปลี่ยนพื้นหลัง / สถานที่ทั่วโลก": "เปลี่ยนเฉพาะฉากหลังเป็นสถานที่ที่ระบุในรายละเอียด ให้แสงและมุมกล้องสมจริง",
    "เปลี่ยนชุดไทย / ชุดสูท / ชุดอื่น ๆ": "เปลี่ยนชุดตามที่ระบุ เช่น ชุดไทย ชุดสูท หรือชุดอื่น แต่รักษาใบหน้าและบุคลิกเดิม",
    "ลบคนหรือสิ่งของออกจากภาพ": "ลบเฉพาะบุคคลหรือวัตถุที่ระบุ เติมพื้นหลังอย่างแนบเนียน โดยคงบุคคลหลักและส่วนอื่น",
    "รูปงานบวช / ภาพนาค": "สร้างภาพที่ระลึกงานบวชจากภาพบุคคลอ้างอิง แต่งชุดและฉากตามที่กำหนด โดยรักษาใบหน้าเดิม",
    "แต่งสีผิว รูปร่าง ดวงตา รอยยิ้ม": "ปรับเฉพาะจุดที่ผู้ใช้ร้องขออย่างเป็นธรรมชาติ ไม่เปลี่ยนเอกลักษณ์ใบหน้าหรือสัดส่วนจนผิดคน",
    "ภาพติดบัตร / ภาพหน้าตรง": "ปรับภาพหน้าตรง แสงสม่ำเสมอ พื้นหลังและชุดตามที่กำหนด รักษาเอกลักษณ์เดิม; ตรวจข้อกำหนดรูปสำหรับเอกสารราชการจริง",
    "ภาพเหมือนถ่ายในสตูดิโอ": "จัดแสงฉากและองค์ประกอบแบบสตูดิโอ พร้อมรายละเอียดผิวและเส้นผมสมจริง โดยรักษาใบหน้าเดิม",
    "ออกแบบโลโก้": "สร้างแนวคิดตราสัญลักษณ์เรียบชัด จดจำง่าย ตรงชื่อธุรกิจ เหมาะต่อการต่อยอดเป็นเวกเตอร์",
    "ออกแบบกรอบ QR Code": "ออกแบบกรอบ พื้นหลัง และข้อความรอบพื้นที่ QR Code โดยเว้นช่องกลางให้แทรก QR Code จริง ห้ามสร้าง QR Code ปลอมด้วยภาพ AI",
    "ออกแบบป้ายขายของ": "ออกแบบป้ายขายของเน้นชื่อสินค้า ราคา จุดขายและข้อมูลติดต่อ อ่านง่ายสีตัดพื้น",
    "ออกแบบตารางเรียน / ตารางกิจกรรม": "ออกแบบตารางอ่านง่าย ช่องวันเวลาเป็นระเบียบ ตรวจความครบถ้วนและตัวสะกด; หากไม่มีข้อมูลให้เว้นช่องสำหรับกรอก",
    "ออกแบบงานกราฟิกอื่น ๆ": "ออกแบบกราฟิกตามรายละเอียดที่ระบุ รักษาตัวสะกดและสัดส่วนที่ต้องการ",
}
SPECIAL_GUIDES={
    'ตัวหนังสือ 3D / ไดคัท':'ออกแบบตัวอักษรไทยตกแต่ง 3 มิติหรือไดคัท แยกจากพื้นหลัง ขอบคม สีและเงามีมิติ จัดสระวรรณยุกต์ไม่ทับกัน รักษาการสะกดทุกตัว',
    'ซ่อมภาพเก่า / ภาพขาด':'ซ่อมรอยฉีก จุดรบกวน คราบ ฝุ่น และความซีด ฟื้นฟูสีและรายละเอียดจากต้นฉบับ โดยรักษาใบหน้าจริงและฉาก ไม่สร้างรายละเอียดที่ยืนยันไม่ได้',
    'เวกเตอร์ / CNC / เลเซอร์':'แปลงภาพอ้างอิงเป็นลายเส้นสะอาด ขอบชัด เส้นต่อเนื่อง พื้นขาวเส้นดำหรือกำหนดสีตามรายละเอียด ลดจุดรบกวน เหมาะเป็นต้นแบบสำหรับนำไปทำเวกเตอร์ CNC หรือเลเซอร์ ตรวจไฟล์เวกเตอร์จริงก่อนผลิต',
    'เวกเตอร์ความละเอียดสูง Ultra-Sharp': "สร้างภาพเป็นกราฟิกเวกเตอร์ความละเอียดสูง (High-Resolution Vector Graphic) ที่คมชัดสูงสุด (Ultra-Sharp) ในทุกองค์ประกอบ: ได้แก่ ลายเส้นทั้งหมด (เส้นหลักและเส้นย่อย), สีที่แม่นยำ (Color Accuracy), รูปแบบข้อความ/ฟอนต์ (Font Rendering) และรายละเอียดปลีกย่อยทั้งหมดของภาพ (Fine Details). การสร้างจะต้องคงไว้ซึ่งโครงสร้างเดิม อัตราส่วน และรูปแบบการจัดวางที่สมบูรณ์แบบโดยไม่มีการผิดเพี้ยนแม้แต่น้อย. โดยเฉพาะอย่างยิ่ง, ลายเส้นย่อยๆ จะต้องได้รับการเก็บรายละเอียดและสร้างขึ้นใหม่ให้มีความพลิ้วไหว, คมกริบ และแม่นยำในระดับ Pixel-Perfect (หรือเทียบเท่า Vector Path Accuracy) เพื่อให้ได้ผลลัพธ์เป็นภาพที่สะอาดตา ชัดเจน และพร้อมสำหรับการนำไปใช้งานในสื่อสิ่งพิมพ์หรือดิจิทัลที่หลากหลายโดยไม่สูญเสียคุณภาพ (Scalability without Loss of Quality).",
    'ออกแบบลายเสื้อ':'ออกแบบลายเสื้อหรือเสื้อกีฬา จัดลวดลาย สี คอปก แขนเสื้อ และตัวเสื้ออย่างสมดุล สามารถแสดงหน้าหลังตามคำสั่ง และรักษาโลโก้ข้อความตามต้นฉบับ',
    'ออกแบบเมนูอาหาร':'จัดเมนูอาหารพร้อมภาพประกอบน่ารับประทาน ชื่ออาหารและราคาตรงตามที่ให้ อ่านง่าย ภาพอาหารเหมาะกับรายการ ไม่แต่งข้อความเกินจริง',
    'ภาพอาลัย / กรอบรูปงานศพ':'ออกแบบภาพอาลัยอย่างสุภาพ ดอกไม้และพื้นหลังพอเหมาะ รักษาใบหน้าเดิมของบุคคลอย่างเคร่งครัด และสะกดชื่อ วันเดือนปี สิริอายุให้ตรงต้นฉบับ',
    'โพสต์ Facebook / TikTok':'ออกแบบสื่อโปรโมทสำหรับ Facebook หรือ TikTok พาดหัวเด่น อ่านง่ายบนมือถือ เว้นระยะขอบไม่ตัดข้อความ และใช้ขนาดภาพตามที่กำหนด',
    'เสื้อพิมพ์ลาย':'ออกแบบลายพิมพ์ลงเสื้อจริง สีสด คมชัด รายละเอียดเหมาะกับชนิดผ้าและเทคนิคการพิมพ์ สะกดชื่อทีมและโลโก้ตรงต้นฉบับ แสดงแบบเสื้อด้านที่เลือก',
    'แปลงรูปนูน 2.5D / 3D':'แปลงภาพอ้างอิงเป็นงานประติมากรรมนูนแบบ 2.5D หรือ 3D หลายมุม โครงสร้างสะอาด แยกชั้นความลึก คมชัดเหมาะใช้เป็นต้นแบบ CNC และงานแกะสลัก',
    'คำสั่งสำเร็จรูป':'สร้างงานจากคำสั่งด่วนตามตัวเลือกที่ระบุ โดยรักษาภาพอ้างอิง ข้อความ และข้อกำหนดอย่างเคร่งครัด'
}
PRESET_GUIDES={
    'ทำภาพคมชัด คงใบหน้าเดิม':'เพิ่มความละเอียดและฟื้นฟูภาพโดยไม่เปลี่ยนเอกลักษณ์ใบหน้า ตา จมูก ปาก ทรงผม',
    'ลบข้อความ คงพื้นหลัง':'ลบตัวหนังสือทั้งหมดและเติมบริเวณเดิมให้เนียน คงภาพ สี และองค์ประกอบอื่น',
    'เปลี่ยนฉากหลัง คงบุคคล':'เปลี่ยนเฉพาะฉากหลังเป็นสถานที่ที่ระบุ คงหน้าตาและท่าทางบุคคลหลัก',
    'ทำภาพสีสมจริงจากภาพเก่า':'คืนสีสมจริงตามหลักฐานจากภาพเดิม โดยไม่แต่งโครงหน้าหรือเปลี่ยนเอกลักษณ์',
    'ตัวหนังสือ 3D เด่นชัด':'ทำตัวหนังสือสามมิติ มีเงาและขอบชัด อ่านง่าย เหมาะกับการไดคัท',
    'ป้ายสำหรับพิมพ์ ไม่ใส่ตาไก่':'จัดงานป้ายตามขนาดที่ระบุ คมชัดสำหรับพิมพ์ ไม่มีตาไก่ ไม่มีภาพจำลองติดตั้ง',
    'รูปติดบัตรหน้าตรง':'รูปหน้าตรง พื้นหลังเรียบ ชุดสุภาพ แสงธรรมชาติ โดยคงใบหน้าจริง ตรวจข้อกำหนดของหน่วยงานก่อนใช้',
    'ทำลายเส้นขาวดำสำหรับเวกเตอร์':'สร้างต้นแบบลายเส้นขาวดำเส้นคม ต่อกันครบ พร้อมนำไปทำเวกเตอร์จริง'
}
SHIRT_PRINT_GUIDE = (
    "ออกแบบลายเสื้อแนวรูปภาพ (high-resolution raster graphic) ที่เส้นคมเหมือนเวกเตอร์ "
    "Ultra-Sharp, Pixel-Perfect, Color Accuracy, Font Rendering และ Vector-like Sharpness; "
    "คงโครงสร้าง อัตราส่วน ตำแหน่ง ข้อความ โลโก้ และลายเส้นหลัก/ย่อยจากต้นฉบับ "
    "เก็บเส้นโค้งเรียบเนียน คมชัด ไม่มีรอยหยักหรือความเบลอ จัดพื้นที่ลายตามตำแหน่งที่เลือก "
    "จัดแสดงภาพลายแบนแยกจากภาพจำลองเสื้อ คงความชัดตามความละเอียดที่ระบบรองรับ "
    "งานที่ได้เป็นภาพ Raster คมเหมือนเวกเตอร์ ไม่ใช่ไฟล์ SVG/AI/EPS ที่ขยายได้โดยไม่มีการสูญเสียจริง"
)
SHIRT_PRINT_TECH_GUIDES = {
    "DTF (พิมพ์ฟิล์มรีดเสื้อ)": "ทำลายแบนแยกจากเสื้อ เน้นขอบคม เก็บรูปร่างชัด เหมาะกับการเตรียมพื้นหลังโปร่งใสและแผ่นฟิล์ม DTF",
    "ซับลิเมชัน (Sublimation)": "เตรียมลายสีสดต่อเนื่องสำหรับงานพิมพ์ซับลิเมชัน คำนึงถึงรอยต่อและบริเวณตัดเย็บ",
    "สกรีนสี (Screen Printing)": "แยกมวลสีให้ชัด ลดลายเส้นเล็กเกินจำเป็น เพื่อใช้เตรียมแยกสีสกรีน",
    "ลายพิมพ์ทั่วไป / ยังไม่กำหนด": "ออกแบบลายที่นำไปปรับให้เหมาะกับเทคนิคการพิมพ์ได้ภายหลัง"
}

def build_special_prompt():
    pieces=[
        'สร้างคำสั่งออกแบบ / แก้ไขภาพจากภาพที่ผู้ใช้แนบ (หากมี)',
        f'หมวดงาน: {special_category}',
        f'ประเภทงาน: {special_task}',
        f'สัดส่วนภาพ: {special_ratio}',
        f'ข้อความหลัก: {special_text or "ไม่มีข้อความเพิ่มเติม"}',
        f'รายละเอียด: {special_details or "ออกแบบให้เหมาะกับประเภทงาน"}',
        SPECIAL_GUIDES[special_task]
    ]
    if special_task=='เสื้อพิมพ์ลาย':
        pieces.extend([
            f'ชนิดเสื้อ: {shirt_style}',f'มุมแสดงแบบ: {shirt_view}',
            f'เทคนิคงานพิมพ์: {special_shirt_print_tech}',
            f'ตำแหน่งลาย: {special_shirt_placement}',
            SHIRT_PRINT_TECH_GUIDES[special_shirt_print_tech],
            SHIRT_PRINT_GUIDE,
            'ออกแบบแพตเทิร์นลายเสื้อพิมพ์ลายจริง ทั้งภาพต้นแบบลายแบนและภาพจำลองการสวมใส่ตามมุมที่เลือก โดยคงตัวหนังสือ โลโก้ และตำแหน่งให้ตรงตามที่ระบุ'
        ])
    if special_task=='แปลงรูปนูน 2.5D / 3D':
        pieces.extend([
            f'ชนิดงานนูน: {relief_mode}',f'มุมที่ต้องการ: {relief_view}',
            'Create a highly detailed Thai bas-relief sculpture in ultra-high resolution 16K, subject based on the attached reference. '
            'Smooth polished white ivory plaster or creamy white stone, flawless matte surface, no grain, cracks, scratches or pores. '
            'Deep clean relief with crisp sharp edges, separated depth layers, large ornate Thai Kanok motifs when appropriate to the source, '
            'balanced symmetry when the reference is symmetrical, bold CNC-friendly contours and reduced tiny noisy details. '
            'Strong relief visibility, uniform grayscale depth-map-inspired shading, solid pure black (#000000) background, '
            'no dramatic side lighting, no perspective distortion. Clearly defined flowing contours and anatomical transitions where relevant. '
            'Museum-quality, ultra-clean and detailed, depth-optimized appearance suitable as an image reference for SculptOK or CNC relief extraction. '
            'For 2.5D produce one orthographic front elevation with a consistent shallow relief depth; '
            'for 3D multi-view produce front, left, right and back only as requested, all showing the same object with consistent geometry and aligned scale, '
            'each orthographic view clearly separated, without hallucinated decorative details. '
            'Aim for ultra-sharp 16K aesthetics within the image generator resolution limits. '
            'This is an image / prompt concept, not a manufactured 3D mesh, watertight STL, or verified CNC depth map.'
        ])
    if special_template:
        pieces.extend([f'คำสั่งด่วน: {special_template}',PRESET_GUIDES[special_template]])
    pieces.append('สร้างผลลัพธ์ที่คมชัดตามความสามารถของระบบ ตรวจความถูกต้องของข้อความ และอย่าเปลี่ยนใบหน้าเดิมหากมีบุคคลอ้างอิง')
    return '\n'.join(pieces)

def build_photo_prompt():
    parts=[
        'แก้ไขหรือสร้างภาพบุคคลจากรูปอ้างอิงตามรายละเอียดนี้',
        f'ประเภทงาน: {photo_task}',
        f'สัดส่วนภาพ: {photo_ratio}',
        f'รายละเอียด: {photo_details or "ใช้ภาพที่แนบเป็นต้นฉบับ"}',
        TASK_GUIDES[photo_task],
        'แสง สี เส้นผม ผิวและเสื้อผ้าสมจริง รายละเอียดคมชัดระดับสูงตามที่ระบบรองรับ'
    ]
    if photo_real:
        parts.append('รักษาอัตลักษณ์ของบุคคลในภาพอ้างอิง โดยเฉพาะดวงตา จมูก ปาก โครงหน้า และทรงผม ไม่เปลี่ยนเป็นคนอื่น')
    if photo_task=='ฟื้นฟูภาพเก่า / เพิ่มความคมชัด':
        parts.append(portrait_restore_guideline)
    return '\n'.join(parts)
def build_graphic_prompt():
    return '\n'.join([
        'ออกแบบงานกราฟิกตามข้อมูลต่อไปนี้',
        f'ประเภทงาน: {graphic_task}',
        f'ข้อความที่ต้องใส่: {graphic_text or "ไม่มีข้อความระบุ"}',
        f'รายละเอียด: {graphic_details or "ออกแบบให้เหมาะกับงาน"}',
        TASK_GUIDES[graphic_task],
        'จัดองค์ประกอบให้สวยงาม คมชัด อ่านตัวอักษรภาษาไทยง่าย และรักษาข้อความตามต้นฉบับ'
    ])
sign_prompt='\n'.join([
    'เริ่มออกแบบป้ายตามรายละเอียดนี้',
    f'ประเภทงาน: {work}',
    f'ประเภทป้าย: {kind}',
    f'ขนาด: {w:g} × {h:g} ซม. ({actual})',
    f'ทิศทางที่เลือก: {direction}',
    f'สไตล์: {style}',
    f'ข้อความบนป้าย: {"ไม่มีข้อความ จะเพิ่มเอง" if textless else (wording or "ยังไม่ได้ระบุ")}',
    f'ตัวเลือกเพิ่มเติม: {", ".join(opts) if opts else "ไม่มี"}',
    f'รายละเอียดเพิ่มเติม: {extra or "ไม่มี"}',
    'เลือกโทนสีและจัดองค์ประกอบให้เหมาะกับงาน เน้นข้อความภาษาไทยขนาดใหญ่และอ่านง่าย',
    'รักษาข้อความ ชื่อ วันที่ ตัวเลข และเบอร์โทรให้ตรงต้นฉบับ ตรวจสระ วรรณยุกต์ และพยัญชนะ ช ซ ด ต ถ ฮ',
    'หากมีภาพตัวอย่างให้คงสัดส่วนและรูปแบบเดิม เส้นคมชัด รายละเอียดครบ พร้อมงานพิมพ์',
    font_guideline,
    portrait_instruction,
    'เน้นภาพ Ultra-Sharp คุณภาพสูงสุดที่ระบบรองรับ และหากเลือกไม่ใส่ข้อความ ห้ามสร้างตัวอักษร'
])
RELIEF_MASTER_PROMPT = '''Create ................a highly detailed Thai bas-relief sculpture in ultra-high resolution 16K.

Material & Surface

Smooth polished white ivory plaster.
Creamy white stone with a soft warm ivory tone.
Perfectly smooth matte surface.
No rough texture, no grain, no cracks, no scratches.
Clean sculptural finish.
Deep relief carving with crisp sharp edges.
Strong depth separation for CNC and 3D relief extraction.
High-quality museum-grade sculpture.

Lighting

Orthographic front view.
Flat frontal lighting.
No dramatic side lighting.
No perspective distortion.
Uniform grayscale depth map style.
Strong relief visibility.
Pure solid black background (#000000).
High contrast between sculpture and background.

Sculpture Style

Thai traditional ornamental sculpture.
Elegant symmetrical composition.
Deep carved Thai Kanok patterns.
Large clean ornaments.
Reduced tiny noisy details.
Bold relief optimized for carving.
Every ornament clearly separated.
Perfect symmetry.

Body Surface

Smooth polished anatomy.
Clearly defined muscles.
Soft realistic anatomical transitions.
Clean flowing contours.
Crisp edges.
No pores.
No skin texture.
No imperfections.

Overall Quality

Ultra sharp.
Maximum detail.
CNC relief optimized.
SculptOK optimized.
Depth optimized.
High contrast.
Museum-quality sculpture.
Print-ready.
Ultra clean geometry.
16K.'''

def build_direct_prompt(mode):
    if mode=='เสื้อพิมพ์ลาย':
        return '\n'.join([
            'ประเภทงาน: เสื้อพิมพ์ลาย',
            f'ชนิดเสื้อ: {direct_shirt}',
            f'ด้านที่ต้องการ: {direct_view}',
            f'เทคนิคงานพิมพ์: {shirt_print_tech}',
            f'ตำแหน่งลาย: {shirt_placement}',
            f'รูปแบบไฟล์ลาย: {shirt_background}',
            f'ลวดลาย/ข้อความ: {shirt_text or "ใช้รูปภาพอ้างอิงที่แนบ"}',
            f'รายละเอียด: {shirt_details or "ออกแบบให้เหมาะกับงาน"}',
            SPECIAL_GUIDES['เสื้อพิมพ์ลาย'],
            SHIRT_PRINT_TECH_GUIDES[shirt_print_tech],
            SHIRT_PRINT_GUIDE,
            'ขอทั้งลายพิมพ์แบนและภาพจำลองเสื้อ โดยคงข้อความและสัดส่วนต้นฉบับ พร้อมเป็นแนวทางผลิตจริง'
        ])
    pieces=[
        'ประเภทงาน: แปลงรูปนูน 2.5D / 3D',
        f'สิ่งที่ต้องการสร้าง: {relief_text or "ใช้ภาพอ้างอิงที่แนบ"}',
        f'รายละเอียดเพิ่มเติม: {relief_details or "รักษารูปทรงต้นฉบับ"}',
        f'ชนิดงานนูน: {direct_relief}',
        f'มุมมอง: {direct_relief_view}',
        RELIEF_MASTER_PROMPT,
        'ใช้เนื้อหาของภาพอ้างอิงเป็นต้นแบบหลัก ถ้าไม่มีลายไทยในต้นฉบับอย่าเติมลายไทยโดยพลการ '
        'หากเลือก 2.5D ให้ทำภาพหน้าตรง Orthographic; หากเลือก 3D หลายมุม ให้แสดงมุมตามที่เลือก '
        'คงรูปทรง รายละเอียด และสัดส่วนของวัตถุให้สอดคล้องกันทุกมุม '
        'คำว่า 16K คือเป้าหมายคุณภาพภาพตามข้อจำกัดระบบ ผลลัพธ์เป็นภาพต้นแบบ ไม่ใช่ไฟล์ STL หรือไฟล์ CNC พร้อมกัดจริง'
    ]
    return '\n'.join(pieces)

# Use a visible selection to control which tab's prompt is sent; Streamlit tabs do not expose active tab to Python.
st.markdown('#### เลือกหมวดคำสั่งที่จะส่ง')
selected_prompt_type=st.radio('เลือกคำสั่งที่ต้องการใช้งาน',['ออกแบบป้าย','แต่งภาพบุคคล','ออกแบบกราฟิก','เสื้อพิมพ์ลาย','รูปนูน 2.5D / 3D','เครื่องมือพิเศษ'],horizontal=True,label_visibility='collapsed',key='selected_prompt_type')
# ข้อกำหนดฟอนต์และขอบข้อความใช้ร่วมกันทุกหมวดของระบบสร้างคำสั่ง
with st.expander('🔤 ฟอนต์และขอบตัวอักษร — ใช้กับทุกหมวดที่มีข้อความ', expanded=False):
    font_style_global=st.selectbox('ลักษณะฟอนต์',[
        'ตามประเภทงานอัตโนมัติ','ฟอนต์ไทยทางการมีหัว','ฟอนต์อ้วนอ่านไกล',
        'ฟอนต์ไทยลายประดับ','ฟอนต์โมเดิร์น','รักษาฟอนต์จากภาพต้นฉบับ'
    ],key='global_font_style')
    font_outline_global=st.selectbox('ความหนาขอบตัวอักษร',[
        'ตามความเหมาะสม','ไม่มีขอบ','ขอบบาง','ขอบปานกลาง','ขอบหนา'
    ],key='global_font_outline')
    vector_font_enabled=st.checkbox('✅ ฟอนต์คมเหมือนเวกเตอร์ (Vector-Sharp Typography)',value=True,key='vector_font_enabled')
    st.caption('ขอบต้องเดินตามเส้นโค้งจริงของตัวอักษรแต่ละฟอนต์ ไม่วาดขอบเป็นเหลี่ยมหรือบิดรูปทรง')

prompt=sign_prompt if selected_prompt_type=='ออกแบบป้าย' else build_photo_prompt() if selected_prompt_type=='แต่งภาพบุคคล' else build_graphic_prompt() if selected_prompt_type=='ออกแบบกราฟิก' else build_direct_prompt(selected_prompt_type) if selected_prompt_type in ('เสื้อพิมพ์ลาย','รูปนูน 2.5D / 3D') else build_special_prompt()
font_edge_rule=(
    'ฟอนต์และขอบตัวอักษร: '+font_style_global+'; '+font_outline_global+
    '; ให้เส้นขอบโค้งตามแนวเส้นอักษรจริงทุกตัวอย่างสม่ำเสมอ (true glyph contour / smooth stroke), '
    'ไม่ยืด ไม่เบี้ยว ไม่ตัดมุม ไม่บิดรูปร่างฟอนต์หรือสระวรรณยุกต์ '
    'รักษาระยะขอบที่สมดุลทั้งเส้นตรงและส่วนโค้ง อ่านชัดระดับงานพิมพ์'
)
prompt=prompt+'\n'+font_edge_rule
# Append selected preset only for its corresponding image mode.
if selected_prompt_type == 'แต่งภาพบุคคล' and photo_selected_preset is not None:
    prompt += '\n\n' + preset_instruction(photo_selected_preset, keep_identity=photo_real)
elif selected_prompt_type == 'ออกแบบกราฟิก' and graphic_selected_preset is not None:
    prompt += '\n\n' + preset_instruction(graphic_selected_preset, keep_identity=True)

if vector_font_enabled:
    vector_font_rule=(
        'คุณภาพตัวอักษรระดับเวกเตอร์ (Vector-Sharp Typography / Vector Path Accuracy): '
        'ออกแบบตัวอักษรไทยให้มีขอบคมสะอาดเรียบเนียนเหมือนเส้นเวกเตอร์ '
        'เส้นตรงตรงจริง เส้นโค้งต่อเนื่อง ไม่แตก ไม่เป็นหยัก ไม่เบลอ ไม่เป็นขอบพิกเซล '
        'ให้เส้นขอบ สีทึบ เงา และมิติเดินตามรูปทรง glyph จริงอย่างสม่ำเสมอ '
        'ห้ามยืดหรือบิดฟอนต์ ห้ามให้ขอบทับสระ วรรณยุกต์ หรือช่องว่างภายในตัวอักษร '
        'รักษาคำสะกดภาษาไทย ช ซ ด ต ถ ฮ และระยะห่างทุกตัวให้อ่านชัดเมื่อขยายเป็นป้ายขนาดใหญ่ '
        'ขอภาพ Raster ที่คมชัดที่สุดเท่าที่ระบบรองรับ ไม่อ้างว่าเป็นไฟล์เวกเตอร์แท้ เช่น SVG/AI/EPS'
    )
    prompt += '\n' + vector_font_rule
# Include the PNG request in every generated prompt, regardless of category.
PNG_EXPORT_REQUEST = "ช่วยแปลงภาพล่าสุดที่สร้างเป็นไฟล์ PNG จริง (.png) โดยรักษาขนาดพิกเซลและคุณภาพเดิม แล้วแนบลิงก์ดาวน์โหลด PNG ให้ด้วย"
prompt += "\n\n" + PNG_EXPORT_REQUEST



st.link_button("🖼️ แปลงภาพล่าสุดเป็น PNG จริง • ไม่ลดขนาดพิกเซล", "https://thanasin-ai-design.streamlit.app/?studio=png", use_container_width=True)
st.caption("บันทึกภาพจาก ChatGPT/Gemini แล้วอัปโหลดเพื่อแปลงเป็นไฟล์ .png สำหรับดาวน์โหลด")

section_title('7. ส่งคำสั่งไปสร้างภาพ')
st.caption('คำสั่งของคุณอยู่ในช่องด้านล่าง สามารถคลิกแล้วกด Ctrl+A และ Ctrl+C เพื่อคัดลอกได้ทันที')
st.text_area('คำสั่งพร้อมใช้ (คัดลอกได้)',value=prompt,height=260,key=f'prompt_display_{hash(prompt)}')
st.markdown("**📥 ข้อความขอไฟล์ PNG ที่เพิ่มใต้ทุกพรอมต์:**")
st.code(PNG_EXPORT_REQUEST, language=None)
st.caption("ข้อความนี้รวมอยู่ในคำสั่งที่คัดลอกหรือส่งไป ChatGPT / Gemini / Meta AI ทุกหมวดแล้ว ทั้งนี้การแนบ PNG ขึ้นอยู่กับความสามารถของ AI ปลายทาง")

# Additional mobile-friendly copy button; original buttons remain unchanged.
safe_mobile_prompt=html.escape(prompt,quote=True)
components.html(f'''
<button id="mobile_copy" style="width:100%;padding:11px;border-radius:9px;border:1px solid #1965cf;background:#176ce7;color:white;font-weight:800;font-size:15px;cursor:pointer">📋 คัดลอกคำสั่ง (มือถือ)</button>
<div id="mobile_status" role="status" style="font:12px Arial;margin-top:6px;color:#234"></div>
<textarea id="mobile_source" style="position:absolute;left:-9999px">{safe_mobile_prompt}</textarea>
<script>
document.getElementById('mobile_copy').onclick=async()=>{{
 const el=document.getElementById('mobile_source'); let copied=false;
 try{{await navigator.clipboard.writeText(el.value);copied=true}}catch(e){{}}
 if(!copied){{try{{el.style.left='0px';el.select();el.setSelectionRange(0,el.value.length);copied=document.execCommand('copy');el.style.left='-9999px'}}catch(e){{}}}}
 document.getElementById('mobile_status').innerText=copied?'✅ คัดลอกแล้ว นำไปวางใน ChatGPT หรือ Gemini ได้เลย':'คัดลอกอัตโนมัติไม่สำเร็จ กรุณาคัดลอกข้อความจากช่องด้านบน';
}};
</script>
''',height=78)

col_gpt,col_gemini=st.columns(2)
with col_gpt:
    gpt_url='https://chatgpt.com/?q='+quote(prompt,safe='')
    if len(gpt_url)<=25000:
        st.link_button('🚀 ส่งคำสั่งไป ChatGPT',gpt_url,use_container_width=True)
        st.caption('เปิด ChatGPT พร้อมใส่ข้อความในช่องแชท (ขึ้นอยู่กับการรองรับของ ChatGPT)')
    else:
        st.warning('ข้อความยาวเกินกว่าจะส่งผ่านลิงก์อย่างปลอดภัย')
        st.link_button('🚀 เปิด ChatGPT', 'https://chatgpt.com/', use_container_width=True)
        st.caption('คัดลอกข้อความในช่องด้านบน (Ctrl+A → Ctrl+C) แล้ววางใน ChatGPT (Ctrl+V)')
with col_gemini:
    safe_prompt=html.escape(prompt,quote=True)
    components.html(f'''
    <button id="gemini" style="width:100%;padding:11px;border-radius:9px;border:1px solid #e87b2d;background:#f47721;color:white;font-weight:bold;cursor:pointer">✨ คัดลอกคำสั่ง + เปิด Gemini</button>
    <div id="status" role="status" style="font:12px Arial;margin-top:7px;color:#555"></div>
    <textarea id="source" style="position:absolute;left:-9999px">{safe_prompt}</textarea>
    <script>
    document.getElementById('gemini').onclick=async()=>{{
       const tab=window.open('https://gemini.google.com/app','_blank');
       let copied=false;
       const text=document.getElementById('source').value;
       try{{await navigator.clipboard.writeText(text);copied=true}}catch(e){{}}
       if(!copied){{try{{const el=document.getElementById('source');el.style.left='0px';el.select();copied=document.execCommand('copy');el.style.left='-9999px'}}catch(e){{}}}}
       document.getElementById('status').innerText=copied?'✅ คัดลอกแล้ว เปิด Gemini แล้วกด Ctrl+V เพื่อวางข้อความ':'คัดลอกไม่สำเร็จ กรุณาคัดลอกจากช่องคำสั่งด้านบน';
       if(!tab)document.getElementById('status').innerText+=' | หากไม่เปิดแท็บ ให้ใช้ลิงก์สำรองด้านล่าง';
    }};
    </script>
    ''',height=80)
    st.link_button('เปิด Gemini (ลิงก์สำรอง)','https://gemini.google.com/app',use_container_width=True)

# Meta AI clipboard button is rendered in the main page (not in an iframe).
# This avoids the iframe clipboard-write permissions restrictions on many phones.
st.markdown('##### ส่งคำสั่งไป Meta AI')
safe_meta_prompt=html.escape(prompt,quote=True)
st.html(f'''
<div id="thanasin-meta-copy-panel">
  <button type="button" id="thanasin-meta-copy-button"
    style="width:100%;padding:12px;border-radius:9px;border:1px solid #1760c7;background:#2256ae;color:#fff;font-size:15px;font-weight:800;cursor:pointer">
    📋 คัดลอกคำสั่งสำหรับ Meta AI
  </button>
  <div id="thanasin-meta-copy-status" role="status" aria-live="polite"
    style="font:13px Arial,sans-serif;margin-top:8px;color:#344054">
    กดคัดลอกก่อน แล้วจึงกดเปิด Meta AI ด้านล่าง
  </div>
  <textarea id="thanasin-meta-copy-source"
    style="position:absolute;width:1px;height:1px;left:-10000px;opacity:0"
    aria-hidden="true" tabindex="-1">{safe_meta_prompt}</textarea>
</div>
<script>
(() => {{
  const root=document.getElementById('thanasin-meta-copy-panel');
  if(!root) return;
  const btn=root.querySelector('#thanasin-meta-copy-button');
  const status=root.querySelector('#thanasin-meta-copy-status');
  const source=root.querySelector('#thanasin-meta-copy-source');
  if(!btn || !status || !source) return;
  btn.onclick=async()=>{{
    const txt=source.value;
    let copied=false;
    try {{
      if(navigator.clipboard && window.isSecureContext){{
        await navigator.clipboard.writeText(txt);
        copied=true;
      }}
    }} catch(err){{}}
    if(!copied){{
      const temp=document.createElement('textarea');
      temp.value=txt;
      temp.setAttribute('readonly','');
      temp.style.position='fixed';
      temp.style.top='0';
      temp.style.left='0';
      temp.style.opacity='0';
      document.body.appendChild(temp);
      temp.focus();
      temp.select();
      temp.setSelectionRange(0,temp.value.length);
      try{{copied=document.execCommand('copy')}}catch(err){{}}
      temp.remove();
    }}
    if(copied){{
      status.textContent='✅ คัดลอกคำสั่งสำเร็จ! กดเปิด Meta AI แล้ววางข้อความได้เลย';
      status.style.color='#16763f';
      btn.textContent='✅ คัดลอกคำสั่งแล้ว';
    }} else {{
      status.textContent='⚠️ เบราว์เซอร์ไม่อนุญาตให้คัดลอกอัตโนมัติ กรุณาคัดลอกจากช่องคำสั่งด้านบน';
      status.style.color='#b45309';
    }}
  }};
}})();
</script>
''',unsafe_allow_javascript=True)
st.link_button('🌐 เปิด Meta AI','https://www.meta.ai/',use_container_width=True)
st.caption('มือถือ: กดคัดลอกให้ขึ้นเครื่องหมาย ✅ ก่อน → เปิด Meta AI → แตะค้างที่ช่องแชทแล้วเลือก วาง')

st.info('วิธีใช้: **ChatGPT** กดส่งคำสั่งโดยตรง (ถ้าเบราว์เซอร์รองรับ) แล้วกดส่งในแชท • **Gemini** กดคัดลอก+เปิด → Ctrl+V → กดส่ง')
st.caption('เว็บไซต์นี้สร้างคำสั่งเท่านั้น ไม่ส่งไฟล์เข้าห้องแชทอัตโนมัติ และไม่ใช้ OpenAI API')


st.markdown("""<div class="th-foot"><span>✦ งานออกแบบระดับมืออาชีพ</span><span>✓ รองรับงานหลายประเภท</span><span>🚚 จัดส่งทั่วไทย</span><span>☎ 091-367-5929</span></div>""",unsafe_allow_html=True)
