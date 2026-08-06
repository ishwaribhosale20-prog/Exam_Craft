"""Streamlit entry point for the ExamCraft AI application."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import streamlit as st
from ui_auth import auth_page
from ai_engine import AIEngine, AIEngineError
from answer_generator import AnswerKey, generate_answer_key
from config import settings
from database.paper_db import save_paper
from data_loader import UploadValidationError, save_uploaded_file
from document_processor import DocumentProcessingError, ProcessedDocument, process_document
from question_generator import QuestionGenerationError, QuestionPaper, generate_question_paper
from report_generator import (
    export_answer_key_docx,
    export_answer_key_pdf,
    export_question_paper_docx,
    export_question_paper_pdf,
)
from ui import (
    apply_theme,
    render_answer_key,
    render_document_summary,
    render_export_controls,
    render_footer,
    render_generation_action,
    render_page_header,
    render_progress,
    render_question_paper,
    render_settings_panel,
    render_sidebar,
    render_upload_panel,
)
from utils import configure_logging, get_logger


configure_logging()
LOGGER = get_logger(__name__)

st.set_page_config(
    page_title="ExamCraft AI",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_state() -> None:
    """Initialize session state keys used by the application workflow."""
    defaults: dict[str, Any] = {
        "logged_in": False,
        "user": None,

        "uploaded_signature": None,
        "uploaded_document": None,
        "processed_document": None,
        "question_paper": None,
        "answer_key": None,
        "export_files": [],
        "generation_error": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _handle_upload(uploaded_file: Any) -> None:
    """Persist and process a new upload only when its signature changes."""
    signature = (uploaded_file.name, uploaded_file.size)
    if signature == st.session_state.uploaded_signature:
        return

    try:
        with st.spinner("Reading study material..."):
            uploaded_document = save_uploaded_file(uploaded_file)
            processed_document = process_document(uploaded_document.stored_path)
        st.session_state.uploaded_signature = signature
        st.session_state.uploaded_document = uploaded_document
        st.session_state.processed_document = processed_document
        st.session_state.question_paper = None
        st.session_state.answer_key = None
        st.session_state.export_files = []
        st.session_state.generation_error = None
    except (UploadValidationError, DocumentProcessingError) as error:
        st.session_state.generation_error = str(error)
        st.session_state.uploaded_signature = None


def _generate_paper(request: Any) -> None:
    """Generate and export a paper from the current processed document."""
    processed_document: ProcessedDocument | None = st.session_state.processed_document
    if processed_document is None:
        st.session_state.generation_error = "Upload study material before generating a paper."
        return

    try:
        with st.spinner("Designing a balanced examination paper..."):
            render_progress("Extracting grounded concepts", 0.25)
            paper = generate_question_paper(processed_document.text, request, AIEngine())
            render_progress("Generating answer guidance", 0.68)
            answer_key = generate_answer_key(paper, AIEngine())
            render_progress("Preparing export files", 0.9)

            metadata = {
                "subject": request.subject,
                "chapter": request.chapter,
                "grade": request.grade,
                "duration_minutes": request.duration_minutes,
                "total_marks": paper.total_marks,
            }

            output_dir = settings.output_dir

            files = [
                ("Question paper PDF", export_question_paper_pdf(paper, metadata, output_dir)),
                ("Answer key PDF", export_answer_key_pdf(answer_key, metadata, output_dir)),
                ("Question paper DOCX", export_question_paper_docx(paper, metadata, output_dir)),
                ("Answer key DOCX", export_answer_key_docx(answer_key, metadata, output_dir)),
            ]

        try:
            result = save_paper(
                st.session_state.user,
                request,
                paper,
            )

            st.success("✅ Paper saved to database")
            st.write(result)

        except Exception as e:
            st.error(e)
        st.session_state.question_paper = paper
        st.session_state.answer_key = answer_key
        st.session_state.export_files = files
        st.session_state.generation_error = None
        

    except (AIEngineError, QuestionGenerationError, OSError) as error:
        LOGGER.exception("Paper generation failed")
        st.session_state.generation_error = str(error)


def _render_create_page() -> None:
    """Render the primary paper-creation workflow."""
    render_page_header()
    uploaded_file = render_upload_panel()
    if uploaded_file is not None:
        _handle_upload(uploaded_file)

    processed_document: ProcessedDocument | None = st.session_state.processed_document
    if processed_document is not None:
        render_document_summary(processed_document, st.session_state.uploaded_document)
        request = render_settings_panel()
        if not settings.has_gemini_api_key:
            st.info("Add GOOGLE_API_KEY to your .env file to enable Gemini generation.")
        render_generation_action(lambda: _generate_paper(request))

    error = st.session_state.generation_error
    if error:
        st.error(error)

    paper: QuestionPaper | None = st.session_state.question_paper
    answer_key: AnswerKey | None = st.session_state.answer_key
    if paper is not None:
        render_question_paper(paper)
    if answer_key is not None:
        render_answer_key(answer_key)
    if st.session_state.export_files:
        render_export_controls(st.session_state.export_files)
    


def _render_secondary_page(page: str) -> None:
    """Render a restrained placeholder for secondary navigation views."""
    st.markdown(f"<div class='ec-eyebrow'>Workspace / {page}</div>", unsafe_allow_html=True)
    st.markdown(f"<h1 class='ec-title'>{page}</h1>", unsafe_allow_html=True)
    st.info("This workspace view will become available after the first generated paper is created.")


def main() -> None:
    """Run the Streamlit application."""

    _init_state()

    apply_theme()


    # Show login page if user is not authenticated
    if not st.session_state.get("logged_in", False):
        auth_page()
        return

    # Sidebar after login
    
    st.sidebar.success("🟢 Logged In")
    st.sidebar.write(f"👤 {st.session_state.user}")

    if st.sidebar.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.user = None
        st.rerun()

    page = render_sidebar()

    if page == "Create Paper":
        _render_create_page()
    else:
        _render_secondary_page(page)
    render_footer()

if __name__ == "__main__":

    main()
