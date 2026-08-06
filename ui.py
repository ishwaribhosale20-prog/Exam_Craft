"""Reusable Streamlit presentation components for ExamCraft AI."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from answer_generator import AnswerKey
from config import settings
from data_loader import UploadedDocument
from document_processor import ProcessedDocument
from prompts import (
    BLOOM_LEVELS,
    DIFFICULTY_LEVELS,
    QUESTION_TYPES,
    GenerationRequest,
)
from question_generator import QuestionPaper
from utils import (
    format_file_size,
    format_reading_time,
)

# ==========================================================
# Premium Light Theme
# ==========================================================

APP_CSS = """
<style>

/* ---------- Fonts ---------- */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html,
body,
[class*="css"]{

font-family:'Inter',sans-serif;

}

/* ---------- Background ---------- */

.stApp{

background:
linear-gradient(
180deg,
#FFFDF6 0%,
#FFF8E7 45%,
#FFFFFF 100%
);

color:#1E293B;

}

/* ---------- Sidebar ---------- */

[data-testid="stSidebar"]{

background:#FFF8E7;

border-right:1px solid #ECECEC;

}

[data-testid="stSidebar"] *{

color:#1E293B;

}

/* ---------- Main Container ---------- */

.block-container{

padding-top:2rem;
padding-bottom:2rem;
max-width:1200px;

}

/* ---------- Panels ---------- */

.ec-panel{

background:white;

border-radius:22px;

padding:30px;

border:1px solid #ECECEC;

box-shadow:
0 10px 30px rgba(15,23,42,.06);

margin-bottom:25px;

}

/* ---------- Hero ---------- */

.ec-eyebrow{

font-size:13px;

font-weight:700;

letter-spacing:2px;

text-transform:uppercase;

color:#6366F1;

margin-bottom:10px;

}

.ec-title{

font-size:48px;

font-weight:800;

line-height:1.15;

color:#1E293B;

margin-bottom:15px;

}

.ec-subtitle{

font-size:18px;

line-height:1.8;

color:#64748B;

max-width:850px;

}

/* ---------- Upload ---------- */

[data-testid="stFileUploader"]{

background:#FFFDF7;

border:2px dashed #6366F1;

border-radius:18px;

padding:20px;

}

/* ---------- Inputs ---------- */

.stTextInput input,
.stNumberInput input{

background:white !important;

color:#1E293B !important;

border-radius:12px !important;

border:1px solid #D6D6D6 !important;

}

div[data-baseweb="select"]{

background:white !important;

border-radius:12px;

border:1px solid #D6D6D6;

}

/* ---------- Buttons ---------- */

.stButton>button{

width:100%;

height:55px;

border:none;

border-radius:14px;

font-weight:700;

font-size:16px;

background:linear-gradient(
135deg,
#6366F1,
#4F46E5
);

color:white;

transition:.25s;

}

.stButton>button:hover{

transform:translateY(-2px);

box-shadow:
0 10px 20px rgba(99,102,241,.25);

}

/* ---------- Download ---------- */

.stDownloadButton>button{

width:100%;

height:48px;

border:none;

border-radius:12px;

background:#10B981;

color:white;

font-weight:700;

}

/* ---------- Metrics ---------- */

[data-testid="metric-container"]{

background:white;

border:1px solid #ECECEC;

border-radius:18px;

padding:18px;

box-shadow:
0 8px 20px rgba(15,23,42,.05);

}

/* ---------- Progress ---------- */

.stProgress>div>div{

background:#6366F1;

}

/* ---------- Scrollbar ---------- */

::-webkit-scrollbar{

width:8px;

}

::-webkit-scrollbar-thumb{

background:#6366F1;

border-radius:999px;

}

</style>
"""

# ==========================================================
# Theme
# ==========================================================

def apply_theme() -> None:
    """Apply ExamCraft light theme."""
    st.markdown(APP_CSS, unsafe_allow_html=True)


# ==========================================================
# Hero Header
# ==========================================================

def render_page_header() -> None:
    """Top hero section."""

    st.markdown(
        """
<div class="ec-panel">

<div class="ec-eyebrow">
AI Assessment Platform
</div>

<div class="ec-title">
Create Professional Question Papers with AI
</div>

<div class="ec-subtitle">
Upload your study material and let ExamCraft AI generate professional
question papers, answer keys and export-ready PDF/DOCX files in seconds.
</div>

</div>
""",
        unsafe_allow_html=True,
    )


# ==========================================================
# Sidebar
# ==========================================================

def render_sidebar(active_page: str = "Create Paper") -> str:

    pages = {
        "🏠 Dashboard": "Dashboard",
        "📝 Create Paper": "Create Paper",
        "📚 Question Library": "Question Library",
        "📊 Analytics": "Analytics",
        "⚙️ Settings": "Settings",
    }

    index = (
        list(pages.values()).index(active_page)
        if active_page in pages.values()
        else 1
    )

    with st.sidebar:

        st.markdown("## 📘 ExamCraft AI")

        st.caption("AI Assessment Platform")

        selected = st.radio(
            "",
            list(pages.keys()),
            index=index,
            label_visibility="collapsed",
        )

        st.divider()

        st.subheader("AI Status")

        if settings.has_gemini_api_key:
            st.success("🟢 Gemini Connected")
        else:
            st.warning("🟡 Gemini API Required")

        st.divider()

        st.caption(f"Version {settings.app_version}")
        st.caption("Production Edition")

    return pages[selected]
# ==========================================================
# Upload Panel
# ==========================================================

def render_upload_panel():
    """Render upload section."""

    st.markdown("<div class='ec-panel'>", unsafe_allow_html=True)

    st.subheader("📂 Upload Study Material")

    st.caption(
        "Upload a PDF, DOCX or TXT document to generate a professional examination paper."
    )

    uploaded_file = st.file_uploader(
        "Choose File",
        type=list(settings.supported_extensions),
    )

    st.info(
        f"Maximum Upload Size: {settings.max_upload_size_mb} MB"
    )

    st.markdown("</div>", unsafe_allow_html=True)

    return uploaded_file


# ==========================================================
# Document Summary
# ==========================================================

def render_document_summary(
    document: ProcessedDocument,
    uploaded: UploadedDocument | None = None,
) -> None:
    """Display uploaded document statistics."""

    st.markdown("<div class='ec-panel'>", unsafe_allow_html=True)

    st.subheader("📄 Document Summary")

    st.caption(
        "Overview of the uploaded study material."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Words",
        f"{document.stats.word_count:,}",
    )

    col2.metric(
        "Pages",
        f"{document.stats.page_count:,}",
    )

    col3.metric(
        "Reading Time",
        format_reading_time(
            document.stats.estimated_reading_minutes
        ),
    )

    col4.metric(
        "File Size",
        format_file_size(uploaded.size_bytes)
        if uploaded
        else "Ready",
    )

    st.markdown("</div>", unsafe_allow_html=True)


# ==========================================================
# Assessment Settings
# ==========================================================

def render_settings_panel() -> GenerationRequest:
    """Render assessment configuration."""

    st.markdown("<div class='ec-panel'>", unsafe_allow_html=True)

    st.subheader("⚙ Assessment Settings")

    st.caption(
        "Customize the examination paper before generation."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    subject = col1.text_input(
        "📘 Subject"
    )

    chapter = col2.text_input(
        "📖 Chapter"
    )

    grade = col3.text_input(
        "🎓 Grade / Class"
    )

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

    st.divider()

    question_types = tuple(
        st.multiselect(
            "Question Types",
            QUESTION_TYPES,
            default=["Multiple Choice"],
        )
    )

    difficulty = st.selectbox(
        "Difficulty Level",
        DIFFICULTY_LEVELS,
    )

    bloom_levels = tuple(
        st.multiselect(
            "Bloom's Taxonomy",
            BLOOM_LEVELS,
            default=[
                "Understand",
                "Apply",
            ],
        )
    )

    st.markdown("</div>", unsafe_allow_html=True)

    return GenerationRequest(
        question_types=question_types,
        question_count=int(question_count),
        marks_per_question=int(marks_per_question),
        total_marks=int(question_count)
        * int(marks_per_question),
        duration_minutes=int(duration_minutes),
        subject=subject,
        chapter=chapter,
        grade=grade,
        difficulty=difficulty,
        bloom_levels=bloom_levels,
    )


# ==========================================================
# Generate Button
# ==========================================================

def render_generation_action(
    on_generate,
) -> None:
    """Render Generate button."""

    st.button(
        "🚀 Generate Question Paper",
        use_container_width=True,
        type="primary",
        on_click=on_generate,
    )


# ==========================================================
# Progress
# ==========================================================

def render_progress(
    label: str,
    progress: float,
) -> None:
    """Render progress indicator."""

    st.write(f"**{label}**")

    st.progress(
        max(
            0.0,
            min(progress, 1.0),
        )
    )
# ==========================================================
# Question Paper
# ==========================================================

def render_question_paper(
    paper: QuestionPaper,
) ->None:
    """Render generated question paper."""

    st.markdown("## 📄 Generated Question Paper")

    st.caption(
        f"{len(paper.questions)} Questions • Total Marks: {paper.total_marks}"
    )

    for question in paper.questions:

        st.markdown(
            f"""
<div class="ec-panel">

<div style="
display:flex;
justify-content:space-between;
align-items:center;
margin-bottom:15px;
flex-wrap:wrap;
">

<div style="
background:#EEF2FF;
color:#4338CA;
padding:6px 14px;
border-radius:999px;
font-size:13px;
font-weight:700;
">

{question["type"]}

</div>

<div style="
color:#64748B;
font-size:14px;
font-weight:600;
">

{question["difficulty"]} • {question["marks"]} Marks

</div>

</div>

<h4 style="
color:#1E293B;
margin-bottom:18px;
">

Q{question["number"]}. {question["question"]}

</h4>

</div>
""",
            unsafe_allow_html=True,
        )

        if question.get("options"):

            for i, option in enumerate(question["options"]):

                st.write(
                    f"**{chr(65+i)}.** {option}"
                )


# ==========================================================
# Answer Key
# ==========================================================

def render_answer_key(
    answer_key: AnswerKey,
)->None:
    """Render answer key."""

    st.markdown("## ✅ Answer Key")

    with st.expander(
        f"View {answer_key.covered_questions} Answers",
        expanded=False,
    ):

        for answer in answer_key.answers:

            st.markdown(
                f"""
<div class="ec-panel">

<h4 style="color:#1E293B;">

Question {answer.number}

</h4>

<p>

<b>Correct Answer</b>

</p>

<p style="
color:#059669;
font-weight:600;
">

{answer.correct_answer}

</p>

<hr>

<p>

<b>Explanation</b>

</p>

<p style="
color:#475569;
">

{answer.explanation}

</p>

</div>
""",
                unsafe_allow_html=True,
            )

            if answer.marking_points:

                st.markdown("**Marking Points**")

                for point in answer.marking_points:

                    st.write("✔", point)


# ==========================================================
# Export Controls
# ==========================================================

def render_export_controls(
    files,
)->None:
    """Render export download buttons."""

    st.markdown("## 📥 Export Files")

    st.caption(
        "Download your generated files."
    )

    cols = st.columns(len(files))

    for col, (label, file_path) in zip(cols, files):

        path = Path(file_path)

        if path.exists():

            with col:

                st.download_button(
                    label=f"⬇ {label}",
                    data=path.read_bytes(),
                    file_name=path.name,
                    use_container_width=True,
                )


# ==========================================================
# Footer
# ==========================================================

def render_footer()->None:
    """Application footer."""

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        """
<div style="
text-align:center;
padding:25px;
color:#64748B;
font-size:14px;
">

<hr style="border:1px solid #E5E7EB;">

<p>

📘 <b>ExamCraft AI</b>

</p>

<p>

Generate Professional AI Question Papers in Seconds

</p>

<p>

Built with ❤️ using Streamlit & Google Gemini

</p>

</div>
""",
        unsafe_allow_html=True,
    )