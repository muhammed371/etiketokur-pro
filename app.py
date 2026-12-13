import streamlit as st
from google import genai
from google.genai import types
from PIL import Image, ImageOps
from prompts import SYSTEM_INSTRUCTION

# ─────────────────────────────────────────────
# 1. الإعدادات الأساسية
# ─────────────────────────────────────────────
MODEL_NAME = "gemini-3.5-flash-lite"  # غيّر اسم النموذج من هنا فقط
MAX_IMAGE_SIDE = 1600                 # تصغير الصور الكبيرة = تحليل أسرع
LANGS = ["Türkçe", "العربية", "English"]
PROFILE_ICONS = ["🌿", "🩸", "🌾", "🥜", "💪"]

st.set_page_config(
    page_title="EtiketOkur AI Pro",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# 2. النصوص بالثلاث لغات
# ─────────────────────────────────────────────
TEXTS = {
    "Türkçe": {
        "dir": "ltr",
        "hero_title": "EtiketOkur AI Pro",
        "subtitle": "Gıda etiketlerindeki gizli gerçekleri ve pazarlama tuzaklarını saniyeler içinde keşfedin.",
        "chips": ["🔒 KVKK Dostu · Veri Kaydedilmez", "⚡ Saniyeler İçinde Analiz", "🧠 Yapay Zeka Destekli"],
        "steps": [
            ("📸", "Fotoğrafı Yükle", "Ürün etiketinin net bir fotoğrafını çekin veya yükleyin."),
            ("🎯", "Hedefini Seç", "Sağlık durumunuzu seçin, analiz size göre şekillensin."),
            ("✅", "Sonucu Gör", "Gizli şeker, katkı maddesi ve pazarlama tuzaklarını anında öğrenin."),
        ],
        "privacy_note": "<b>Gizlilik Garantisi:</b> Yüklediğiniz fotoğraflar hiçbir sunucuda saklanmaz, anlık analiz edilip silinir.",
        "sec_profile": "Hedefini Belirle",
        "sec_upload": "Etiketi Ekle",
        "profile_label": "Sağlık Durumu / Hedef Seçin:",
        "profiles": ["Genel Sağlık", "Diyabet (Şeker Hastalığı)", "Çölyak / Gluten Hassasiyeti", "Gıda Alerjisi", "Sporcu / Yüksek Protein"],
        "mode_label": "Analiz Modu:",
        "modes": ["Tek Ürün Analizi", "İki Ürünü Karşılaştır"],
        "extra_notes": "Özel alerjen veya ek notunuz (İsteğe bağlı):",
        "extra_placeholder": "Örn: fıstık, süt, laktoz…",
        "upload_single": "Ürün Etiketi Fotoğrafını Yükleyin",
        "upload1": "1. Ürün Etiketi Fotoğrafını Yükleyin",
        "upload2": "2. Ürün Etiketi Fotoğrafını Yükleyin",
        "use_camera": "📷 Kamera ile çek",
        "analyze_btn": "✨ Etiketi Analiz Et",
        "analyzing": "Etiket yapay zeka ile inceleniyor...",
        "warning_img": "Lütfen en az bir ürün fotoğrafı yükleyin.",
        "warning_two": "Karşılaştırma için iki ürün fotoğrafı da gerekli.",
        "bad_image": "Bu görsel okunamadı, lütfen başka bir fotoğraf deneyin.",
        "error_api": "API anahtarı bulunamadı! Lütfen Streamlit Secrets ayarlarına GEMINI_API_KEY ekleyin.",
        "error_generic": "Bir hata oluştu",
        "empty": "Model bir yanıt döndürmedi, lütfen tekrar deneyin.",
        "result_title": "Analiz Sonucu",
        "download": "⬇️ Sonucu İndir",
        "clear": "🔄 Yeni Analiz",
        "disclaimer": "Bu analiz yalnızca bilgilendirme amaçlıdır ve tıbbi tavsiye yerine geçmez. Sağlık sorunlarınız için doktorunuza veya diyetisyeninize danışın.",
    },
    "العربية": {
        "dir": "rtl",
        "hero_title": "EtiketOkur AI Pro",
        "subtitle": "اكتشف الحقائق الخفية والفخاخ التسويقية في ملصقات المنتجات الغذائية خلال ثوانٍ.",
        "chips": ["🔒 متوافق مع KVKK · لا حفظ للبيانات", "⚡ تحليل خلال ثوانٍ", "🧠 مدعوم بالذكاء الاصطناعي"],
        "steps": [
            ("📸", "ارفع الصورة", "صوّر ملصق المنتج بوضوح أو ارفع صورته."),
            ("🎯", "حدّد هدفك", "اختر حالتك الصحية أو هدفك ليُخصَّص التحليل لك."),
            ("✅", "اطّلع على النتيجة", "اكتشف السكر الخفي والإضافات والفخاخ التسويقية فوراً."),
        ],
        "privacy_note": "<b>ضمان الخصوصية:</b> لا يتم تخزين صورك أو بياناتك نهائياً، ويتم التحليل بشكل لحظي فقط.",
        "sec_profile": "حدّد هدفك",
        "sec_upload": "أضف الملصق",
        "profile_label": "اختر الحالة الصحية أو الهدف:",
        "profiles": ["صحة عامة", "مرضى السكري", "حساسية القمح / السيلياك (غلوتين)", "حساسية غذائية", "رياضي / بناء عضلات"],
        "mode_label": "وضع التحليل:",
        "modes": ["تحليل منتج واحد", "مقارنة منتجين جنباً إلى جنب"],
        "extra_notes": "ملاحظات إضافية أو حساسية معينة (اختياري):",
        "extra_placeholder": "مثال: فول سوداني، حليب، لاكتوز…",
        "upload_single": "ارفع صورة ملصق المنتج",
        "upload1": "ارفع صورة ملصق المنتج الأول",
        "upload2": "ارفع صورة ملصق المنتج الثاني",
        "use_camera": "📷 استخدم الكاميرا",
        "analyze_btn": "✨ تحليل الملصق الآن",
        "analyzing": "جاري فحص الملصق بواسطة الذكاء الاصطناعي...",
        "warning_img": "يرجى رفع صورة واحدة على الأقل للمنتج.",
        "warning_two": "للمقارنة يلزم رفع صورتي المنتجين معاً.",
        "bad_image": "تعذّرت قراءة هذه الصورة، جرّب صورة أخرى.",
        "error_api": "لم يتم العثور على مفتاح API! أضف GEMINI_API_KEY في إعدادات Streamlit Secrets.",
        "error_generic": "حدث خطأ",
        "empty": "لم يُرجع النموذج أي رد، حاول مرة أخرى.",
        "result_title": "نتيجة التحليل",
        "download": "⬇️ تحميل النتيجة",
        "clear": "🔄 تحليل جديد",
        "disclaimer": "هذا التحليل لأغراض معلوماتية فقط ولا يغني عن استشارة الطبيب أو أخصائي التغذية.",
    },
    "English": {
        "dir": "ltr",
        "hero_title": "EtiketOkur AI Pro",
        "subtitle": "Uncover hidden truths and marketing traps on food labels in seconds.",
        "chips": ["🔒 KVKK Friendly · Zero Data Stored", "⚡ Results in Seconds", "🧠 AI-Powered"],
        "steps": [
            ("📸", "Upload a photo", "Take or upload a clear photo of the product label."),
            ("🎯", "Pick your goal", "Choose your health profile so the analysis fits you."),
            ("✅", "Get the verdict", "Spot hidden sugars, additives and marketing traps instantly."),
        ],
        "privacy_note": "<b>Privacy Guarantee:</b> Your images are never stored; analysis is performed in real-time only.",
        "sec_profile": "Set your goal",
        "sec_upload": "Add the label",
        "profile_label": "Select Health Profile / Goal:",
        "profiles": ["General Health", "Diabetes", "Celiac / Gluten Intolerance", "Food Allergy", "Athlete / High Protein"],
        "mode_label": "Analysis Mode:",
        "modes": ["Single Product Analysis", "Compare Two Products"],
        "extra_notes": "Specific allergens or extra notes (Optional):",
        "extra_placeholder": "e.g. peanuts, milk, lactose…",
        "upload_single": "Upload Product Label Image",
        "upload1": "Upload 1st Product Label Image",
        "upload2": "Upload 2nd Product Label Image",
        "use_camera": "📷 Use camera",
        "analyze_btn": "✨ Analyze Label",
        "analyzing": "Analyzing label with AI...",
        "warning_img": "Please upload at least one product image.",
        "warning_two": "Please upload both product images to compare.",
        "bad_image": "Couldn't read this image — please try another one.",
        "error_api": "API key not found! Please add GEMINI_API_KEY to your Streamlit Secrets.",
        "error_generic": "Something went wrong",
        "empty": "The model returned no response — please try again.",
        "result_title": "Analysis Result",
        "download": "⬇️ Download result",
        "clear": "🔄 New analysis",
        "disclaimer": "This analysis is for information only and is not medical advice. Consult your doctor or a dietitian for health concerns.",
    },
}

# ─────────────────────────────────────────────
# 3. التصميم (CSS)
# ─────────────────────────────────────────────
BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');

/* خلفية الصفحة والحاوية */
.stApp { background: linear-gradient(180deg, #f0fdf4 0%, #ffffff 380px); }
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1100px; margin: 0 auto; padding-top: 1.4rem; padding-bottom: 3rem;
}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

/* الواجهة العلوية Hero */
.hero {
    position: relative; overflow: hidden; border-radius: 28px; padding: 2.4rem 2rem; margin-top: .6rem;
    color: #fff; background: linear-gradient(135deg, #065f46 0%, #059669 55%, #0d9488 100%);
    box-shadow: 0 22px 45px -22px rgba(5, 150, 105, .6);
}
.hero::before {
    content: ""; position: absolute; width: 340px; height: 340px; border-radius: 50%;
    background: rgba(255,255,255,.08); top: -120px; inset-inline-end: -80px;
}
.hero::after {
    content: ""; position: absolute; width: 220px; height: 220px; border-radius: 50%;
    background: rgba(255,255,255,.06); bottom: -90px; inset-inline-start: -60px;
}
.hero > * { position: relative; z-index: 1; }
.hero .logo { font-size: 2.6rem; line-height: 1; margin-bottom: .5rem; }
.hero h1 {
    color: #fff !important; font-size: 2.3rem !important; font-weight: 800 !important;
    margin: 0 0 .5rem !important; padding: 0 !important; letter-spacing: -.5px;
}
.hero p {
    color: rgba(255,255,255,.93) !important; font-size: 1.05rem; max-width: 680px;
    margin: 0 0 1.2rem !important; line-height: 1.7;
}
.chips { display: flex; flex-wrap: wrap; gap: .5rem; }
.chip {
    background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.3);
    padding: .35rem .9rem; border-radius: 999px; font-size: .85rem; font-weight: 600;
}

/* صندوق الخصوصية */
.notice {
    display: flex; gap: .7rem; align-items: flex-start; margin: 1rem 0 .4rem;
    padding: .85rem 1.1rem; border-radius: 16px; background: #ecfdf5;
    border: 1px solid #a7f3d0; color: #065f46; font-size: .92rem; line-height: 1.6;
}

/* خطوات الاستخدام */
.steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: .9rem; margin: 1.1rem 0 .6rem; }
.step {
    background: #fff; border: 1px solid #e2e8f0; border-radius: 20px; padding: 1.1rem 1.2rem;
    box-shadow: 0 8px 24px -16px rgba(15,23,42,.25); transition: transform .2s, box-shadow .2s;
}
.step:hover { transform: translateY(-3px); box-shadow: 0 16px 30px -18px rgba(5,150,105,.5); }
.step .ico {
    width: 44px; height: 44px; display: grid; place-items: center; font-size: 1.4rem;
    border-radius: 14px; background: linear-gradient(135deg, #d1fae5, #ccfbf1); margin-bottom: .6rem;
}
.step h4 { margin: 0 0 .25rem !important; padding: 0 !important; font-size: 1rem !important; font-weight: 700 !important; color: #0f172a !important; }
.step p { margin: 0 !important; font-size: .88rem; color: #64748b !important; line-height: 1.6; }

/* عناوين الأقسام */
.section-title {
    display: flex; align-items: center; gap: .65rem; font-weight: 800; font-size: 1.2rem;
    color: #0f172a; margin: 1.8rem 0 .7rem;
}
.section-title .num {
    display: grid; place-items: center; width: 30px; height: 30px; border-radius: 10px;
    background: linear-gradient(135deg, #059669, #0d9488); color: #fff; font-size: .9rem;
}

/* الحاويات ذات الإطار */
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 20px !important; border-color: #e2e8f0 !important; }

/* الأزرار */
.stButton > button, .stDownloadButton > button {
    border-radius: 14px; font-weight: 700; padding: .65rem 1.2rem; transition: all .2s;
    border: 1.5px solid #10b981; color: #047857; background: #fff;
}
.stButton > button:hover, .stDownloadButton > button:hover { background: #ecfdf5; border-color: #059669; color: #065f46; }
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
    width: 100%; border: none; color: #fff; font-size: 1.05rem; padding: .9rem 1.2rem;
    background: linear-gradient(135deg, #059669, #0d9488);
    box-shadow: 0 14px 26px -14px rgba(5,150,105,.8);
}
.stButton > button[kind="primary"]:hover, .stButton > button[data-testid="stBaseButton-primary"]:hover {
    transform: translateY(-2px); filter: brightness(1.06); color: #fff;
    box-shadow: 0 18px 30px -14px rgba(5,150,105,.9);
}
.stButton > button[kind="primary"] p, .stButton > button[data-testid="stBaseButton-primary"] p { color: #fff !important; font-weight: 700; }

/* رفع الملفات والصور */
[data-testid="stFileUploaderDropzone"] {
    border: 2px dashed #6ee7b7; background: #f0fdf4; border-radius: 18px; transition: .2s;
}
[data-testid="stFileUploaderDropzone"]:hover { background: #dcfce7; border-color: #10b981; }
[data-testid="stImage"] img {
    border-radius: 16px; max-height: 420px; object-fit: contain;
    box-shadow: 0 10px 30px -15px rgba(15,23,42,.45);
}

/* أزرار الاختيار على شكل كبسولات */
div[role="radiogroup"] { gap: .4rem; flex-wrap: wrap; }
div[role="radiogroup"] > label {
    background: #fff; border: 1px solid #e2e8f0; padding: .35rem .95rem; border-radius: 999px; transition: .15s;
}
div[role="radiogroup"] > label:has(input:checked) { border-color: #10b981; background: #ecfdf5; }

/* شعار النتيجة */
.result-banner {
    display: flex; align-items: center; gap: .7rem; padding: 1rem 1.3rem; margin: 2rem 0 .8rem;
    border-radius: 18px; color: #fff; font-weight: 800; font-size: 1.15rem;
    background: linear-gradient(135deg, #047857, #0d9488);
    box-shadow: 0 16px 30px -18px rgba(5,150,105,.7);
}

/* جداول النتيجة (مفيدة جداً في وضع المقارنة) */
[data-testid="stMarkdownContainer"] table {
    width: 100%; border-collapse: separate; border-spacing: 0; border: 1px solid #e2e8f0;
    border-radius: 14px; overflow: hidden; font-size: .92rem;
}
[data-testid="stMarkdownContainer"] th { background: #ecfdf5; color: #065f46; font-weight: 700; }
[data-testid="stMarkdownContainer"] th, [data-testid="stMarkdownContainer"] td {
    padding: .6rem .8rem; border-bottom: 1px solid #eef2f7;
}

/* التذييل */
.footer {
    margin-top: 2.5rem; padding-top: 1.2rem; border-top: 1px solid #e2e8f0; text-align: center;
    color: #94a3b8; font-size: .82rem; line-height: 1.8;
}
"""


def inject_css(rtl: bool):
    direction = "rtl" if rtl else "ltr"
    align = "right" if rtl else "left"
    font = "'Cairo', 'Inter', sans-serif" if rtl else "'Inter', 'Cairo', sans-serif"
    dir_css = f"""
    html, body, .stApp {{ direction: {direction}; }}
    .block-container, [data-testid="stMarkdownContainer"], label, .stTextInput, .stSelectbox {{ text-align: {align}; }}
    .stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
    .stApp button, .stApp input, .stApp textarea, .stApp td, .stApp th, .section-title, .chip, .notice {{ font-family: {font}; }}
    """
    st.markdown(f"<style>{BASE_CSS}{dir_css}</style>", unsafe_allow_html=True)


def html(s: str):
    st.markdown(s.strip(), unsafe_allow_html=True)


# ─────────────────────────────────────────────
# 4. دوال مساعدة
# ─────────────────────────────────────────────
def prepare_image(file) -> Image.Image:
    """يفتح الصورة، يصحّح اتجاهها، يحوّلها RGB، ويصغّرها إن كانت ضخمة."""
    img = Image.open(file)
    img = ImageOps.exif_transpose(img)
    if img.mode != "RGB":
        img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, "white")
        bg.paste(img, mask=img.split()[-1])
        img = bg
    img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
    return img


def image_input(label: str, key: str):
    """رفع صورة أو التقاطها بالكاميرا. يعيد صورة PIL أو None."""
    use_cam = st.toggle(t["use_camera"], key=f"cam_{key}")
    if use_cam:
        file = st.camera_input(label, key=f"camin_{key}")
    else:
        file = st.file_uploader(label, type=["jpg", "jpeg", "png", "webp"], key=f"up_{key}")
    if file is None:
        return None
    try:
        img = prepare_image(file)
    except Exception:
        st.error(t["bad_image"])
        return None
    if not use_cam:
        st.image(img)
    return img


def get_client():
    try:
        return genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    except Exception:
        return None


# ─────────────────────────────────────────────
# 5. الواجهة
# ─────────────────────────────────────────────
lang = st.session_state.get("lang", LANGS[0])
t = TEXTS[lang]
inject_css(t["dir"] == "rtl")

# اختيار اللغة
st.radio("Dil / اللغة / Language", LANGS, key="lang", horizontal=True, label_visibility="collapsed")

# Hero
chips = "".join(f'<span class="chip">{c}</span>' for c in t["chips"])
html(
    '<div class="hero"><div class="logo">🔍</div>'
    f'<h1>{t["hero_title"]}</h1><p>{t["subtitle"]}</p>'
    f'<div class="chips">{chips}</div></div>'
)
html(f'<div class="notice"><span>🔒</span><span>{t["privacy_note"]}</span></div>')

# خطوات الاستخدام
steps = "".join(
    f'<div class="step"><div class="ico">{ico}</div><h4>{title}</h4><p>{desc}</p></div>'
    for ico, title, desc in t["steps"]
)
html(f'<div class="steps">{steps}</div>')

# القسم 1: الهدف والإعدادات
html(f'<div class="section-title"><span class="num">1</span>{t["sec_profile"]}</div>')
with st.container(border=True):
    c1, c2 = st.columns(2, gap="large")
    with c1:
        p_idx = st.selectbox(
            t["profile_label"],
            range(len(t["profiles"])),
            format_func=lambda i: f'{PROFILE_ICONS[i]}  {t["profiles"][i]}',
        )
    with c2:
        mode = st.radio(t["mode_label"], t["modes"])
    extra_notes = st.text_input(t["extra_notes"], placeholder=t["extra_placeholder"])

profile = t["profiles"][p_idx]
is_compare = mode == t["modes"][1]

# القسم 2: رفع الملصق
html(f'<div class="section-title"><span class="num">2</span>{t["sec_upload"]}</div>')
images_to_send = []
with st.container(border=True):
    if not is_compare:
        img = image_input(t["upload_single"], "single")
        if img:
            images_to_send.append(img)
    else:
        col1, col2 = st.columns(2, gap="large")
        with col1:
            img1 = image_input(t["upload1"], "p1")
            if img1:
                images_to_send.append(img1)
        with col2:
            img2 = image_input(t["upload2"], "p2")
            if img2:
                images_to_send.append(img2)

st.write("")

# زر التحليل
if st.button(t["analyze_btn"], type="primary"):
    needed = 2 if is_compare else 1
    if len(images_to_send) < needed:
        st.warning(t["warning_two"] if is_compare else t["warning_img"])
    else:
        client = get_client()
        if client is None:
            st.error(t["error_api"])
        else:
            with st.spinner(t["analyzing"]):
                try:
                    compare_hint = (
                        "\nBirinci görsel 1. ürün, ikinci görsel 2. üründür."
                        if is_compare else ""
                    )
                    user_prompt = f"""
                    Yanıt Dili (Output Language): {lang}
                    Kullanıcı Profili / Hedefi (User Profile): {profile}
                    Analiz Modu (Mode): {mode}
                    Ek Notlar (Extra Notes): {extra_notes if extra_notes else 'Yok'}{compare_hint}

                    Lütfen yüklenen ürün görsel(ler)ini sistem talimatlarına (SYSTEM_INSTRUCTION) uygun olarak detaylı analiz et. Eğer iki ürün yüklendiyse, seçilen kullanıcı profiline göre ikisini kıyasla ve hangisinin daha sağlıklı/uygun olduğunu net belirt.
                    """

                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=[user_prompt] + images_to_send,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            temperature=0.3,
                        ),
                    )
                    st.session_state["result"] = response.text or t["empty"]
                except Exception as e:
                    st.session_state.pop("result", None)
                    st.error(f'{t["error_generic"]} / حدث خطأ: {e}')

# عرض النتيجة (محفوظة في session_state كي لا تختفي عند الضغط على زر التحميل)
result = st.session_state.get("result")
if result:
    html(f'<div class="result-banner"><span>📋</span><span>{t["result_title"]}</span></div>')
    with st.container(border=True):
        st.markdown(result)
    b1, b2 = st.columns(2)
    with b1:
        st.download_button(
            t["download"], data=result,
            file_name="etiketokur_analysis.md", mime="text/markdown",
        )
    with b2:
        if st.button(t["clear"]):
            st.session_state.pop("result", None)
            st.rerun()

# التذييل
html(f'<div class="footer">⚠️ {t["disclaimer"]}<br>© EtiketOkur AI Pro</div>')
