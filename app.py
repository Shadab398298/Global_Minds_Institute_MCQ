
import base64
import json
from pathlib import Path
import streamlit as st
from utils.auth import author_login


st.set_page_config(
    page_title="Global Minds Institute MCQ",
    page_icon="📚",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SUBJECTS = ["Physics", "Chemistry", "Biology"]
SITE_URL = "https://global-minds-mcq.streamlit.app"
SITE_DOMAIN = "global-minds-mcq.streamlit.app"

# Images
LOGO_IMAGE = BASE_DIR / "logo.png"
PROFILE_IMAGE = BASE_DIR / "Author.png"

SUBJECT_IMAGES = {
    "Physics": BASE_DIR / "physics.png",
    "Chemistry": BASE_DIR / "chemistry.png",
    "Biology": BASE_DIR / "biology.png",
}


def img_to_base64(path: Path) -> str | None:
    if not path.exists():
        return None
    suffix = path.suffix.lower().lstrip(".")
    mime = "jpeg" if suffix in {"jpg", "jpeg"} else "png"
    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    return f"data:image/{mime};base64,{encoded}"


# ---------------------------------
# LOAD CHAPTERS
# ---------------------------------

def load_chapters(subject):
    folder = DATA_DIR / subject
    chapters = []
    invalid_files = []

    if folder.exists():
        for path in sorted(folder.glob("chapter_*.json")):
            try:
                raw_text = path.read_text(encoding="utf-8").strip()
                if not raw_text:
                    invalid_files.append(f"{path.name} (खाली फाइल)")
                    continue

                chapter = json.loads(raw_text)
                if chapter.get("questions"):
                    chapters.append({
                        "id": chapter.get("chapter_id", path.stem),
                        "title": chapter.get("chapter_title", path.stem),
                        "path": path
                    })
            except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
                invalid_files.append(f"{path.name} ({exc})")

    return chapters, invalid_files


# ---------------------------------
# STYLES & ALIGNMENT
# ---------------------------------

st.markdown("""
<style>
.block-container {
    padding-top: 3.2rem;
    padding-bottom: 2.2rem;
}

.header-card {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 18px;
    text-align: center;
    padding: 10px 14px;
    overflow: visible;
}

.header-logo {
    width: 76px;
    height: 76px;
    object-fit: contain;
    border-radius: 50%;
    flex-shrink: 0;
}

.institute-title {
    font-size: clamp(22px, 2.4vw, 30px);
    font-weight: 800;
    color: #1E3A5F;
    line-height: 1.3;
    margin: 0;
    padding-top: 2px;
}

.portal-subtitle {
    font-size: 13px;
    color: #666666;
    letter-spacing: 1.6px;
    line-height: 1.5;
    margin-top: 4px;
    text-transform: uppercase;
}

.site-badge {
    display: inline-block;
    margin-top: 6px;
    font-size: 12px;
    color: #1E3A5F;
    background: #EEF3F9;
    padding: 3px 10px;
    border-radius: 999px;
    text-decoration: none;
    font-weight: 600;
}

.profile-box {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    margin: 8px auto;
}

.profile-photo {
    width: 175px;
    height: 175px;
    object-fit: cover;
    border-radius: 14px;
    border: 2px solid #DCE4EF;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    margin-bottom: 12px;
}

.profile-placeholder {
    width: 175px;
    height: 175px;
    border-radius: 14px;
    background: #E8EDF5;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 64px;
    margin-bottom: 12px;
}

.profile-name {
    font-size: 26px;
    font-weight: 800;
    color: #1E3A5F;
    margin: 4px 0;
}

.profile-info {
    font-size: 15px;
    color: #555555;
    margin: 2px 0;
}

.subject-heading {
    text-align: center;
    font-size: 21px;
    font-weight: 800;
    color: #1E3A5F;
    letter-spacing: 1px;
    margin-top: 6px;
    margin-bottom: 16px;
}

.subject-banner {
    color: #FFFFFF;
    padding: 11px 14px;
    border-radius: 10px;
    text-align: center;
    font-size: 18px;
    font-weight: 800;
    letter-spacing: 0.6px;
    margin-bottom: 12px;
}

.subject-img-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 12px;
}

.subject-img {
    width: 96px;
    height: 96px;
    object-fit: contain;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# ---------------------------------
# WEBSITE HEADER
# ---------------------------------

logo_src = img_to_base64(LOGO_IMAGE)
logo_html = (
    f'<img src="{logo_src}" class="header-logo" alt="Global Minds Institute Logo">'
    if logo_src
    else '<div style="font-size:48px;">🌍</div>'
)

st.markdown(
    f"""
    <div class="header-card">
        {logo_html}
        <div>
            <div class="institute-title">GLOBAL MINDS INSTITUTE</div>
            <div class="portal-subtitle">
                LEARN TODAY, LEAD TOMORROW<br>
                ONLINE SCIENCE MCQ PORTAL
            </div>
            <a href="{SITE_URL}" target="_blank" class="site-badge">🌐 {SITE_DOMAIN}</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()


# ---------------------------------
# PROFILE PHOTO AND INFORMATION
# ---------------------------------

profile_src = img_to_base64(PROFILE_IMAGE)
photo_html = (
    f'<img src="{profile_src}" class="profile-photo" alt="Jawed Akhter">'
    if profile_src
    else '<div class="profile-placeholder">👤</div>'
)

st.markdown(
    f"""
    <div class="profile-box">
        {photo_html}
        <div class="profile-name">JAWED AKHTER</div>
        <div class="profile-info"><b>Founder:</b> Global Minds Institute</div>
        <div class="profile-info"><b>Author:</b> Scientific Outlook (Vigyan Drishti)</div>
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()


# ---------------------------------
# SUBJECT AND CHAPTER BOXES
# ---------------------------------

st.markdown(
    '<div class="subject-heading">SELECT YOUR SUBJECT</div>',
    unsafe_allow_html=True
)

params = st.query_params
qr_subject = params.get("subject")
qr_chapter = params.get("chapter")

chapters_by_subject = {}
invalid_by_subject = {}

for subject in SUBJECTS:
    valid_list, bad_list = load_chapters(subject)
    chapters_by_subject[subject] = valid_list
    invalid_by_subject[subject] = bad_list

available_subjects = [s for s in SUBJECTS if chapters_by_subject[s]]

if "active_subject" not in st.session_state:
    if qr_subject in available_subjects:
        st.session_state.active_subject = qr_subject
    elif available_subjects:
        st.session_state.active_subject = available_subjects[0]
    else:
        st.session_state.active_subject = "Physics"

for subject in SUBJECTS:
    chapter_list = chapters_by_subject[subject]
    chapter_ids = [c["id"] for c in chapter_list]
    widget_key = f"chapter_select_{subject}"

    if widget_key not in st.session_state and chapter_ids:
        if qr_subject == subject and qr_chapter in chapter_ids:
            st.session_state[widget_key] = qr_chapter
        else:
            st.session_state[widget_key] = chapter_ids[0]


def set_active_subject(subject):
    st.session_state.active_subject = subject


col1, col2, col3 = st.columns(3, gap="medium")

subject_columns = {
    "Physics": col1,
    "Chemistry": col2,
    "Biology": col3,
}

subject_colors = {
    "Physics": "#203D69",
    "Chemistry": "#205447",
    "Biology": "#65416C",
}

subject_icons = {
    "Physics": "⚛️",
    "Chemistry": "🧪",
    "Biology": "🧬",
}

for subject in SUBJECTS:
    with subject_columns[subject]:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="subject-banner" style="background:{subject_colors[subject]};">
                    {subject_icons[subject]} {subject.upper()}
                </div>
                """,
                unsafe_allow_html=True
            )

            subj_img_src = img_to_base64(SUBJECT_IMAGES[subject])
            if subj_img_src:
                st.markdown(
                    f"""
                    <div class="subject-img-wrap">
                        <img src="{subj_img_src}" class="subject-img" alt="{subject}">
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            chapter_list = chapters_by_subject[subject]

            if chapter_list:
                chapter_ids = [c["id"] for c in chapter_list]
                st.selectbox(
                    "Select Chapter",
                    options=chapter_ids,
                    format_func=lambda x, chapters=chapter_list:
                        next(c["title"] for c in chapters if c["id"] == x),
                    key=f"chapter_select_{subject}",
                    on_change=set_active_subject,
                    args=(subject,)
                )
            else:
                st.info("No valid chapters available")

            if invalid_by_subject[subject]:
                st.caption(
                    f"⚠️ {len(invalid_by_subject[subject])} JSON file(s) खाली या invalid हैं।"
                )


# ==========================================
# GLOBAL AUTHOR LOGIN
# Author Login Form दिखाने के लिए।
# ==========================================

st.divider()
is_author = author_login()


# -----------------------------------------
# STUDENT REGISTRATION & PAYMENT FORM
# -----------------------------------------

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        padding:18px;
        border-radius:12px;
        background-color:#f0f4ff;
    ">
        <h2 style="color:#173b75;">
            VIGYAN DRISHTI – 1600 MCQ
        </h2>
        <h3 style="color:#15803d;">
            केवल ₹50 में आजीवन पहुँच (Lifetime Access)
        </h3>
        <p style="font-size:17px;">
            भौतिक विज्ञान (Physics), रसायन विज्ञान (Chemistry)
            और जीव विज्ञान (Biology) के 1600 MCQ का लाभ उठाएँ।
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.subheader("📝 विद्यार्थी पंजीकरण एवं भुगतान (Student Registration & Payment)")

with st.form("student_registration_form"):

    student_name = st.text_input(
        "विद्यार्थी का पूरा नाम (Full Student Name)",
        placeholder="अपना पूरा नाम लिखें (Enter Your Full Name)"
    )

    student_mobile = st.text_input(
        "मोबाइल नंबर (Mobile Number)",
        placeholder="10 अंकों का मोबाइल नंबर लिखें (Enter 10-Digit Mobile Number)"
    )

    st.info(
        "तीनों विषयों (All Three Subjects) के MCQ का "
        "आजीवन Access (Lifetime Access) पाने के लिए "
        "केवल एक बार ₹50 का भुगतान (One-Time Payment) करें।"
    )

    submitted = st.form_submit_button(
        "पंजीकरण करें और भुगतान आगे बढ़ाएँ (Register & Continue to Payment)",
        use_container_width=True
    )

    if submitted:

        if not student_name.strip():
            st.error("कृपया अपना नाम लिखें (Please Enter Your Name)।")

        elif not student_mobile.isdigit() or len(student_mobile) != 10:
            st.error("कृपया सही 10 अंकों का मोबाइल नंबर लिखें (Please Enter a Valid 10-Digit Mobile Number)।")

        else:
            st.success("पंजीकरण विवरण प्राप्त हुआ (Registration Details Received)।")
            st.write("विद्यार्थी का नाम (Student Name):", student_name)
            st.write("मोबाइल नंबर (Mobile Number):", student_mobile)
            st.warning(
                "अगले चरण (Next Step) में PhonePe QR Code "
                "और भुगतान सत्यापन (Payment Verification) जोड़ेंगे।"
            )


# ==========================================
# GLOBAL AUTHOR ACCESS & MCQ LOCK
# Database के Global Status से MCQ नियंत्रित होंगे।
# ==========================================

# यदि Global Status LOCKED है तो MCQ बंद रहेंगे।
if not is_author:

    st.warning("🔒 MCQ अभी Locked हैं।")

    st.info(
        "MCQ देखने के लिए Author द्वारा Website Unlock करना आवश्यक है।"
    )

    # आगे का MCQ code चलने से रोकता है।
    st.stop()

# Global Status UNLOCKED होने पर MCQ उपलब्ध होंगे।
st.success("✅ Website Unlocked — All Subjects MCQ Available")


# ---------------------------------
# SELECTED SUBJECT AND CHAPTER
# ---------------------------------

subject = st.session_state.active_subject
chapters = chapters_by_subject[subject]

if not chapters:
    st.warning("इस विषय में कोई मान्य अध्याय उपलब्ध नहीं है। कृपया खाली/खराब JSON फाइलें भरें।")
    st.stop()

chapter_id = st.session_state[f"chapter_select_{subject}"]
selected = next(c for c in chapters if c["id"] == chapter_id)


# ---------------------------------
# LOAD SELECTED CHAPTER
# ---------------------------------

with selected["path"].open(encoding="utf-8") as f:
    chapter = json.load(f)

questions = chapter.get("questions", [])

if not questions:
    st.error("इस अध्याय में प्रश्न उपलब्ध नहीं हैं।")
    st.stop()

st.divider()

st.header(chapter["chapter_title"])

st.write(
    f"कुल प्रश्न: **{len(questions)}** | "
    f"थ्योरी: **{sum(q.get('type') == 'theory' for q in questions)}** | "
    f"न्यूमेरिकल: **{sum(q.get('type') == 'numerical' for q in questions)}**"
)


# ---------------------------------
# MCQ TEST SYSTEM
# ---------------------------------

chapter_key = f"{subject}_{chapter_id}"

if st.session_state.get("chapter_key") != chapter_key:
    st.session_state.chapter_key = chapter_key
    st.session_state.answers = {}
    st.session_state.attempt_id = 0

if "answers" not in st.session_state:
    st.session_state.answers = {}

if "attempt_id" not in st.session_state:
    st.session_state.attempt_id = 0

if st.button("🔄 टेस्ट दोबारा शुरू करें / Restart Test"):
    st.session_state.answers = {}
    st.session_state.attempt_id += 1
    st.rerun()

answers = st.session_state.answers
answered = len(answers)
correct_count = sum(
    1 for q in questions
    if answers.get(str(q["id"])) == q["answer"]
)

st.progress(answered / len(questions))
st.write(f"उत्तर दिए गए / Answered: **{answered} / {len(questions)}**")


# ---------------------------------
# QUESTIONS
# ---------------------------------

for q in questions:
    qid = str(q["id"])

    st.markdown(f"### प्रश्न {q['id']} / Question {q['id']}")
    st.markdown(q["question"])

    chosen = answers.get(qid)

    if chosen is None:
        choice = st.radio(
            "अपना उत्तर चुनें / Choose your answer",
            options=list(q["options"].keys()),
            format_func=lambda k, opts=q["options"]: f"{k}. {opts[k]}",
            index=None,
            key=f"radio_{chapter_key}_{st.session_state.attempt_id}_{qid}"
        )

        if choice is not None:
            st.session_state.answers[qid] = choice
            st.rerun()
    else:
        for option_key, option_text in q["options"].items():
            if option_key == q["answer"]:
                st.success(f"✅ {option_key}. {option_text}")
            elif option_key == chosen:
                st.error(f"❌ {option_key}. {option_text}")
            else:
                st.write(f"{option_key}. {option_text}")

        if chosen == q["answer"]:
            st.success("बहुत अच्छा! आपका उत्तर सही है।")
        else:
            st.error("आपका उत्तर गलत है। सही उत्तर हरे टिक से दिखाया गया है।")

        st.info("संक्षिप्त व्याख्या / Short explanation: " + q["explanation"])

    st.divider()


# ---------------------------------
# TEST RESULT
# ---------------------------------

if answered == len(questions):
    percentage = correct_count / len(questions) * 100

    st.header("🎉 टेस्ट परिणाम / Test Result")

    c1, c2, c3 = st.columns(3)
    c1.metric("कुल प्रश्न / Total", len(questions))
    c2.metric("सही / Correct", correct_count)
    c3.metric("गलत / Wrong", len(questions) - correct_count)

    st.metric("प्रतिशत / Percentage", f"{percentage:.1f}%")


# ---------------------------------
# FOOTER
# ---------------------------------

st.caption(f"© Global Minds Institute | {SITE_DOMAIN}")
