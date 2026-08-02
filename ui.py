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

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

:root{

--primary:#6366F1;
--primary-hover:#4F46E5;
--secondary:#06B6D4;
--success:#10B981;
--warning:#F59E0B;
--danger:#EF4444;

--bg:#07111F;
--bg2:#0F172A;
--card:rgba(255,255,255,.07);
--glass:rgba(255,255,255,.06);
--border:rgba(255,255,255,.10);

--text:#F8FAFC;
--muted:#CBD5E1;

}

html,
body,
[class*="css"]{

font-family:'Inter',sans-serif;

color:var(--text);

}

/* ---------------- App Background ---------------- */

.stApp{

background:

radial-gradient(circle at top left,
rgba(99,102,241,.20),
transparent 28%),

radial-gradient(circle at bottom right,
rgba(6,182,212,.15),
transparent 32%),

linear-gradient(
135deg,
#07111F,
#0F172A,
#111827
);

}

/* ---------------- Sidebar ---------------- */

[data-testid="stSidebar"]{

background:#091320;

border-right:1px solid rgba(255,255,255,.08);

}

[data-testid="stSidebar"] *{

color:white;

}

/* ---------------- Scrollbar ---------------- */

::-webkit-scrollbar{

width:8px;

}

::-webkit-scrollbar-thumb{

background:#6366F1;

border-radius:999px;

}

/* ---------------- Headings ---------------- */

.ec-eyebrow{

font-size:13px;

letter-spacing:2px;

font-weight:700;

color:#60A5FA;

text-transform:uppercase;

}

.ec-title{

font-size:54px;

font-weight:800;

margin:10px 0;

line-height:1.1;

color:white;

}

.ec-subtitle{

font-size:18px;

max-width:900px;

line-height:1.8;

color:#CBD5E1;

}

/* ---------------- Glass Panel ---------------- */

.ec-panel{

background:rgba(255,255,255,.07);

backdrop-filter:blur(24px);

border-radius:24px;

padding:30px;

border:1px solid rgba(255,255,255,.08);

box-shadow:

0 15px 40px rgba(0,0,0,.35);

margin-bottom:22px;

transition:.35s;

animation:fadeUp .5s ease;

}

.ec-panel:hover{

transform:translateY(-5px);

box-shadow:

0 25px 55px rgba(0,0,0,.45);

}

/* ---------------- Upload ---------------- */

[data-testid="stFileUploader"]{

background:rgba(255,255,255,.04);

border:2px dashed var(--primary);

border-radius:20px;

padding:25px;

transition:.35s;

}

[data-testid="stFileUploader"]:hover{

border-color:#06B6D4;

background:rgba(255,255,255,.07);

}

/* ---------------- Inputs ---------------- */

.stTextInput input,
.stNumberInput input{

background:white !important;

color:#111827 !important;

border-radius:14px !important;

padding:12px !important;

border:none !important;

font-weight:500;

}

div[data-baseweb="select"]{

background:white !important;

border-radius:14px !important;

}

div[data-baseweb="select"] *{

color:black !important;

}

/* ---------------- Buttons ---------------- */

.stButton>button{

width:100%;

height:58px;

border:none;

border-radius:16px;

font-size:17px;

font-weight:700;

background:linear-gradient(135deg,#6366F1,#8B5CF6);

color:white;

transition:.35s;

box-shadow:

0 12px 30px rgba(99,102,241,.35);

}

.stButton>button:hover{

transform:translateY(-4px);

box-shadow:

0 20px 45px rgba(99,102,241,.45);

}

.stDownloadButton>button{

width:100%;

height:50px;

border:none;

border-radius:14px;

font-weight:700;

background:linear-gradient(135deg,#14B8A6,#06B6D4);

color:white;

}

/* ---------------- Metrics ---------------- */

[data-testid="metric-container"]{

background:rgba(255,255,255,.06);

padding:20px;

border-radius:20px;

border:1px solid rgba(255,255,255,.08);

transition:.3s;

box-shadow:

0 8px 24px rgba(0,0,0,.25);

}

[data-testid="metric-container"]:hover{

transform:translateY(-5px);

background:rgba(255,255,255,.10);

}

[data-testid="metric-container"] label{

color:#CBD5E1 !important;

font-weight:600;

}

[data-testid="stMetricValue"]{

font-size:34px;

font-weight:800;

}

/* ---------------- Question Card ---------------- */

.ec-question{

background:rgba(255,255,255,.06);

border-left:5px solid #6366F1;

padding:24px;

margin:18px 0;

border-radius:18px;

transition:.3s;

box-shadow:

0 10px 25px rgba(0,0,0,.22);

animation:fadeUp .45s ease;

}

.ec-question:hover{

transform:translateY(-4px);

border-left-color:#06B6D4;

}

.ec-tag{

display:inline-block;

padding:6px 14px;

border-radius:999px;

background:linear-gradient(135deg,#6366F1,#8B5CF6);

font-size:12px;

font-weight:700;

color:white;

margin-bottom:12px;

}

/* ---------------- Answer Card ---------------- */

.ec-answer{

background:rgba(255,255,255,.05);

border-left:5px solid #10B981;

padding:22px;

border-radius:18px;

margin:18px 0;

animation:fadeUp .45s ease;

}

/* ---------------- Export ---------------- */

.ec-export{

background:rgba(255,255,255,.06);

padding:24px;

border-radius:18px;

border:1px solid rgba(255,255,255,.08);

margin-top:20px;

}

/* ---------------- Alerts ---------------- */

[data-testid="stAlert"],
[data-testid="stInfo"],
[data-testid="stSuccess"]{

border-radius:16px;

}

/* ---------------- Progress ---------------- */

.stProgress>div>div{

background:

linear-gradient(90deg,#6366F1,#06B6D4);

}

/* ---------------- Animations ---------------- */

@keyframes fadeUp{

from{

opacity:0;

transform:translateY(15px);

}

to{

opacity:1;

transform:translateY(0);

}

}

</style>
"""

def apply_theme() -> None:
    """Apply the ExamCraft visual system to the current Streamlit page."""
    st.markdown(APP_CSS, unsafe_allow_html=True)
def render_page_header():
    """Render the application header."""

    st.markdown("""
    <div style="padding:25px 0 10px 0;">
        <p class="ec-eyebrow">AI Powered Assessment Platform</p>
        <h1 class="ec-title">📘 ExamCraft AI</h1>
        <p class="ec-subtitle">
            Upload your study material and instantly generate
            AI-powered question papers and answer keys.
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar(active_page: str = "Create Paper") -> str:
    """Render the premium SaaS sidebar."""

    pages = {
        "🏠 Dashboard": "Dashboard",
        "📝 Create Paper": "Create Paper",
        "📚 Question Library": "Question Library",
        "📊 Analytics": "Analytics",
        "⚙️ Settings": "Settings",
    }

    default_index = list(pages.values()).index(active_page) if active_page in pages.values() else 1

    with st.sidebar:

        st.markdown(
            """
            <div style="text-align:center;padding:8px 0 18px 0;">
                <h1 style="margin-bottom:0;color:white;">
                    📘 ExamCraft AI
                </h1>
                <p style="margin-top:6px;color:#94A3B8;">
                    AI Assessment Platform
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected = st.radio(
            "Navigation",
            list(pages.keys()),
            index=default_index,
            label_visibility="collapsed",
        )

        st.divider()

        st.markdown("##### 🚀 AI Status")

        if settings.has_gemini_api_key:
            st.success("🟢 Gemini Connected")
        else:
            st.warning("🟡 Gemini API Required")

        st.markdown("##### ℹ️ Application")

        st.caption(f"Version {settings.app_version}")
        st.caption("Production Preview")

        st.divider()

        st.markdown(
            """
            <div style="font-size:13px;color:#94A3B8;">
            Built with ❤️ using
            <br>
            Streamlit • Gemini AI
            </div>
            """,
            unsafe_allow_html=True,
        )

    return pages[selected]

def render_document_summary(document: ProcessedDocument, uploaded: UploadedDocument | None = None) -> None:
    """Render extracted-document statistics."""
    st.subheader("📄 Document Summary")
    st.caption("Overview of the uploaded study material.")
    columns = st.columns(4)
    metrics = (
        ("Words", f"{document.stats.word_count:,}"),
        ("Pages", f"{document.stats.page_count:,}"),
        ("Reading time", format_reading_time(document.stats.estimated_reading_minutes)),
        ("File size", format_file_size(uploaded.size_bytes) if uploaded else "Ready"),
    )
    for column, (label, value) in zip(columns, metrics):
        column.metric(label, value)

def render_upload_panel():
    """Render the upload section."""

    st.markdown("<div class='ec-panel'>", unsafe_allow_html=True)

    st.subheader("📂 Upload Study Material")

    st.caption(
        "Upload your PDF, DOCX or TXT file to generate an AI-powered examination paper."
    )

    uploaded_file = st.file_uploader(
        "Supported formats: PDF • DOCX • TXT",
        type=list(settings.supported_extensions),
    )

    st.info(
        f"Maximum Upload Size: {settings.max_upload_size_mb} MB"
    )

    st.markdown("</div>", unsafe_allow_html=True)

    return uploaded_file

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