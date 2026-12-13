📄 AI Resume Analyzer & Recruitment Dashboard

Live Demo
GitHub Repo
Author

[!IMPORTANT]
Try the deployed app here: AI Resume Analyzer Live Demo

📚 Contents
Overview
Features
Pipeline
Stack
Setup
Structure
Roadmap
Author
🔎 Overview

AI Resume Analyzer is a Streamlit web app that reads PDF resumes, extracts contact details, matches technical skills and highlights missing industry tools. It also provides an admin dashboard to view candidate trends and skill distribution.

✨ Features
Feature	What it does
📑 Dynamic PDF Parsing	Extracts raw text lines and counts total pages using pdfminer3
📬 Contact Mining	Finds email addresses and phone numbers with Python RegEx
🎯 Skill Matching	Scans for core skills such as Python, SQL, DSA and Java, ignoring letter case
🧠 Skill Gap Evaluation	Flags missing tools such as Docker, Kubernetes and AWS Cloud, then recommends learning paths
📊 Admin Analytics	Shows candidate intake trends and skill distribution through interactive bar and line charts

[!TIP]
Upload a text based PDF for the best results. Scanned image resumes may not contain readable text.

⚙️ Pipeline
Yes
No
📤 Upload PDF Resume
📑 Extract Text and Page Count pdfminer3
📬 Extract Email and Phone RegEx
🎯 Match Core Skills Case Insensitive
Missing industry tools?
🧠 Flag Gaps and Recommend Upskilling
✅ Show Skill Profile
📊 Admin Analytics Dashboard
🛠️ Stack
Technology	Purpose
Python	Core application logic
Streamlit	Web interface and charts
Pdfminer3	PDF text extraction
Pandas	Data handling and analytics
RegEx (re)	Contact and pattern extraction
🚀 Setup

[!NOTE]
You need Python 3, pip and Git installed on your system.

Clone the repository
bash
git clone https://github.com/snehabhusari/AI-Resume-Analyzer-Dashboard.git
Open the project folder
bash
cd AI-Resume-Analyzer-Dashboard
Create a virtual environment
bash
python -m venv venv
Activate it
bash
# Windows
venv\Scripts\activate

# macOS or Linux
source venv/bin/activate
Install dependencies
bash
pip install -r requirements.txt
Run the app
bash
streamlit run app.py
Open http://localhost:8501 in your browser
🗂️ Structure
text
AI-Resume-Analyzer-Dashboard/
│
├── .streamlit/          Streamlit configuration
├── app.py               Main application
├── requirements.txt     Python dependencies
├── LICENSE              License details
└── README.md            Project documentation
🗺️ Roadmap
[x] PDF text parsing and page count
[x] Email and phone extraction
[x] Core skill matching
[x] Skill gap recommendations
[x] Admin analytics charts
[x] Deployment on Render
[ ] Job description match score
[ ] OCR support for scanned resumes
[ ] Downloadable analysis report
[ ] Secure admin login

[!WARNING]
Resumes contain personal information. Please upload only files that you have permission to analyze.

👩‍💻 Author

Sneha Bhusari

GitHub Profile • Project Repository • Live Demo

⭐ If you find this project useful, please give the repository a star!
