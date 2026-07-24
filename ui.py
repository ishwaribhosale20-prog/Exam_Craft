"""Reusable Streamlit presentation components for ExamCraft AI."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import streamlit as st

from answer_generator import AnswerKey
from config import settings
from data_loader import UploadedDocument
from document_processor import ProcessedDocument
from prompts import BLOOM_LEVELS, DIFFICULTY_LEVELS, QUESTION_TYPES, GenerationRequest
from question_generator import QuestionPaper
from utils import format_file_size, format_reading_time

APP_CSS = """
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

:root{

--primary:#6366F1;
--primary2:#8B5CF6;

--secondary:#06B6D4;

--success:#10B981;

--danger:#EF4444;

--warning:#F59E0B;

--bg1:#08131f;
--bg2:#0f172a;
--bg3:#111827;

--card:rgba(255,255,255,.08);

--border:rgba(255,255,255,.10);

--text:#ffffff;

--muted:#cbd5e1;

}

html,body,[class*="css"]{

font-family:'Poppins',sans-serif;

color:var(--text);

}

/* Background */

.stApp{

background:

radial-gradient(circle at top left,
rgba(99,102,241,.25),
transparent 28%),

radial-gradient(circle at bottom right,
rgba(6,182,212,.20),
transparent 35%),

linear-gradient(
135deg,
var(--bg1),
var(--bg2),
var(--bg3)
);

}

/* Sidebar */

[data-testid="stSidebar"]{

background:#0B1220;

border-right:1px solid rgba(255,255,255,.08);

}

[data-testid="stSidebar"] h1{

font-size:30px;

font-weight:700;

color:white;

}

[data-testid="stSidebar"] p{

color:#CBD5E1;

}

/* Header */

.ec-eyebrow{

font-size:14px;

font-weight:600;

color:#60A5FA;

letter-spacing:2px;

text-transform:uppercase;

}

.ec-title{

font-size:54px;

font-weight:700;

margin-top:5px;

margin-bottom:10px;

color:white;

}

.ec-subtitle{

font-size:18px;

line-height:1.8;

max-width:900px;

color:#CBD5E1;

}

/* Glass Cards */

.ec-panel{

background:var(--card);

backdrop-filter:blur(22px);

border-radius:22px;

border:1px solid var(--border);

padding:28px;

margin-bottom:22px;

box-shadow:

0 20px 50px rgba(0,0,0,.35);

transition:.35s;

}

.ec-panel:hover{

transform:translateY(-5px);

box-shadow:

0 35px 65px rgba(0,0,0,.45);

}

/* Upload */

[data-testid="stFileUploader"]{

background:rgba(255,255,255,.04);

border:2px dashed var(--primary);

border-radius:20px;

padding:25px;

transition:.35s;

}

[data-testid="stFileUploader"]:hover{

border-color:#06B6D4;

background:rgba(255,255,255,.06);

}

/* Divider */

hr{

border-color:rgba(255,255,255,.08);

}

/* Metric cards */

[data-testid="metric-container"]{

background:rgba(255,255,255,.05);

border-radius:18px;

padding:18px;

border:1px solid rgba(255,255,255,.08);

box-shadow:0 10px 30px rgba(0,0,0,.25);

}

/* Scrollbar */

::-webkit-scrollbar{

width:8px;

}

::-webkit-scrollbar-thumb{

background:#6366F1;

border-radius:50px;

}
/* ---------- TEXT INPUT ---------- */

.stTextInput input{

background:#ffffff !important;

color:#111827 !important;

border-radius:12px !important;

border:2px solid transparent !important;

padding:12px !important;

font-size:15px !important;

}

.stTextInput input:focus{

border:2px solid #6366F1 !important;

box-shadow:0 0 10px rgba(99,102,241,.35);

}
/* ---------- NUMBER INPUT ---------- */

.stNumberInput input{

background:white !important;

color:#111827 !important;

font-weight:600;

border-radius:12px !important;

}
/* ---------- SELECTBOX ---------- */

div[data-baseweb="select"]{

background:white !important;

border-radius:12px !important;

color:black !important;

}

div[data-baseweb="select"] *{

color:black !important;

}
/* ---------- MULTISELECT ---------- */

div[data-baseweb="tag"]{

background:#6366F1 !important;

color:white !important;

border-radius:20px !important;

font-weight:600;

}

div[data-baseweb="tag"] span{

color:white !important;

}

div[data-baseweb="popover"]{

color:black !important;

}
/* ---------- BUTTON ---------- */

.stButton>button{

width:100%;

height:58px;

border:none;

border-radius:16px;

font-size:17px;

font-weight:700;

letter-spacing:.3px;

background:linear-gradient(135deg,#6366F1,#8B5CF6);

color:white;

transition:.35s;

box-shadow:0 12px 35px rgba(99,102,241,.35);

}

.stButton>button:hover{

transform:translateY(-4px);

background:linear-gradient(135deg,#4F46E5,#2563EB);

box-shadow:0 18px 45px rgba(99,102,241,.55);

}
.stDownloadButton>button{

background:linear-gradient(135deg,#14B8A6,#06B6D4);

color:white;

border:none;

border-radius:14px;

font-weight:700;

height:50px;

}

.stDownloadButton>button:hover{

background:linear-gradient(135deg,#0D9488,#0891B2);

}
label{

color:#E5E7EB !important;

font-weight:600 !important;

font-size:15px !important;

}
.stProgress>div>div{

background:linear-gradient(90deg,#6366F1,#06B6D4);

}
[data-testid="metric-container"]{

background:rgba(255,255,255,.08);

padding:20px;

border-radius:20px;

border:1px solid rgba(255,255,255,.08);

transition:.3s;

}

[data-testid="metric-container"]:hover{

transform:translateY(-4px);

background:rgba(255,255,255,.12);

}

[data-testid="metric-container"] label{

font-size:15px;

color:#CBD5E1 !important;

}

[data-testid="stMetricValue"]{

font-size:32px;

font-weight:700;

color:white;

}
/* ---------------- QUESTION CARDS ---------------- */

.ec-question{

background:rgba(255,255,255,.08);

border-left:6px solid #6366F1;

border-radius:18px;

padding:22px;

margin:18px 0;

box-shadow:0 10px 30px rgba(0,0,0,.25);

transition:.3s;

}

.ec-question:hover{

transform:translateY(-4px);

border-left:6px solid #06B6D4;

box-shadow:0 20px 45px rgba(0,0,0,.35);

}

.ec-question strong{

font-size:19px;

color:white;

}

.ec-tag{

display:inline-block;

padding:6px 14px;

border-radius:999px;

background:linear-gradient(135deg,#6366F1,#8B5CF6);

color:white;

font-size:12px;

font-weight:700;

margin-bottom:12px;

}



/* ---------------- ANSWER CARD ---------------- */

.ec-answer{

background:rgba(255,255,255,.06);

border-radius:18px;

padding:18px;

margin:16px 0;

border-left:5px solid #10B981;

}



/* ---------------- EXPORT CARD ---------------- */

.ec-export{

background:rgba(255,255,255,.07);

padding:22px;

border-radius:18px;

margin-top:20px;

border:1px solid rgba(255,255,255,.08);

}



/* ---------------- SUCCESS BOX ---------------- */

[data-testid="stSuccess"]{

border-radius:15px;

}



/* ---------------- INFO BOX ---------------- */

[data-testid="stInfo"]{

border-radius:15px;

}



/* ---------------- ERROR BOX ---------------- */

[data-testid="stAlert"]{

border-radius:15px;

}



/* ---------------- EXPANDER ---------------- */

.streamlit-expanderHeader{

font-size:18px;

font-weight:700;

color:white;

}



/* ---------------- CAPTION ---------------- */

.stCaption{

color:#CBD5E1;

}

</style>
"""

def apply_theme() -> None:
    """Apply the ExamCraft visual system to the current Streamlit page."""
    st.markdown(APP_CSS, unsafe_allow_html=True)


def render_sidebar(active_page: str = "Create Paper") -> str:

    with st.sidebar:

        st.markdown("# 📘 ExamCraft AI")

        st.markdown(
            "<p style='color:#94A3B8;'>AI Powered Question Paper Generator</p>",
            unsafe_allow_html=True,
        )

        st.divider()

        page = st.radio(
            "",
            [
                "📄 Create Paper",
                "📚 Question Library",
                "📊 Analytics",
                "⚙ Settings",
            ],
            index=0,
        )

        st.divider()

        if settings.has_gemini_api_key:

            st.success("🟢 Gemini Connected")

        else:

            st.warning("🟡 Gemini API Required")

        st.caption(f"Version {settings.app_version}")

    return page.replace("📄 ","").replace("📚 ","").replace("📊 ","").replace("⚙ ","")


def render_page_header():
    st.success(
    "✨ Upload your study material and let AI generate professional question papers, answer keys, PDF and DOCX exports in seconds."
)

    st.markdown(
        "<div class='ec-eyebrow'>AI Examination Generator</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='ec-title'>Create Professional Question Papers</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        """
<div class='ec-subtitle'>

Upload your notes, textbook or study material and let
<strong>ExamCraft AI</strong> automatically generate

• Question Papers

• Answer Keys

• PDF & DOCX Exports

within seconds.

</div>
""",
        unsafe_allow_html=True,
    )

    st.write("")


def render_upload_panel():

    st.markdown("<div class='ec-panel'>", unsafe_allow_html=True)

    st.subheader("📂 Upload Study Material")

    st.write(
        "Supported formats: **PDF • DOCX • TXT**"
    )

    uploaded_file = st.file_uploader(
        "",
        type=list(settings.supported_extensions),
        label_visibility="collapsed",
    )

    st.markdown("</div>", unsafe_allow_html=True)

    return uploaded_file


def render_document_summary(document: ProcessedDocument, uploaded: UploadedDocument | None = None) -> None:
    """Render extracted-document statistics."""
    st.markdown("### Source profile")
    columns = st.columns(4)
    metrics = (
        ("Words", f"{document.stats.word_count:,}"),
        ("Pages", f"{document.stats.page_count:,}"),
        ("Reading time", format_reading_time(document.stats.estimated_reading_minutes)),
        ("File size", format_file_size(uploaded.size_bytes) if uploaded else "Ready"),
    )
    for column, (label, value) in zip(columns, metrics):
        column.metric(label, value)


def render_settings_panel() -> GenerationRequest:

    st.markdown("<div class='ec-panel'>", unsafe_allow_html=True)

    st.subheader("⚙️ Assessment Settings")

    col1, col2, col3 = st.columns(3)

    subject = col1.text_input("📘 Subject")

    chapter = col2.text_input("📖 Chapter")

    grade = col3.text_input("🎓 Grade/Class")

    st.divider()

    c1, c2, c3 = st.columns(3)

    question_count = c1.number_input(
        "📝 Number of Questions",
        min_value=1,
        max_value=100,
        value=10,
    )

    marks_per_question = c2.number_input(
        "🏅 Marks per Question",
        min_value=1,
        max_value=20,
        value=2,
    )

    duration_minutes = c3.number_input(
        "⏱ Duration (Minutes)",
        min_value=10,
        max_value=300,
        value=60,
    )

    question_types = tuple(
        st.multiselect(
            "Question Types",
            QUESTION_TYPES,
            default=["Multiple Choice"],
        )
    )

    difficulty = st.selectbox(
        "Difficulty",
        DIFFICULTY_LEVELS,
    )

    bloom_levels = tuple(
        st.multiselect(
            "Bloom's Taxonomy",
            BLOOM_LEVELS,
            default=["Understand", "Apply"],
        )
    )

    st.markdown("</div>", unsafe_allow_html=True)

    return GenerationRequest(
        question_types=question_types,
        question_count=int(question_count),
        marks_per_question=int(marks_per_question),
        total_marks=int(question_count) * int(marks_per_question),
        duration_minutes=int(duration_minutes),
        subject=subject,
        chapter=chapter,
        grade=grade,
        difficulty=difficulty,
        bloom_levels=bloom_levels,
    )


def render_generation_action(on_generate):

    st.write("")

    st.button(
        "🚀 Generate Question Paper",
        use_container_width=True,
        type="primary",
        on_click=on_generate,
    )

def render_progress(label: str, progress: float) -> None:
    """Render a labeled progress state during long-running workflows."""
    st.markdown(f"<span class='ec-status'>{label}</span>", unsafe_allow_html=True)
    st.progress(max(0.0, min(progress, 1.0)))


def render_question_paper(paper: QuestionPaper):

    st.markdown("## 📄 Generated Question Paper")

    st.caption(
        f"Questions: **{len(paper.questions)}** | Total Marks: **{paper.total_marks}**"
    )

    for question in paper.questions:

        st.markdown(
            f"""
<div class="ec-question">

<div class="ec-tag">
{question['type']} • {question['difficulty']} • {question['marks']} Marks
</div>

<strong>
Q{question['number']}. {question['question']}
</strong>

</div>
""",
            unsafe_allow_html=True,
        )

        if question.get("options"):

            for i, option in enumerate(question["options"]):

                st.write(f"**{chr(65+i)}.** {option}")
def render_export_controls(files):

    st.markdown(
        """
<div class="ec-export">

## 📥 Export Files

Download your generated paper in your preferred format.

</div>
""",
        unsafe_allow_html=True,
    )

    cols = st.columns(len(files))

    for col, (label, file_path) in zip(cols, files):

        path = Path(file_path)

        if path.exists():

            col.download_button(
                label=f"⬇ {label}",
                data=path.read_bytes(),
                file_name=path.name,
                use_container_width=True,
            )
def render_answer_key(answer_key: AnswerKey):

    st.markdown("## ✅ Answer Key")

    with st.expander(
        f"View {answer_key.covered_questions} Answers",
        expanded=False,
    ):

        for answer in answer_key.answers:

            st.markdown(
                f"""
<div class="ec-answer">

### Question {answer.number}

**Correct Answer**

{answer.correct_answer}

**Explanation**

{answer.explanation}

</div>
""",
                unsafe_allow_html=True,
            )

            st.markdown("**Marking Points**")

            for point in answer.marking_points:

                st.write("✔", point)