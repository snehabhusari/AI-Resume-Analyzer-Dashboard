```markdown
<div align="center">

# 🤖 AI Resume Analyzer & Recruitment Dashboard

**An automated ATS Resume Screening & Recruitment Intelligence platform built with Python & Streamlit.**

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Render-46E3B7?style=for-the-badge)](https://ai-resume-analyzer-dashboard-2.onrender.com/)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard/blob/main/LICENSE)

[View Live App](https://ai-resume-analyzer-dashboard-2.onrender.com/) · [Report Bug](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard/issues) · [Request Feature](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard/issues)

</div>

---

## 📌 Project Overview

Recruiters and hiring teams spend hours manually screening resumes. **AI Resume Analyzer & Recruitment Dashboard** automates candidate evaluation by parsing uploaded PDF resumes, extracting contact information and core technical skills, identifying missing industry-standard tools, and visualizing applicant insights through an interactive Admin Analytics Dashboard.

---

## ✨ Key Features

- 📄 **Dynamic PDF Text Parsing:** Automatically extracts raw text lines and computes total page counts directly from uploaded PDF resumes using `pdfminer3`.
- 🔍 **Contact Information Mining:** Uses Python Regular Expressions (`RegEx`) to accurately detect and extract email addresses and phone numbers.
- 🎯 **Case-Insensitive Skill Matching:** Scans resume content against core technical keywords (e.g., *Python, SQL, DSA, Java*) for fast candidate shortlisting.
- 🧠 **AI Skill Gap Evaluation:** Flags missing high-demand industry tools (such as *Docker, Kubernetes, AWS Cloud*) and suggests targeted upskilling paths.
- 📊 **Enterprise Admin Analytics:** Converts candidate screening metrics into live visual distributions using interactive Bar and Line charts.

---

## 🔄 System Architecture

```text
┌───────────────────┐     ┌─────────────────────────┐     ┌────────────────────────┐
│ Upload PDF Resume │ ──▶ │ Pdfminer3 Text Extraction│ ──▶ │ RegEx & Keyword Engine │
└───────────────────┘     └─────────────────────────┘     └────────────────────────┘
                                                                       │
┌───────────────────┐     ┌─────────────────────────┐                  ▼
│ Admin Analytics UI│ ◀── │ Pandas Data Aggregation │ ◀── ┌────────────────────────┐
└───────────────────┘     └─────────────────────────┘     │ Skill & Gap Evaluation │
                                                          └────────────────────────┘

```

---

## 🛠️ Tech Stack

| Component | Technology | Role in Project |
| --- | --- | --- |
| **Language** | Python | Core backend logic and string processing |
| **Frontend UI** | Streamlit | Interactive web interface and admin dashboard |
| **PDF Parser** | Pdfminer3 | Extracting text and page metadata from PDFs |
| **Data Processing** | Pandas | Structuring candidate metrics and analytics |
| **Pattern Matching** | RegEx (`re`) | Mining emails, phone numbers, and skills |

---

## 🚀 Interactive Setup & Usage Guide

1. **Clone the repository:**
```bash
git clone [https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard.git](https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard.git)
cd AI-Resume-Analyzer-Dashboard

```


2. **Create and activate a virtual environment (Recommended):**
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

```


3. **Install dependencies:**
```bash
pip install -r requirements.txt

```


4. **Run the Streamlit application:**
```bash
streamlit run app.py

```



1. Open the [Live Application](https://ai-resume-analyzer-dashboard-2.onrender.com/) or run it locally via `localhost:8501`.
2. **Candidate Mode:** Upload a resume in `.pdf` format to view extracted contact details, detected skills, and personalized skill-gap recommendations.
3. **Admin Dashboard Mode:** Switch to the Admin view to monitor candidate intake trends, skill distribution charts, and recruitment analytics.

---

## 📂 Repository Structure

```text
AI-Resume-Analyzer-Dashboard/
├── .streamlit/          # Streamlit theme and server configurations
├── app.py               # Main Streamlit application & analytics dashboard
├── requirements.txt     # Required Python libraries
├── LICENSE              # Project license
└── README.md            # Project documentation

```

---

## 🔮 Future Enhancements

* [ ] Multi-resume bulk upload and batch ranking support
* [ ] Job Description (JD) vs. Resume compatibility score percentage
* [ ] Exportable CSV/PDF recruitment reports for HR teams

---

## 👩‍💻 Author

**Sneha Bhusari**

*B.Tech in Computer Science & Engineering (CSE)*

```

```
