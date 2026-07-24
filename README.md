# ExamCraft AI

ExamCraft AI is a Streamlit application that turns uploaded study material into structured, classroom-ready question papers with Gemini-powered generation, answer keys, quality checks, and PDF/DOCX exports.

## Features

- PDF, DOCX, and TXT document upload
- Grounded question generation using Google Gemini
- Multiple Choice, Fill in the Blanks, True/False, Very Short Answer, Short Answer, Long Answer, Case Study, and HOTS questions
- Easy, Medium, Hard, and Mixed difficulty modes
- Bloom's Taxonomy controls
- Automatic answer keys, explanations, model answers, and marking points
- Duplicate-question and marks-consistency checks
- PDF and DOCX exports for papers and answer keys
- Document statistics and generation distributions
- Premium dark Streamlit interface with responsive layouts

## Requirements

- Python 3.12 or newer
- A Google Gemini API key
- Windows PowerShell, macOS/Linux shell, or an equivalent terminal

Python 3.14.3 and Streamlit 1.58.0 have been validated for this project.

## Installation

From the project root:

```powershell
py -m pip install -r requirements.txt
```

On macOS or Linux, use `python3` instead of `py`.

Create a local environment file from the safe template:

```powershell
Copy-Item .env.example .env
```

Open `.env` and set your Gemini credential:

```env
GOOGLE_API_KEY=your-real-gemini-api-key
```

Never commit `.env` or expose an API key in source code.

## Run the application

```powershell
py -m streamlit run app.py
```

Then open the local URL shown by Streamlit, normally:

```text
http://localhost:8501
```

## Project architecture

```text
.
|-- app.py                    Streamlit entry point and workflow orchestration
|-- config.py                 Environment-backed typed settings
|-- data_loader.py            Upload validation and secure persistence
|-- document_processor.py     PDF, DOCX, and TXT extraction/statistics
|-- prompts.py                Gemini prompt templates and output contracts
|-- ai_engine.py              Lazy Gemini service and JSON response parsing
|-- question_generator.py     Paper settings and question validation
|-- answer_generator.py       Answer-key generation and normalization
|-- report_generator.py       PDF and DOCX report exports
|-- ui.py                     Reusable Streamlit presentation components
|-- utils.py                  Logging, formatting, and dashboard helpers
|-- requirements.txt          Python dependencies
|-- .env.example              Safe environment configuration template
|-- assets/                   Static assets
|-- uploads/                  Persisted source documents
|-- outputs/                  Generated reports
|-- tests/                    Automated tests
```

## Workflow

1. Upload one study document.
2. Review the extracted source statistics.
3. Select subject, chapter, grade, question types, difficulty, Bloom levels, marks, and duration.
4. Generate the paper using grounded Gemini prompts.
5. Review the normalized question paper and answer key.
6. Download PDF or DOCX versions.

## Validation and tests

The modular services can be tested without a Gemini API key by injecting a fake model. Run the project test suite when tests are present:

```powershell
py -m pytest -q
```

Useful focused checks during development:

```powershell
py -c "import app; print('application import OK')"
py -m streamlit run app.py --server.headless true --server.port 8501
```

## Production notes

- Store `GOOGLE_API_KEY` in a managed secret store when deploying.
- Restrict upload size and file types at the application and reverse-proxy layers.
- Use a persistent, access-controlled storage strategy for uploads and generated files.
- Add authentication and per-user isolation before exposing the app to multiple institutions.
- Add request quotas, model observability, and retention policies for production traffic.
- Review generated papers before distributing them to students; AI output remains subject to educator approval.

## Deployment

The app can run on Streamlit Community Cloud or any environment capable of running Streamlit. Configure the environment variables through the deployment platform's secret manager and use:

```text
streamlit run app.py --server.headless true --server.port $PORT
```

The application currently uses local filesystem directories for uploads and exports. Replace those with object storage and a database before a horizontally scaled deployment.
