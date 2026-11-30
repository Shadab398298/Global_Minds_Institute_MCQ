import json
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Global Minds Institute MCQ", page_icon="📚", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SUBJECTS = ["Physics", "Chemistry", "Biology"]

st.title("🌍 GLOBAL MINDS INSTITUTE")
st.subheader("MCQ LEARNING PORTAL")
st.caption("Learn • Practice • Improve")

def load_chapters(subject):
    folder = DATA_DIR / subject
    chapters = []
    if folder.exists():
        for path in sorted(folder.glob("chapter_*.json")):
            try:
                with path.open(encoding="utf-8") as f:
                    chapter = json.load(f)
                if chapter.get("questions"):
                    chapters.append({
                        "id": chapter["chapter_id"],
                        "title": chapter["chapter_title"],
                        "path": path
                    })
            except (OSError, json.JSONDecodeError, KeyError) as exc:
                st.warning(f"{path.name} पढ़ने में समस्या: {exc}")
    return chapters

params = st.query_params
qr_subject = params.get("subject")
qr_chapter = params.get("chapter")

subject = qr_subject if qr_subject in SUBJECTS else st.selectbox("विषय चुनें / Select Subject", SUBJECTS)
chapters = load_chapters(subject)
if not chapters:
    st.warning("इस विषय में कोई अध्याय उपलब्ध नहीं है।")
    st.stop()

chapter_ids = [c["id"] for c in chapters]
if qr_subject == subject and qr_chapter in chapter_ids:
    chapter_id = qr_chapter
else:
    chapter_id = st.selectbox(
        "अध्याय चुनें / Select Chapter",
        chapter_ids,
        format_func=lambda x: next(c["title"] for c in chapters if c["id"] == x)
    )

selected = next(c for c in chapters if c["id"] == chapter_id)
with selected["path"].open(encoding="utf-8") as f:
    chapter = json.load(f)

questions = chapter.get("questions", [])
if not questions:
    st.error("इस अध्याय में प्रश्न उपलब्ध नहीं हैं।")
    st.stop()

st.divider()
st.header(chapter["chapter_title"])
st.write(f"कुल प्रश्न: **{len(questions)}** | थ्योरी: **{sum(q.get('type') == 'theory' for q in questions)}** | न्यूमेरिकल: **{sum(q.get('type') == 'numerical' for q in questions)}**")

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
correct_count = sum(1 for q in questions if answers.get(str(q["id"])) == q["answer"])
st.progress(answered / len(questions))
st.write(f"उत्तर दिए गए / Answered: **{answered} / {len(questions)}**")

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

if answered == len(questions):
    percentage = correct_count / len(questions) * 100
    st.header("🎉 टेस्ट परिणाम / Test Result")
    c1, c2, c3 = st.columns(3)
    c1.metric("कुल प्रश्न / Total", len(questions))
    c2.metric("सही / Correct", correct_count)
    c3.metric("गलत / Wrong", len(questions) - correct_count)
    st.metric("प्रतिशत / Percentage", f"{percentage:.1f}%")

st.caption("© Global Minds Institute")
