import hashlib
import io
import re
import sqlite3
import time
from datetime import datetime
import pandas as pd
from pdfminer3.converter import TextConverter
from pdfminer3.layout import LAParams
from pdfminer3.pdfinterp import PDFPageInterpreter, PDFResourceManager
from pdfminer3.pdfpage import PDFPage
import streamlit as st
from streamlit_tags import st_tags

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🤖",
    layout="wide",
)

DB_FILE = "resume_analyzer.db"

UI_TEXT = {
    "English": {
        "hero_subtitle": "Mode",
        "threshold_label": "Target ATS",
        "upload_heading": "Upload Resume & Target Job Description",
        "upload_resume": "1. Upload Resume (PDF)",
        "jd_option": "2. Target Job Description (Optional)",
        "jd_paste_label": "Paste Job Description",
        "jd_paste_placeholder": "e.g., Looking for Python, SQL, React, REST API, Git...",
        "jd_file_label": "Upload JD (PDF or TXT)",
        "empty_pdf_err": "Could not extract text from this PDF. Please upload a text-based PDF.",
        "analysis_ready": "Analysis ready for **{name}** — Top Role Match: **{role} ({score}%)**",
        "tab1": "Overview & Role Fit",
        "tab2": "Skills & Languages",
        "tab3": "Workflow & Export",
        "tab4": "Interview Prep",
        "candidate_details": "Candidate Details",
        "threshold_status": "Threshold Status",
        "role_breakdown": "Role Match Breakdown",
        "detected_skills": "Detected Skills",
        "detected_languages": "Detected Languages",
        "jd_gap": "JD Skill Gap",
        "hiring_sim": "Hiring Stage Simulation",
        "export_report": "Export Report",
        "learning_res": "Learning Resources",
        "feedback_sub": "Your feedback ({score}/5) has been recorded, {name}.",
        "feedback_warn": "Please enter both your name and comments.",
    },
    "Hinglish": {
        "hero_subtitle": "Mode",
        "threshold_label": "Target ATS",
        "upload_heading": "Resume aur Target Job Description Upload Karein",
        "upload_resume": "1. Resume Upload Karein (PDF)",
        "jd_option": "2. Target Job Description (Optional)",
        "jd_paste_label": "Job Description Paste Karein",
        "jd_paste_placeholder": "Jaise: Python, SQL, React, REST API, Git...",
        "jd_file_label": "JD Upload Karein (PDF ya TXT)",
        "empty_pdf_err": "Is PDF se text extract nahi ho paaya. Kripya text-based PDF upload karein.",
        "analysis_ready": "**{name}** ke liye analysis taiyaar hai — Top Role Match: **{role} ({score}%)**",
        "tab1": "Overview & Role Fit",
        "tab2": "Skills & Languages",
        "tab3": "Workflow & Export",
        "tab4": "Interview Prep",
        "candidate_details": "Candidate Details",
        "threshold_status": "Threshold Status",
        "role_breakdown": "Role Match Breakdown",
        "detected_skills": "Detected Skills",
        "detected_languages": "Detected Languages",
        "jd_gap": "JD Skill Gap",
        "hiring_sim": "Hiring Stage Simulation",
        "export_report": "Report Download Karein",
        "learning_res": "Learning Resources",
        "feedback_sub": "Shukriya {name}, aapka feedback ({score}/5) submit ho gaya.",
        "feedback_warn": "Kripya naam aur comments dono likhein.",
    },
}


def tr(key, **kwargs):
    lang = st.session_state.get("ui_lang", "English")
    template = UI_TEXT.get(lang, UI_TEXT["English"]).get(key, key)
    return template.format(**kwargs) if kwargs else template


def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS analysis_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT,
            email TEXT,
            mobile TEXT,
            degree TEXT,
            top_role TEXT,
            ats_score INTEGER,
            skills TEXT,
            languages TEXT,
            timestamp TEXT
        )
        """
    )
    cursor.execute("PRAGMA table_info(analysis_records)")
    columns = [col[1] for col in cursor.fetchall()]
    if "languages" not in columns:
        cursor.execute("ALTER TABLE analysis_records ADD COLUMN languages TEXT")

    cursor.execute(
        "INSERT OR IGNORE INTO users (user_id, name, password, role) VALUES (?, ?, ?, ?)",
        ("admin", "Sneha Bhusari (Admin)", hash_password("sneha123"), "Admin"),
    )
    cursor.execute(
        "INSERT OR IGNORE INTO users (user_id, name, password, role) VALUES (?, ?, ?, ?)",
        ("demo@user.com", "Demo Candidate", hash_password("user123"), "Candidate"),
    )
    conn.commit()
    conn.close()


def get_user(user_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, name, password, role FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "name": row[1], "password": row[2], "role": row[3]}
    return None


def create_user(user_id, name, password, role="Candidate"):
    if get_user(user_id):
        return False
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (user_id, name, password, role) VALUES (?, ?, ?, ?)",
        (user_id, name, hash_password(password), role),
    )
    conn.commit()
    conn.close()
    return True


def save_analysis_record(name, email, mobile, degree, top_role, ats_score, skills, languages):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO analysis_records (candidate_name, email, mobile, degree, top_role, ats_score, skills, languages, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            email,
            mobile,
            degree,
            top_role,
            ats_score,
            ", ".join(skills),
            ", ".join(languages),
            datetime.now().strftime("%Y-%m-%d %H:%M"),
        ),
    )
    conn.commit()
    conn.close()


def fetch_all_records():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query(
        """
        SELECT
            candidate_name AS Name,
            email AS Email,
            top_role AS 'Top Role',
            ats_score AS 'ATS Score (%)',
            languages AS Languages,
            timestamp AS 'Analyzed On'
        FROM analysis_records
        ORDER BY id DESC
        """,
        conn,
    )
    conn.close()
    return df


init_db()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = {"id": "guest", "name": "Guest User", "role": "Guest"}
if "ui_theme" not in st.session_state:
    st.session_state.ui_theme = "Ocean Light"
if "ui_lang" not in st.session_state:
    st.session_state.ui_lang = "English"
if "ats_threshold" not in st.session_state:
    st.session_state.ats_threshold = 75
if "last_saved_key" not in st.session_state:
    st.session_state.last_saved_key = ""


def apply_dynamic_theme():
    theme = st.session_state.ui_theme
    if theme == "Dark Cyber":
        bg_color = "#0f172a"
        text_color = "#f8fafc"
        accent = "#38bdf8"
    elif theme == "Royal Lavender":
        bg_color = "#f8f5ff"
        text_color = "#1e1b4b"
        accent = "#7c3aed"
    else:
        bg_color = "#f8fafc"
        text_color = "#0f172a"
        accent = "#0284c7"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {bg_color};
            color: {text_color};
        }}
        .hero-banner {{
            background: linear-gradient(90deg, #0f172a 0%, {accent} 100%);
            padding: 18px 24px;
            border-radius: 12px;
            color: white;
            margin-bottom: 16px;
        }}
        .hero-banner h1 {{
            color: white !important;
            margin: 0;
            font-size: 1.75rem;
        }}
        .hero-banner p {{
            color: #e2e8f0;
            margin: 4px 0 0 0;
            font-size: 0.92rem;
        }}
        .skill-pill {{
            display: inline-block;
            background: {accent};
            color: white;
            padding: 4px 11px;
            border-radius: 16px;
            font-size: 0.82rem;
            font-weight: 600;
            margin: 3px 4px 3px 0;
        }}
        .lang-pill {{
            display: inline-block;
            background: #1e293b;
            color: #f8fafc;
            border: 1px solid {accent};
            padding: 4px 11px;
            border-radius: 16px;
            font-size: 0.82rem;
            font-weight: 600;
            margin: 3px 4px 3px 0;
        }}
        div.stButton > button {{
            border-radius: 8px;
            font-weight: 600;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def extract_pdf_text(uploaded_file):
    resource_manager = PDFResourceManager()
    fake_file_handle = io.StringIO()
    converter = TextConverter(resource_manager, fake_file_handle, laparams=LAParams())
    page_interpreter = PDFPageInterpreter(resource_manager, converter)

    uploaded_file.seek(0)
    file_bytes = uploaded_file.read()
    fp = io.BytesIO(file_bytes)
    page_no = 0
    for page in PDFPage.get_pages(fp, caching=True, check_extractable=True):
        page_interpreter.process_page(page)
        page_no += 1

    text = fake_file_handle.getvalue()
    converter.close()
    fake_file_handle.close()
    return text, page_no


SKILL_CATEGORIES = {
    "Programming Languages": ["Python", "Java", "C++", "C", "JavaScript", "PHP", "TypeScript"],
    "Web & Frontend": ["HTML", "HTML5", "CSS", "CSS3", "React", "Bootstrap", "Tailwind", "Streamlit", "Node.js"],
    "Backend & APIs": ["Flask", "FastAPI", "Django", "REST API", "GraphQL"],
    "Data & AI": ["Machine Learning", "Data Science", "Pandas", "NumPy", "Matplotlib", "Deep Learning", "NLP"],
    "Database & Core CS": ["SQL", "MySQL", "PostgreSQL", "MongoDB", "DBMS", "Data Structures", "Algorithms", "Operating System", "Computer Networks", "OOP"],
    "Tools & Cloud": ["Git", "GitHub", "Linux", "Cloud Computing", "AWS", "Docker", "Kubernetes", "Render", "Android"],
}

ALL_MASTER_SKILLS = [skill for skills in SKILL_CATEGORIES.values() for skill in skills]

SPOKEN_LANGUAGES = [
    "English",
    "Hindi",
    "Marathi",
    "Gujarati",
    "Tamil",
    "Telugu",
    "Kannada",
    "Bengali",
    "French",
    "German",
    "Japanese",
]


def extract_candidate_name(resume_text):
    ignored_headers = {"resume", "curriculum vitae", "cv", "profile", "summary", "objective"}
    lines = [line.strip() for line in resume_text.split("\n") if line.strip()]
    for line in lines[:5]:
        cleaned = re.sub(r"[^A-Za-z\s.]", "", line).strip()
        if not cleaned or cleaned.lower() in ignored_headers:
            continue
        if "@" in line or re.search(r"\d{4,}", line):
            continue
        words = cleaned.split()
        if 1 <= len(words) <= 4 and len(cleaned) <= 35:
            return cleaned
    return "Candidate"


def extract_languages(text):
    found = []
    for lang in SPOKEN_LANGUAGES:
        pattern = rf"(?<!\w){re.escape(lang)}(?!\w)"
        if re.search(pattern, text, re.IGNORECASE) and lang not in found:
            found.append(lang)
    return found


def render_sidebar_auth():
    user = st.session_state.current_user
    if st.session_state.logged_in:
        st.sidebar.markdown(f"### 👋 {user['name']}")
        st.sidebar.caption(f"Role: `{user['role']}`")
        if st.sidebar.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.current_user = {"id": "guest", "name": "Guest User", "role": "Guest"}
            st.rerun()
    else:
        st.sidebar.markdown("### 🔐 Account (Optional)")
        auth_tab1, auth_tab2 = st.sidebar.tabs(["Login", "Sign Up"])

        with auth_tab1:
            login_id = st.text_input("Email or Username", key="sb_login_id", placeholder="demo@user.com or admin")
            login_pass = st.text_input("Password", type="password", key="sb_login_pass")
            if st.button("Sign In", use_container_width=True):
                record = get_user(login_id.strip())
                if record and record["password"] == hash_password(login_pass):
                    st.session_state.logged_in = True
                    st.session_state.current_user = {
                        "id": record["id"],
                        "name": record["name"],
                        "role": record["role"],
                    }
                    st.success(f"Logged in as {record['name']}")
                    time.sleep(0.4)
                    st.rerun()
                else:
                    st.error("Invalid credentials.")
            st.caption("Demo: `demo@user.com` / `user123` | Admin: `admin` / `sneha123`")

        with auth_tab2:
            new_name = st.text_input("Full Name", key="sb_new_name")
            new_email = st.text_input("Email", key="sb_new_email")
            new_pass = st.text_input("Password", type="password", key="sb_new_pass")
            if st.button("Create Account", use_container_width=True):
                clean_email = new_email.strip()
                if not new_name.strip() or not clean_email or not new_pass:
                    st.warning("Please fill in all fields.")
                elif not create_user(clean_email, new_name.strip(), new_pass):
                    st.error("An account with this email already exists.")
                else:
                    st.success("Account created! Switch to the Login tab to sign in.")


def run():
    apply_dynamic_theme()
    user = st.session_state.current_user

    st.markdown(
        f"""
        <div class="hero-banner">
            <h1>AI Resume Analyzer & Recruitment Dashboard</h1>
            <p>{tr("hero_subtitle")}: <b>{user['name']}</b> ({user['role']}) • Language: <b>{st.session_state.ui_lang}</b> • {tr("threshold_label")}: <b>{st.session_state.ats_threshold}%</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_sidebar_auth()

    st.sidebar.markdown("---")
    if user["role"] == "Admin":
        activities = ["User Portal", "Admin Dashboard", "Feedback", "About"]
    else:
        activities = ["User Portal", "Feedback", "About"]

    choice = st.sidebar.selectbox("Navigation", activities)

    with st.sidebar.expander("Workspace & Language Settings", expanded=True):
        st.session_state.ui_lang = st.selectbox(
            "Interface Language",
            ["English", "Hinglish"],
            index=["English", "Hinglish"].index(st.session_state.ui_lang),
        )
        st.session_state.ui_theme = st.selectbox()
            "Theme",
            ["Ocean Light", "Royal Lavender", "Dark Cyber"],
            index=["Ocean Light", "Royal Lavender"],
