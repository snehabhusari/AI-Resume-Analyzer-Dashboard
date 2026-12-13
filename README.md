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
3. [Access](#-access)
4. [Pipeline](#-pipeline)
5. [Scoring](#-scoring)
6. [Stack](#-stack)
7. [Setup](#-setup)
8. [Structure](#-structure)
9. [Roadmap](#-roadmap)
10. [Author](#-author)

## 🔎 Overview

A Streamlit web app that reads PDF resumes, calculates an ATS score, measures role fit and compares skills with a target job description. It uses rule based text matching with RegEx and a curated skill list.

## ✨ Features

### 🎯 Analysis

| Feature | What it does |
| :--- | :--- |
| 📑 **PDF Parsing** | Extracts text and page count from resumes up to 5 MB |
| 📬 **Candidate Details** | Detects name, email, Indian mobile number, degree and languages |
| 🧠 **Skill Matching** | Ignores letter case and understands aliases such as JS and JavaScript |
| 🧩 **JD Match Score** | Accepts pasted text or a PDF/TXT upload, then shows match percentage, matched skills and missing skills (N/A without a recognizable JD) |
| 🧭 **Role Fit** | Compares skills against five tech role profiles |
| 🎤 **Tailored Interview Questions** | Generates questions from JD matched skills, or your detected skills |

### ⚙️ Workspace & Language

| Setting | Options |
| :--- | :--- |
| 🎨 **Theme Switcher** | Ocean Light, Royal Lavender or Midnight Slate |
| 🌐 **Interface Language** | English or Hinglish labels |
| 🎚️ **ATS Shortlist Threshold** | Slider from 50% to 95% in steps of 5 (default 70%) |

### 💾 Data & Access

| Feature | What it does |
| :--- | :--- |
| 🔐 **Login & Sign Up** | Required to use the app, see [Access](#-access) |
| 🗄️ **SQLite Persistence** | Saves analysis records and shows each user their own history |
| ✏️ **Editable Results** | Add or remove skills and languages to recalculate scores |
| 📤 **Export** | Download JSON or CSV reports |
| 📊 **Admin Analytics** | View records, role distribution and daily intake charts |

> [!TIP]
> Upload a text based PDF for the best results. Scanned image resumes may not contain readable text.

## 🔐 Access

You must **Sign Up** or **Log In** on the main screen before using the Resume Analyzer. Guests cannot access the dashboard.

1. Create an account on the **Sign Up** view.
2. The app switches to **Login** with a success message and your username filled in.
3. Enter your password and click **Sign In**. The page refreshes instantly.
4. Use **Logout** in the sidebar to end your session.

Passwords are stored as salted hashes using `hashlib` PBKDF2 HMAC SHA256.

### 👤 Personal Dashboard

* Your **Username**, **Email** and **Role** appear in the sidebar profile and the main dashboard banner.
* The banner lists your own saved ATS analysis history from `analysis_logs`, filtered by username.
* Records appear after you click the save button on the export tab.
* **Admin** accounts can also open Admin Analytics to view all screening records, role distribution and daily intake charts.

## ⚙️ Pipeline

```mermaid
flowchart TD
    L(["🔐 Login or Sign Up"]) ==> A["📤 Upload PDF Resume"]
    A ==> B["📑 Extract Text<br/>pdfminer3"]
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

8. Open `http://localhost:8501` in your browser and sign up or log in (use `admin` to view analytics)

> [!CAUTION]
> User accounts and analysis logs are stored in a local SQLite database (`sqlite3`). On ephemeral cloud containers such as the Render free tier, this data resets on redeployment, restart or idle spin down.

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

**Completed**

- [x] ATS score and role fit
- [x] JD Match Score with pasted text or PDF/TXT upload
- [x] SQLite storage for user analysis records
- [x] Theme and language settings
- [x] ATS Shortlist Threshold slider
- [x] Tailored Interview Questions
- [x] Login, password hashing and Admin Analytics
- [x] JSON and CSV export

**Future**

- [ ] Learning recommendations for missing skills
- [ ] OCR support for scanned resumes
- [ ] Persistent cloud database

> [!WARNING]
> Resumes contain personal information. Upload only files you have permission to analyze.

## 👩‍💻 Author

**Sneha Bhusari**

[GitHub Profile](https://github.com/snehabhusari) • [Project Repository](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard) • [Live Demo](https://ai-resume-analyzer-dashboard-2.onrender.com/)

⭐ **If you find this project useful, please give the repository a star!**
