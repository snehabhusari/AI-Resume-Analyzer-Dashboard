![Typing Header](https://readme-typing-svg.demolab.com?font=Fira+Code&size=26&pause=1000&color=2E9EF7&center=true&vCenter=true&width=750&lines=AI+Resume+Analyzer;Recruitment+Dashboard;Parse+Resumes.+Find+Skill+Gaps.;Built+with+Python+and+Streamlit)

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
4. [Stack](#-stack)
5. [Setup](#-setup)
6. [Structure](#-structure)
7. [Roadmap](#-roadmap)
8. [Author](#-author)

## 🔎 Overview

**AI Resume Analyzer** is a Streamlit web app that reads PDF resumes, extracts contact details, matches technical skills and highlights missing industry tools. It also provides an admin dashboard to view candidate trends and skill distribution.

## ✨ Features

| Feature | What it does |
| :--- | :--- |
| 📑 **Dynamic PDF Parsing** | Extracts raw text lines and counts total pages using `pdfminer3` |
| 📬 **Contact Mining** | Finds email addresses and phone numbers with Python RegEx |
| 🎯 **Skill Matching** | Scans for core skills such as Python, SQL, DSA and Java, ignoring letter case |
| 🧠 **Skill Gap Evaluation** | Flags missing tools such as Docker, Kubernetes and AWS Cloud, then recommends learning paths |
| 📊 **Admin Analytics** | Shows candidate intake trends and skill distribution through interactive bar and line charts |

> [!TIP]
> Upload a text based PDF for the best results. Scanned image resumes may not contain readable text.

## ⚙️ Pipeline

```mermaid
flowchart TD
    A(["📤 Upload PDF Resume"]) ==> B["📑 Extract Text and Page Count<br/>pdfminer3"]
    B ==> C["📬 Extract Email and Phone<br/>RegEx"]
    C ==> D["🎯 Match Core Skills<br/>Case Insensitive"]
    D ==> E{"Missing industry tools?"}
    E == Yes ==> F["🧠 Flag Gaps and Recommend Upskilling"]
    E == No ==> G["✅ Show Skill Profile"]
    F ==> H["📊 Admin Analytics Dashboard"]
    G ==> H
```

## 🛠️ Stack

| Technology | Purpose |
| :--- | :--- |
| **Python** | Core application logic |
| **Streamlit** | Web interface and charts |
| **Pdfminer3** | PDF text extraction |
| **Pandas** | Data handling and analytics |
| **RegEx (`re`)** | Contact and pattern extraction |

## 🚀 Setup

> [!NOTE]
> You need Python 3, pip and Git installed on your system.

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

6. Run the app

   ```bash
   streamlit run app.py
   ```

7. Open `http://localhost:8501` in your browser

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

- [x] PDF text parsing and page count
- [x] Email and phone extraction
- [x] Core skill matching
- [x] Skill gap recommendations
- [x] Admin analytics charts
- [x] Deployment on Render
- [ ] Job description match score
- [ ] OCR support for scanned resumes
- [ ] Downloadable analysis report
- [ ] Secure admin login

> [!WARNING]
> Resumes contain personal information. Please upload only files that you have permission to analyze.

## 👩‍💻 Author

**Sneha Bhusari**

[GitHub Profile](https://github.com/snehabhusari) • [Project Repository](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard) • [Live Demo](https://ai-resume-analyzer-dashboard-2.onrender.com/)

⭐ **If you find this project useful, please give the repository a star!**
