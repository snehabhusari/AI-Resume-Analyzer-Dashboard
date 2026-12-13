![Typing Header](https://readme-typing-svg.demolab.com?font=Fira+Code&size=26&pause=1000&color=2E9EF7&center=true&vCenter=true&width=750&lines=AI+Resume+Analyzer;Recruitment+Dashboard;ATS+Score+and+Role+Fit;JD+Skill+Gap+Detection)

# 📄 AI Resume Analyzer & Recruitment Dashboard

[![Live Demo](https://img.shields.io/static/v1?label=Live%20Demo&message=Open%20App&color=brightgreen&style=for-the-badge)](https://ai-resume-analyzer-dashboard-2.onrender.com/)
[![GitHub Repo](https://img.shields.io/static/v1?label=GitHub&message=Repository&color=181717&logo=github&style=for-the-badge)](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard)
[![Author](https://img.shields.io/static/v1?label=Author&message=Sneha%20Bhusari&color=blue&logo=github&style=for-the-badge)](https://github.com/snehabhusari)

> [!IMPORTANT]
> Try the deployed app here: [AI Resume Analyzer Live Demo](https://ai-resume-analyzer-dashboard-2.onrender.com/)

## 📚 Contents

1. [Overview](#-overview)
2. [Features](#-features)
3. [Pipeline](#-pipeline)
4. [Scoring](#-scoring)
5. [Stack](#-stack)
6. [Setup](#-setup)
7. [Structure](#-structure)
8. [Roadmap](#-roadmap)
9. [Author](#-author)

## 🔎 Overview

A Streamlit web app that reads PDF resumes, calculates an ATS score, measures role fit and compares skills with a target job description. It uses rule based text matching with RegEx and a curated skill list.

## ✨ Features

| Feature | What it does |
| :--- | :--- |
| 📑 **PDF Parsing** | Extracts text and page count from resumes up to 5 MB |
| 📬 **Candidate Details** | Detects name, email, Indian mobile number, degree and languages |
| 🎯 **Skill Matching** | Matches skills regardless of letter case and understands aliases such as JS and JavaScript |
| ✏️ **Editable Results** | Add or remove skills and languages, with scores updating instantly |
| 🧭 **Role Fit** | Compares your skills against five tech role profiles |
| 🧩 **JD Skill Gap** | Shows matched and missing skills for a pasted or uploaded job description |
| 🎤 **Interview Prep** | Suggests questions based on your skills |
| 💾 **Export** | Downloads JSON or CSV reports and saves results to SQLite |
| 📊 **Admin Analytics** | Shows screening records, role distribution and daily intake charts |
| 🔐 **Accounts** | Optional sign up and login with salted password hashing |
| 🎨 **Personalisation** | Three themes, English or Hinglish labels and an adjustable ATS threshold |

> [!TIP]
> Upload a text based PDF for the best results. Scanned image resumes may not contain readable text.

## ⚙️ Pipeline

```mermaid
flowchart TD
    A(["📤 Upload PDF Resume"]) ==> B["📑 Extract Text<br/>pdfminer3"]
    B ==> C["📬 Detect Candidate Details<br/>RegEx"]
    C ==> D["🎯 Match Skills and Aliases"]
    D ==> E{"Job description added?"}
    E == Yes ==> F["🧩 Find Matched and Missing Skills"]
    E == No ==> G["🧭 Role Fit Analysis"]
    F ==> G
    G ==> H["📈 ATS Score and Interview Questions"]
    H ==> I["💾 Export or Save to SQLite"]
    I ==> J["📊 Admin Analytics"]
```

## 📈 Scoring

| Check | Points |
| :--- | :--- |
| Email found | 10 |
| Phone number found | 10 |
| Key sections (education, project, skill, experience, certification) | 4 each |
| Detected skills | 2 each, up to 30 |
| Job description match | Up to 30 (full 30 when no JD is given) |

> [!NOTE]
> This score is an indicative estimate. Real hiring systems may evaluate resumes differently.

## 🛠️ Stack

| Technology | Purpose |
| :--- | :--- |
| **Python** | Core application logic |
| **Streamlit** | Web interface and charts |
| **Pdfminer3** | PDF text extraction |
| **Pandas** | Data handling and CSV export |
| **RegEx (`re`)** | Contact and skill matching |
| **SQLite** | Users and screening records |

## 🚀 Setup

> [!NOTE]
> You need Python 3.10 or newer, pip and Git.

1. Clone the repository

   ```bash
   git clone https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard.git
   ```

2. Open the project folder

   ```bash
   cd AI-Resume-Analyzer-Dashboard
   ```

3. Create a virtual environment

   ```bash
   python -m venv venv
   ```

4. Activate it

   ```bash
   # Windows
   venv\Scripts\activate

   # macOS or Linux
   source venv/bin/activate
   ```

5. Install dependencies

   ```bash
   pip install -r requirements.txt
   ```

6. Optional: enable the admin account by setting a strong password

   ```bash
   # Windows PowerShell
   $env:ADMIN_PASSWORD="your_strong_password"

   # macOS or Linux
   export ADMIN_PASSWORD="your_strong_password"
   ```

7. Run the app

   ```bash
   streamlit run app.py
   ```

8. Open `http://localhost:8501` in your browser and sign in as `admin` to view analytics

## 🗂️ Structure

```text
AI-Resume-Analyzer-Dashboard/
│
├── .streamlit/          Streamlit configuration
├── app.py               Main application
├── requirements.txt     Python dependencies
├── LICENSE              License details
└── README.md            Project documentation
```

## 🗺️ Roadmap

- [x] ATS score and role fit
- [x] Job description skill gap
- [x] JSON and CSV export
- [x] Admin analytics charts
- [x] Password hashing
- [ ] Learning recommendations for missing skills
- [ ] OCR support for scanned resumes
- [ ] Persistent cloud database

> [!WARNING]
> Resumes contain personal information. Upload only files you have permission to analyze. Saved records may be lost when the hosted app restarts.

## 👩‍💻 Author

**Sneha Bhusari**

[GitHub Profile](https://github.com/snehabhusari) • [Project Repository](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard) • [Live Demo](https://ai-resume-analyzer-dashboard-2.onrender.com/)

⭐ **If you find this project useful, please give the repository a star!**
