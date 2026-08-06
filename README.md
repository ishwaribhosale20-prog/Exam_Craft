# 📘 ExamCraft AI

> **AI-Powered Question Paper Generator using Google Gemini, Streamlit & Supabase**

ExamCraft AI is an intelligent web application that automatically generates high-quality question papers and answer keys from uploaded study material using Google's Gemini AI. It supports multiple document formats, user authentication, cloud deployment, and export to PDF/DOCX.

🌐 **Live Demo:** https://examcraft-ai123.streamlit.app/

---

# ✨ Features

- 🤖 AI-powered Question Paper Generation
- 📝 AI-generated Answer Key with Explanations
- 📄 Upload PDF, DOCX and TXT study material
- 🔐 Secure User Authentication (Supabase)
- ☁️ Cloud Database Integration
- 📑 Export Question Papers to PDF
- 📘 Export Question Papers to DOCX
- 📖 Export Answer Keys to PDF
- 📕 Export Answer Keys to DOCX
- 📊 Document Analysis
- 🎨 Modern Streamlit Interface
- 🌙 Clean Professional UI
- 👤 Multi-user Support
- ⚡ Powered by Google Gemini 2.5 Flash

---

# 🚀 Live Demo

### 🌐 Application

https://examcraft-ai123.streamlit.app/

### 💻 GitHub Repository

https://github.com/ishwaribhosale20-prog/Exam_Craft

---

# 🛠 Tech Stack

## Frontend

- Streamlit

## Backend

- Python

## AI

- Google Gemini 2.5 Flash
- LangChain

## Database

- Supabase

## Document Processing

- PyMuPDF
- python-docx

## Export

- ReportLab
- python-docx

## Retrieval

- FAISS

---

# 📂 Project Structure

```text
ExamCraft_AI/
│
├── app.py
├── ai_engine.py
├── answer_generator.py
├── question_generator.py
├── document_processor.py
├── data_loader.py
├── report_generator.py
├── ui.py
├── ui_auth.py
├── config.py
│
├── database/
│   ├── paper_db.py
│   └── supabase_client.py
│
├── outputs/
├── uploads/
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

# ⚙️ Installation

Clone the repository

```bash
git clone https://github.com/ishwaribhosale20-prog/Exam_Craft.git
```

Move into the project

```bash
cd Exam_Craft
```

Create a virtual environment

```bash
python -m venv .venv
```

Activate it

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
streamlit run app.py
```

---

# 🔑 Environment Variables

Create a `.env` file in the project root.

```env
GOOGLE_API_KEY=YOUR_API_KEY
SUPABASE_URL=YOUR_SUPABASE_URL
SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_KEY
GEMINI_MODEL=gemini-2.5-flash
```

---

# 📄 Supported File Types

- PDF
- DOCX
- TXT

---

# 📤 Export Options

- PDF Question Paper
- DOCX Question Paper
- PDF Answer Key
- DOCX Answer Key

---

# 📸 Screenshots

> Add screenshots here after capturing the application.

### Login

```
screenshots/login.png
```

### Dashboard

```
screenshots/dashboard.png
```

### Generated Question Paper

```
screenshots/question-paper.png
```

### Answer Key

```
screenshots/answer-key.png
```

---

# 🔒 Authentication

Authentication is handled using **Supabase Auth**.

Features include:

- User Registration
- Secure Login
- Session Management
- Logout

---

# 🧠 AI Workflow

```text
Upload Document
        │
        ▼
Document Processing
        │
        ▼
Text Extraction
        │
        ▼
Google Gemini
        │
        ▼
Question Generation
        │
        ▼
Answer Key Generation
        │
        ▼
PDF / DOCX Export
```

---

# 🎯 Future Improvements

- GitHub Actions CI/CD
- Admin Dashboard
- Analytics Dashboard
- Question Difficulty Analysis
- Bloom's Taxonomy Support
- Multiple AI Model Support
- Subject Templates
- OCR for Image-based PDFs

---

# 👩‍💻 Author

**Ishwari Bhosale**

Artificial Intelligence & Machine Learning Engineer

GitHub

https://github.com/ishwaribhosale20-prog

LinkedIn

https://www.linkedin.com/in/ishwaribhosale?utm_source=share_via&utm_content=profile&utm_medium=member_android



Portfolio

https://ishwaribhosale.tiiny.site/
---

# ⭐ Support

If you found this project useful, consider giving it a ⭐ on GitHub.

---

# 📜 License

This project is licensed under the MIT License.