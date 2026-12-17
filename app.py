import hashlib
import hmac
import html
import io
import json
import os
import re
import sqlite3
from datetime import datetime
from typing import Iterable

import pandas as pd
import streamlit as st
from pdfminer3.converter import TextConverter
from pdfminer3.layout import LAParams
from pdfminer3.pdfinterp import PDFPageInterpreter, PDFResourceManager
from pdfminer3.pdfpage import PDFPage
from rag_chat import render_chat

# ==========================================
# PAGE CONFIG & THEME STYLING
# ==========================================
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

THEMES = {
    "Ocean Light": {
        "bg": "#F4F8FB",
        "card": "#FFFFFF",
        "text": "#0F172A",
        "subtext": "#475569",
        "accent": "#0284C7",
        "gradient": "linear-gradient(120deg, #0F172A 0%, #0284C7 100%)",
        "border": "#CBD5E1",
    },
    "Royal Lavender": {
        "bg": "#F7F4FF",
        "card": "#FFFFFF",
        "text": "#1E1B4B",
        "subtext": "#4C1D95",
        "accent": "#7C3AED",
        "gradient": "linear-gradient(120deg, #1E1B4B 0%, #7C3AED 100%)",
        "border": "#DDD6FE",
    },
    "Midnight Slate": {
        "bg": "#0B1120",
        "card": "#1E293B",
        "text": "#F8FAFC",
        "subtext": "#CBD5E1",
        "accent": "#38BDF8",
        "gradient": "linear-gradient(120deg, #020617 0%, #0369A1 100%)",
        "border": "#334155",
    },
}

UI_TEXT = {
    "English": {
        "upload_header": "Upload Resume & Target Job Description",
        "upload_resume": "1. Upload Resume (PDF)",
        "upload_help": "Upload a text-based PDF resume for ATS and skill extraction.",
        "jd_radio": "2. Target Job Description (Optional)",
        "jd_paste": "Paste Job Description",
        "jd_placeholder": "Paste target job description or key skills list here...",
        "jd_upload": "Upload JD File (PDF/TXT)",
        "empty_info": "Upload a PDF resume above to start ATS scoring, role fit analysis, and JD skill gap detection.",
        "analysis_ready": "Analysis ready for **{name}** — Top Role Match: **{role} ({pct}%)**",
        "tab_overview": "Overview & Role Fit",
        "tab_skills": "Skills & Languages",
        "tab_export": "Workflow & Export",
        "tab_interview": "Interview Prep",
        "candidate_details": "Candidate Details",
        "threshold_status": "Threshold Status",
        "role_breakdown": "Role Match Breakdown",
        "meets_thresh": "Meets threshold ({thresh}%).",
        "below_thresh": "Below threshold ({thresh}%). Add missing JD keywords to improve fit.",
        "detected_skills": "Detected Skills",
        "skills_caption": "Edit or add skills to recalculate role fit, JD match, and ATS score:",
        "add_skill_ph": "Type skill & press Enter (e.g., Flask, Docker, AWS)",
        "detected_langs": "Detected Languages",
        "langs_caption": "Detected or spoken languages (editable):",
        "add_lang_ph": "Type language & press Enter",
        "jd_gap": "JD Skill Gap",
        "jd_empty": "Paste or upload a Target Job Description to view matched and missing skills.",
        "jd_no_skills": "No recognizable technical skills were detected in the provided Job Description.",
        "export_header": "Save & Export Screening Report",
        "save_btn": "Save Result to SQLite Database",
        "save_ok": "Screening record saved to SQLite.",
        "interview_header": "Tailored Interview Questions",
        "interview_empty": "Add or detect skills to generate tailored interview questions.",
    },
    "Hinglish": {
        "upload_header": "Resume aur Target Job Description Upload Karein",
        "upload_resume": "1. Resume Upload Karein (PDF)",
        "upload_help": "ATS scoring aur skill extraction ke liye text-based PDF resume upload karein.",
        "jd_radio": "2. Target Job Description (Optional)",
        "jd_paste": "Job Description Paste Karein",
        "jd_placeholder": "Target job description ya required skills yahan paste karein...",
        "jd_upload": "JD File Upload Karein (PDF/TXT)",
        "empty_info": "ATS score, role fit aur JD skill gap dekhne ke liye upar PDF resume upload karein.",
        "analysis_ready": "**{name}** ka analysis taiyaar hai — Top Role Match: **{role} ({pct}%)**",
        "tab_overview": "Overview & Role Fit",
        "tab_skills": "Skills & Languages",
        "tab_export": "Workflow & Export",
        "tab_interview": "Interview Prep",
        "candidate_details": "Candidate Details",
        "threshold_status": "Threshold Status",
        "role_breakdown": "Role Match Breakdown",
        "meets_thresh": "Target threshold ({thresh}%) poora ho raha hai.",
        "below_thresh": "Target threshold ({thresh}%) se kam hai. Score badhane ke liye missing JD keywords jodein.",
        "detected_skills": "Detected Skills",
        "skills_caption": "Role fit aur ATS score recalculate karne ke liye skills edit ya add karein:",
        "add_skill_ph": "Skill likhein aur Enter dabayein (jaise: Flask, Docker, AWS)",
        "detected_langs": "Detected Languages",
        "langs_caption": "Resume mein mili hui bhashayein (editable):",
        "add_lang_ph": "Language likhein aur Enter dabayein",
        "jd_gap": "JD Skill Gap",
        "jd_empty": "Matched aur missing skills dekhne ke liye upar Job Description paste ya upload karein.",
        "jd_no_skills": "Diye gaye Job Description mein koi technical skill match nahi hui.",
        "export_header": "Screening Report Save aur Export Karein",
        "save_btn": "Result SQLite Database Mein Save Karein",
        "save_ok": "Screening record SQLite mein save ho gaya hai.",
        "interview_header": "Tailored Interview Questions",
        "interview_empty": "Interview questions generate karne ke liye pehle skills detect ya add karein.",
    },
}


def tr(key: str, **kwargs) -> str:
  lang = st.session_state.get("interface_lang", "English")
  text = UI_TEXT.get(lang, UI_TEXT["English"]).get(key, key)
  return text.format(**kwargs) if kwargs else text


def apply_theme(theme_name: str):
  t = THEMES.get(theme_name, THEMES["Ocean Light"])
  st.markdown(
      f"""
        <style>
        .stApp {{
            background-color: {t["bg"]};
            color: {t["text"]};
        }}
        .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
            color: {t["text"]};
        }}
        .hero-card {{
            background: {t["gradient"]};
            padding: 20px 26px;
            border-radius: 14px;
            margin-bottom: 18px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.12);
        }}
        .hero-card h1 {{
            color: #FFFFFF !important;
            margin: 0;
            font-size: 1.8rem;
            font-weight: 700;
        }}
        .hero-card p {{
            color: #E2E8F0 !important;
            margin: 6px 0 0 0;
            font-size: 0.95rem;
        }}
        div[data-testid="stMetric"] {{
            background-color: {t["card"]};
            border: 1px solid {t["border"]};
            padding: 14px 16px;
            border-radius: 12px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
        }}
        div.stButton > button {{
            border-radius: 8px;
            font-weight: 600;
            border: 1px solid {t["accent"]};
        }}
        </style>
        """,
      unsafe_allow_html=True,
  )


# ==========================================
# SQLITE DATABASE SETUP
# ==========================================
DB_PATH = "resume_analyzer.db"


def hash_password(password: str, salt: bytes | None = None) -> str:
  salt = salt or os.urandom(16)
  digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
  return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
  try:
    salt_hex, _ = stored.split("$", 1)
    candidate = hash_password(password, bytes.fromhex(salt_hex))
  except ValueError:
    return False
  return hmac.compare_digest(candidate, stored)


def init_db():
  conn = sqlite3.connect(DB_PATH)
  cur = conn.cursor()
  cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'User'
        )
    """)
  cur.execute("""
        CREATE TABLE IF NOT EXISTS analysis_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            candidate_name TEXT,
            ats_score INTEGER,
            jd_match INTEGER,
            top_role TEXT,
            created_at TEXT
        )
    """)
  cur.execute(
      "INSERT OR IGNORE INTO users (username, email, password, role) VALUES"
      " (?, ?, ?, 'User')",
      ("demo", "demo@user.com", hash_password("user123")),
  )

  # Upgrade any older plain-text passwords to salted hashes
  cur.execute("SELECT id, password FROM users WHERE instr(password, '$') = 0")
  for user_id, plain in cur.fetchall():
    cur.execute(
        "UPDATE users SET password = ? WHERE id = ?",
        (hash_password(plain), user_id),
    )

  # Admin exists only when ADMIN_PASSWORD is set in the environment
  cur.execute(
      "DELETE FROM users WHERE lower(username) = 'admin'"
      " OR lower(email) = 'admin@system.local'"
  )
  admin_pw = os.environ.get("ADMIN_PASSWORD", "").strip()
  if admin_pw:
    cur.execute(
        "INSERT INTO users (username, email, password, role) VALUES"
        " ('admin', 'admin@system.local', ?, 'Admin')",
        (hash_password(admin_pw),),
    )
  conn.commit()
  conn.close()


def authenticate_user(identifier: str, password: str):
  conn = sqlite3.connect(DB_PATH)
  cur = conn.cursor()
  cur.execute(
      "SELECT username, email, role, password FROM users"
      " WHERE username = ? OR email = ?",
      (identifier.strip(), identifier.strip()),
  )
  rows = cur.fetchall()
  conn.close()
  for row in rows:
    if verify_password(password.strip(), row[3]):
      return row[:3]
  return None


def register_user(username: str, email: str, password: str) -> tuple[bool, str]:
  if not username or not email or not password:
    return False, "All fields are required."
  if (
      username.strip().lower() == "admin"
      or email.strip().lower() == "admin@system.local"
  ):
    return False, "This username or email is reserved."
  try:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?,"
        " 'User')",
        (username.strip(), email.strip(), hash_password(password.strip())),
    )
    conn.commit()
    return True, "Account created successfully. Please sign in."
  except sqlite3.IntegrityError:
    return False, "Username or email already exists."
  finally:
    conn.close()


def log_analysis(
    username: str,
    candidate_name: str,
    ats_score: int,
    jd_match: int | None,
    top_role: str,
):
  conn = sqlite3.connect(DB_PATH)
  cur = conn.cursor()
  cur.execute(
      """
        INSERT INTO analysis_logs (username, candidate_name, ats_score, jd_match, top_role, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
      (
          username,
          candidate_name,
          ats_score,
          jd_match,
          top_role,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
      ),
  )
  conn.commit()
  conn.close()


# ==========================================
# SKILL TAXONOMY & ALIASES
# ==========================================
SKILL_CATEGORIES = {
    "Programming Languages": [
        "Python",
        "Java",
        "C++",
        "C",
        "C#",
        "JavaScript",
        "TypeScript",
        "Go",
        "Rust",
        "PHP",
        "Kotlin",
        "Swift",
    ],
    "Web & Frontend": [
        "HTML5",
        "HTML",
        "CSS",
        "CSS3",
        "React",
        "Next.js",
        "Angular",
        "Vue.js",
        "Bootstrap",
        "Tailwind",
        "Streamlit",
        "Gradio",
        "Node.js",
        "Express",
        "Django",
        "Flask",
        "FastAPI",
        "REST API",
    ],
    "Database & Core CS": [
        "SQL",
        "MySQL",
        "PostgreSQL",
        "SQLite",
        "MongoDB",
        "NoSQL",
        "Data Structures",
        "Algorithms",
        "OOP",
        "Operating Systems",
        "Computer Networks",
        "DBMS",
    ],
    "Data & AI": [
        "Pandas",
        "NumPy",
        "SciPy",
        "Matplotlib",
        "Seaborn",
        "Scikit-learn",
        "PyTorch",
        "TensorFlow",
        "NLTK",
        "spaCy",
        "Machine Learning",
        "Deep Learning",
        "Data Science",
        "Data Analysis",
        "Dask",
        "Power BI",
        "Tableau",
    ],
    "Tools & Cloud": [
        "Git",
        "GitHub",
        "Docker",
        "Kubernetes",
        "AWS",
        "GCP",
        "Microsoft Azure",
        "Linux",
        "Render",
        "Android",
        "VS Code",
        "CI/CD",
    ],
}

ALL_KNOWN_SKILLS = [
    skill for skills in SKILL_CATEGORIES.values() for skill in skills
]

SKILL_ALIAS_GROUPS: list[set[str]] = [
    {"html", "html5"},
    {"css", "css3"},
    {"javascript", "js", "es6", "es6+"},
    {"typescript", "ts"},
    {"python", "python3", "python development"},
    {"c++", "cpp"},
    {"c#", "csharp"},
    {".net", "dotnet"},
    {"node", "node.js", "nodejs"},
    {"react", "react.js", "reactjs"},
    {"next", "next.js", "nextjs"},
    {"vue", "vue.js", "vuejs"},
    {"angular", "angularjs"},
    {"express", "express.js", "expressjs"},
    {"scikit-learn", "sklearn"},
    {"postgres", "postgresql"},
    {"mongo", "mongodb"},
    {"aws", "amazon web services"},
    {"gcp", "google cloud", "google cloud platform"},
    {"azure", "microsoft azure"},
    {"nlp", "natural language processing"},
    {"ml", "machine learning"},
    {"dl", "deep learning"},
    {"ai", "artificial intelligence"},
    {"oop", "oops", "object oriented programming", "object-oriented programming"},
    {"rest api", "rest apis", "restful api", "restful apis"},
    {"tailwind", "tailwind css"},
    {"bootstrap", "bootstrap 5"},
    {"software engineering", "software development"},
]

_ALIAS_LOOKUP: dict[str, set[str]] = {}
for _group in SKILL_ALIAS_GROUPS:
  for _item in _group:
    _ALIAS_LOOKUP[_item] = _group

CANONICAL_DISPLAY_MAP: dict[str, str] = {
    s.lower(): s for s in ALL_KNOWN_SKILLS
}
CANONICAL_DISPLAY_MAP.update({
    "html": "HTML",
    "html5": "HTML5",
    "css": "CSS",
    "css3": "CSS3",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "scikit-learn": "Scikit-learn",
    "sklearn": "Scikit-learn",
    "nltk": "NLTK",
    "numpy": "NumPy",
    "scipy": "SciPy",
    "spacy": "spaCy",
    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",
    "gcp": "GCP",
    "aws": "AWS",
    "microsoft azure": "Microsoft Azure",
    "azure": "Microsoft Azure",
    "nosql": "NoSQL",
    "sql": "SQL",
    "pandas": "Pandas",
    "django": "Django",
    "flask": "Flask",
    "dask": "Dask",
    "machine learning": "Machine Learning",
    "data science": "Data Science",
    "software engineering": "Software Engineering",
    "software development": "Software Development",
    "communication skills": "Communication Skills",
})

ROLE_PROFILES = {
    "Full-Stack Web Developer": {
        "HTML5",
        "HTML",
        "CSS",
        "CSS3",
        "JavaScript",
        "React",
        "Python",
        "SQL",
        "Git",
        "GitHub",
        "Bootstrap",
        "Tailwind",
        "REST API",
        "Node.js",
        "Django",
        "Flask",
    },
    "Software Engineer (Core CS)": {
        "Python",
        "Java",
        "C++",
        "C",
        "Data Structures",
        "Algorithms",
        "OOP",
        "SQL",
        "Git",
        "GitHub",
        "DBMS",
        "Operating Systems",
    },
    "Data Analyst": {
        "Python",
        "SQL",
        "Pandas",
        "NumPy",
        "Matplotlib",
        "Data Analysis",
        "Data Science",
        "Power BI",
        "Tableau",
        "Excel",
    },
    "Python Backend Developer": {
        "Python",
        "Django",
        "Flask",
        "FastAPI",
        "SQL",
        "PostgreSQL",
        "NoSQL",
        "REST API",
        "Docker",
        "AWS",
        "Git",
        "Linux",
    },
    "Data Science & AI Engineer": {
        "Python",
        "Pandas",
        "NumPy",
        "SciPy",
        "Scikit-learn",
        "PyTorch",
        "TensorFlow",
        "NLTK",
        "spaCy",
        "Machine Learning",
        "Deep Learning",
        "Data Science",
        "Dask",
    },
}

KNOWN_LANGUAGES = [
    "English",
    "Hindi",
    "Marathi",
    "Gujarati",
    "Tamil",
    "Telugu",
    "Kannada",
    "Bengali",
    "German",
    "French",
    "Spanish",
]


def _normalize_token(skill: str) -> str:
  return re.sub(r"\s+", " ", skill.strip().lower())


def _expanded_variants(skill: str) -> set[str]:
  norm = _normalize_token(skill)
  if not norm:
    return set()
  return set(_ALIAS_LOOKUP.get(norm, {norm}))


# One display name for every alias
CANONICAL_ALIASES = {
    alias: name
    for name, aliases in {
        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
        "JavaScript": ["javascript", "js", "es6", "es6+"],
        "TypeScript": ["typescript", "ts"],
        "Python": ["python", "python3", "python development"],
        "C++": ["c++", "cpp"],
        "C#": ["c#", "csharp"],
        ".NET": [".net", "dotnet"],
        "Node.js": ["node", "node.js", "nodejs"],
        "React": ["react", "react.js", "reactjs"],
        "Next.js": ["next", "next.js", "nextjs"],
        "Vue.js": ["vue", "vue.js", "vuejs"],
        "Angular": ["angular", "angularjs"],
        "Express": ["express", "express.js", "expressjs"],
        "Scikit-learn": ["scikit-learn", "sklearn"],
        "PostgreSQL": ["postgres", "postgresql"],
        "MongoDB": ["mongo", "mongodb"],
        "AWS": ["aws", "amazon web services"],
        "GCP": ["gcp", "google cloud", "google cloud platform"],
        "Microsoft Azure": ["azure", "microsoft azure"],
        "NLP": ["nlp", "natural language processing"],
        "Machine Learning": ["ml", "machine learning"],
        "Deep Learning": ["dl", "deep learning"],
        "Artificial Intelligence": ["ai", "artificial intelligence"],
        "OOP": ["oop", "oops", "object oriented programming", "object-oriented programming"],
        "REST API": ["rest api", "rest apis", "restful api", "restful apis"],
        "Tailwind": ["tailwind", "tailwind css"],
        "Bootstrap": ["bootstrap", "bootstrap 5"],
        "Software Engineering": ["software engineering", "software development"],
    }.items()
    for alias in aliases
}

# Also detect these spellings in resumes and JDs (ambiguous words left out)
for _alias, _name in CANONICAL_ALIASES.items():
  if _alias not in {"next", "node", "ai", "dl", "ts"}:
    CANONICAL_DISPLAY_MAP[_alias] = _name
for _alias in ("dsa", "data structures and algorithms"):
  CANONICAL_DISPLAY_MAP[_alias] = "DSA"


def normalize_skills(skills: Iterable[str]) -> list[str]:
  spoken = {lang.lower() for lang in KNOWN_LANGUAGES}
  result: list[str] = []
  seen: set[str] = set()
  for skill in skills:
    norm = _normalize_token(skill or "")
    if not norm or norm in spoken:
      continue
    if norm in ("dsa", "data structures and algorithms"):
      names = ["Data Structures", "Algorithms"]
    else:
      names = [
          CANONICAL_ALIASES.get(norm)
          or CANONICAL_DISPLAY_MAP.get(norm)
          or skill.strip()
      ]
    for name in names:
      if name.lower() not in seen:
        seen.add(name.lower())
        result.append(name)
  return result


def extract_skills_from_text(text: str, is_jd: bool = False) -> list[str]:
  if not text:
    return []
  lower_text = text.lower()

  found: list[str] = []
  seen_norms: set[str] = set()

  sorted_terms = sorted(CANONICAL_DISPLAY_MAP.keys(), key=len, reverse=True)
  for term in sorted_terms:
    if term == "c" and is_jd:
      continue
    before = r"(?<![a-z0-9+#.])" if term in ("js", "ts") else r"(?<![a-z0-9+#])"
    pattern = rf"{before}{re.escape(term)}(?![a-z0-9+#])"
    if re.search(pattern, lower_text):
      display_name = CANONICAL_DISPLAY_MAP[term]
      norm_key = _normalize_token(display_name)
      if norm_key not in seen_norms:
        seen_norms.add(norm_key)
        found.append(display_name)
  return normalize_skills(found)


def compute_jd_skill_gap(
    resume_skills: Iterable[str],
    jd_skills: Iterable[str],
) -> dict[str, list[str]]:
  resume_list = normalize_skills(resume_skills)
  jd_list = normalize_skills(jd_skills)

  available_variants: set[str] = set()
  for r_skill in resume_list:
    available_variants.update(_expanded_variants(r_skill))

  matched: list[str] = []
  missing: list[str] = []
  seen_matched: set[str] = set()
  seen_missing: set[str] = set()

  for jd_skill in jd_list:
    jd_variants = _expanded_variants(jd_skill)
    dedup_key = _normalize_token(jd_skill)
    if jd_variants & available_variants:
      if dedup_key not in seen_matched:
        seen_matched.add(dedup_key)
        matched.append(jd_skill)
    else:
      if dedup_key not in seen_missing:
        seen_missing.add(dedup_key)
        missing.append(jd_skill)

  return {"matched": matched, "missing": missing}


def compute_role_matches(resume_skills: list[str]) -> dict[str, int]:
  available_variants: set[str] = set()
  for skill in resume_skills:
    available_variants.update(_expanded_variants(skill))

  scores: dict[str, int] = {}
  for role, req_skills in ROLE_PROFILES.items():
    canonical_reqs: list[set[str]] = []
    covered_tokens: set[str] = set()
    for req in req_skills:
      norm = _normalize_token(req)
      if norm not in covered_tokens:
        variants = _expanded_variants(req)
        covered_tokens.update(variants)
        canonical_reqs.append(variants)

    matched_count = sum(
        1 for group in canonical_reqs if group & available_variants
    )
    pct = (
        round((matched_count / len(canonical_reqs)) * 100)
        if canonical_reqs
        else 0
    )
    scores[role] = min(100, pct)

  return dict(sorted(scores.items(), key=lambda x: x[1], reverse=True))


PHONE_PATTERN = r"(?<!\d)(?:\+91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"


def compute_ats_score(
    resume_text: str,
    resume_skills: list[str],
    jd_match_pct: int,
    has_jd: bool,
) -> int:
  score = 0
  if re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", resume_text):
    score += 10
  if re.search(PHONE_PATTERN, resume_text):
    score += 10
  for section in ["education", "project", "skill", "experience", "certification"]:
    if section in resume_text.lower():
      score += 4

  score += min(30, len(resume_skills) * 2)

  if has_jd:
    score += round((jd_match_pct / 100) * 30)
  else:
    score += 30

  return min(100, score)


def extract_candidate_metadata(resume_text: str) -> dict[str, str]:
  lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
  name = lines[0] if lines else "Candidate"

  email_match = re.search(
      r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", resume_text
  )
  phone_match = re.search(PHONE_PATTERN, resume_text)

  degree = "Not Specified"
  for deg_pattern in [
      r"B\.?\s?Tech",
      r"B\.?\s?E\.?",
      r"M\.?\s?Tech",
      r"B\.?\s?Sc",
      r"BCA",
      r"MCA",
  ]:
    m = re.search(deg_pattern, resume_text, re.IGNORECASE)
    if m:
      degree = m.group(0)
      break

  return {
      "name": name[:60],
      "email": email_match.group(0) if email_match else "Not Found",
      "phone": phone_match.group(0).strip() if phone_match else "Not Found",
      "degree": degree,
  }


def extract_languages(resume_text: str) -> list[str]:
  found = []
  for lang in KNOWN_LANGUAGES:
    if re.search(rf"\b{re.escape(lang)}\b", resume_text, re.IGNORECASE):
      found.append(lang)
  return found if found else ["English"]


def read_uploaded_pdf(file_bytes: bytes) -> tuple[str, int]:
  resource_manager = PDFResourceManager()
  fake_file_handle = io.StringIO()
  converter = TextConverter(
      resource_manager, fake_file_handle, laparams=LAParams()
  )
  page_interpreter = PDFPageInterpreter(resource_manager, converter)

  fp = io.BytesIO(file_bytes)
  page_count = 0
  for page in PDFPage.get_pages(fp, caching=True, check_extractable=True):
    page_interpreter.process_page(page)
    page_count += 1

  text = fake_file_handle.getvalue()
  converter.close()
  fake_file_handle.close()
  return text, max(1, page_count)


def add_item(box_key: str, list_key: str, title_case: bool = False):
  value = st.session_state[box_key].strip()
  if title_case:
    value = value.title()
  items = st.session_state[list_key]
  if list_key == "skills":
    st.session_state.skills = normalize_skills(items + [value])
  elif (
      value
      and value.lower() not in {i.lower() for i in items}
      and _normalize_token(value) not in CANONICAL_DISPLAY_MAP
  ):
    items.append(value)
  st.session_state[box_key] = ""


def handle_signup():
  username = st.session_state.su_user.strip()
  ok, msg = register_user(
      username, st.session_state.su_email, st.session_state.su_pw
  )
  if ok:
    st.session_state.signup_notice = msg
    st.session_state.login_id = username
    st.session_state.auth_view = "Login"
  else:
    st.session_state.signup_error = msg


# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================
init_db()

if "logged_in" not in st.session_state:
  st.session_state.logged_in = False
if "current_user" not in st.session_state:
  st.session_state.current_user = None
if "skills" not in st.session_state:
  st.session_state.skills = []
if "languages" not in st.session_state:
  st.session_state.languages = []
if "last_file_key" not in st.session_state:
  st.session_state.last_file_key = None
if "interface_lang" not in st.session_state:
  st.session_state.interface_lang = "English"

# ==========================================
# SIDEBAR: ACCOUNT & WORKSPACE SETTINGS
# ==========================================
with st.sidebar:
  if st.session_state.logged_in:
    st.markdown("### 👤 User Profile")
    st.write(f"**Username:** {st.session_state.current_user['username']}")
    st.write(f"**Email:** {st.session_state.current_user.get('email', '')}")
    st.write(f"**Role:** {st.session_state.current_user['role']}")
    if st.button("Logout", use_container_width=True):
      st.session_state.logged_in = False
      st.session_state.current_user = None
      st.rerun()
  else:
    st.info("Please log in or sign up to continue.")

  st.divider()
  portal_options = ["User Portal"]
  if st.session_state.logged_in and st.session_state.current_user["role"] == "Admin":
    portal_options.append("Admin Analytics")
  selected_portal = st.selectbox("Navigation", portal_options)

  with st.expander("Workspace & Language Settings", expanded=True):
    st.session_state.interface_lang = st.selectbox(
        "Interface Language",
        ["English", "Hinglish"],
        index=["English", "Hinglish"].index(st.session_state.interface_lang),
    )
    selected_theme = st.selectbox("Theme", list(THEMES.keys()), index=0)
    ats_threshold = st.slider(
        "ATS Shortlist Threshold (%)",
        min_value=50,
        max_value=95,
        value=70,
        step=5,
    )

  st.caption("Built by Sneha Bhusari • SQLite Enabled")

apply_theme(selected_theme)

# ==========================================
# MAIN HEADER
# ==========================================
display_user = st.session_state.current_user or {
    "username": "Not logged in",
    "role": "Visitor",
}
st.markdown(
    f"""
    <div class="hero-card">
        <h1>AI Resume Analyzer & Recruitment Dashboard</h1>
        <p>Mode: <b>{html.escape(display_user['username'])}</b> ({display_user['role']}) • Language: <b>{st.session_state.interface_lang}</b> • Theme: <b>{selected_theme}</b> • Target ATS: <b>{ats_threshold}%</b></p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.logged_in:
  st.subheader("🔐 Login or Sign Up")
  auth_view = st.radio(
      "Account",
      ["Login", "Sign Up"],
      key="auth_view",
      horizontal=True,
      label_visibility="collapsed",
  )

  if auth_view == "Login":
    notice = st.session_state.pop("signup_notice", None)
    if notice:
      st.success(notice)
    login_id = st.text_input(
        "Email or Username", placeholder="demo@user.com", key="login_id"
    )
    login_pw = st.text_input("Password", type="password", key="login_pw")
    if st.button("Sign In", use_container_width=True):
      user_row = authenticate_user(login_id, login_pw)
      if user_row:
        st.session_state.logged_in = True
        st.session_state.current_user = {
            "username": user_row[0],
            "email": user_row[1],
            "role": user_row[2],
        }
        st.rerun()
      else:
        st.error("Invalid credentials.")
    st.caption("Demo: demo@user.com / user123")

  else:
    st.text_input("Username", key="su_user")
    st.text_input("Email", key="su_email")
    st.text_input("Password", type="password", key="su_pw")
    st.button(
        "Create Account", on_click=handle_signup, use_container_width=True
    )
    error = st.session_state.pop("signup_error", None)
    if error:
      st.error(error)

  st.stop()

if selected_portal == "Admin Analytics":
  st.subheader("Recruitment & Screening Analytics")
  conn = sqlite3.connect(DB_PATH)
  df_logs = pd.read_sql_query(
      "SELECT * FROM analysis_logs ORDER BY id DESC", conn
  )
  conn.close()
  if df_logs.empty:
    st.info("No resume screening records logged yet.")
  else:
    st.dataframe(df_logs, use_container_width=True)
    st.subheader("Top Role Distribution")
    st.bar_chart(df_logs["top_role"].value_counts())
    st.subheader("Daily Candidate Intake")
    st.line_chart(df_logs.groupby(df_logs["created_at"].str[:10]).size())
  st.stop()

# ==========================================
# LOGGED-IN USER BANNER & SAVED HISTORY
# ==========================================
history_box = st.empty()


def show_user_history():
  user = st.session_state.current_user
  conn = sqlite3.connect(DB_PATH)
  df_history = pd.read_sql_query(
      "SELECT candidate_name, ats_score, jd_match, top_role, created_at"
      " FROM analysis_logs WHERE username = ? ORDER BY id DESC",
      conn,
      params=(user["username"],),
  )
  conn.close()
  with history_box.container(border=True):
    st.subheader(f"👋 Welcome, {user['username']}")
    st.write(f"**Email:** {user.get('email', '')}  |  **Role:** {user['role']}")
    st.markdown("**Your saved analysis records**")
    if df_history.empty:
      st.caption("No saved records yet.")
    else:
      st.dataframe(df_history, use_container_width=True, hide_index=True)


show_user_history()

# ==========================================
# UPLOAD RESUME & TARGET JOB DESCRIPTION
# ==========================================
st.subheader(tr("upload_header"))
col_res, col_jd = st.columns(2)

with col_res:
  uploaded_resume = st.file_uploader(
      tr("upload_resume"),
      type=["pdf"],
      help="Upload a text-based PDF resume (Max 5 MB).",
  )
  if uploaded_resume is not None and uploaded_resume.size > 5 * 1024 * 1024:
    st.error("File size exceeds 5 MB. Please upload a compact resume PDF.")
    st.stop()

with col_jd:
  jd_mode = st.radio(
      tr("jd_radio"),
      ["Paste JD Text", "Upload JD File (PDF/TXT)"],
      horizontal=True,
  )
  jd_text = ""
  if jd_mode == "Paste JD Text":
    jd_text = st.text_area(
        tr("jd_paste"),
        height=145,
        placeholder=tr("jd_placeholder"),
    )
  else:
    uploaded_jd = st.file_uploader(tr("jd_upload"), type=["pdf", "txt"])
    if uploaded_jd is not None:
      if uploaded_jd.name.lower().endswith(".pdf"):
        jd_text, _ = read_uploaded_pdf(uploaded_jd.read())
      else:
        jd_text = uploaded_jd.read().decode("utf-8", errors="ignore")

if uploaded_resume is None:
  st.info(tr("empty_info"))
  st.stop()

# Parse resume once per newly uploaded file
file_bytes = uploaded_resume.getvalue()
file_key = f"{uploaded_resume.name}_{len(file_bytes)}"
resume_text, page_count = read_uploaded_pdf(file_bytes)
meta = extract_candidate_metadata(resume_text)

if st.session_state.last_file_key != file_key:
  st.session_state.skills = extract_skills_from_text(resume_text, is_jd=False)
  st.session_state.languages = extract_languages(resume_text)
  st.session_state.last_file_key = file_key

# ==========================================
# CORE COMPUTATIONS (WITH ALIAS MATCHING)
# ==========================================
st.session_state.skills = normalize_skills(st.session_state.skills)
active_skills = st.session_state.skills
active_languages = st.session_state.languages

jd_required_skills = extract_skills_from_text(jd_text, is_jd=True)
has_jd = bool(jd_text.strip()) and bool(jd_required_skills)

if has_jd:
  gap = compute_jd_skill_gap(active_skills, jd_required_skills)
  matched_jd_skills = gap["matched"]
  missing_jd_skills = gap["missing"]
  jd_match_pct = round((len(matched_jd_skills) / len(jd_required_skills)) * 100)
else:
  matched_jd_skills = []
  missing_jd_skills = []
  jd_match_pct = 100 if not jd_text.strip() else 0

# Show and save a JD match only when a JD with recognizable skills is given
jd_match_value = jd_match_pct if has_jd else None
jd_match_label = f"{jd_match_pct}%" if has_jd else "N/A"

role_scores = compute_role_matches(active_skills)
top_role_name, top_role_pct = next(iter(role_scores.items()))
ats_score = compute_ats_score(
    resume_text, active_skills, jd_match_pct, bool(jd_text.strip())
)

st.success(
    tr(
        "analysis_ready",
        name=meta["name"].upper(),
        role=top_role_name,
        pct=top_role_pct,
    )
)

# ==========================================
# KPI SUMMARY METRICS
# ==========================================
m1, m2, m3, m4 = st.columns(4)
m1.metric("ATS Score", f"{ats_score}%", f"Target: {ats_threshold}%")
m2.metric("Skills Count", len(active_skills))
m3.metric("Languages Found", len(active_languages))
m4.metric("JD Match", jd_match_label)

# ==========================================
# NAVIGATION TABS
# ==========================================
tab_overview, tab_skills, tab_export, tab_interview, tab_chat = st.tabs([
    tr("tab_overview"),
    tr("tab_skills"),
    tr("tab_export"),
    tr("tab_interview"),
    "Chat with Resume and JD",
])

# ---------- TAB 1: OVERVIEW & ROLE FIT ----------
with tab_overview:
  c_left, c_right = st.columns([1, 1.3])
  with c_left:
    st.subheader(tr("candidate_details"))
    st.write(f"**Name:** {meta['name'].upper()}")
    st.write(f"**Email:** {meta['email']}")
    st.write(f"**Phone:** {meta['phone']}")
    st.write(f"**Degree:** {meta['degree']}")
    st.write(f"**Languages:** {', '.join(active_languages)}")
    st.write(f"**Pages:** {page_count}")

    st.subheader(tr("threshold_status"))
    st.progress(ats_score / 100)
    if ats_score >= ats_threshold:
      st.success(tr("meets_thresh", thresh=ats_threshold))
    else:
      st.warning(tr("below_thresh", thresh=ats_threshold))

  with c_right:
    st.subheader(tr("role_breakdown"))
    for role, pct in role_scores.items():
      st.write(f"**{role}:** {pct}%")
      st.progress(pct / 100)

# ---------- TAB 2: SKILLS & LANGUAGES ----------
with tab_skills:
  st.subheader(tr("detected_skills"))
  st.caption(tr("skills_caption"))

  if active_skills:
    cols = st.columns(6)
    for idx, sk in enumerate(list(active_skills)):
      if cols[idx % 6].button(f"{sk} ✕", key=f"rm_sk_{sk}_{idx}"):
        st.session_state.skills.remove(sk)
        st.rerun()

  st.text_input(
      "Add Skill",
      placeholder=tr("add_skill_ph"),
      key="add_skill_box",
      on_change=add_item,
      args=("add_skill_box", "skills"),
  )

  st.markdown("---")
  for cat_name, cat_items in SKILL_CATEGORIES.items():
    cat_variants = {v for item in cat_items for v in _expanded_variants(item)}
    matched_in_cat = [
        s for s in active_skills if _expanded_variants(s) & cat_variants
    ]
    if matched_in_cat:
      st.write(f"**{cat_name}:** {', '.join(matched_in_cat)}")

  st.markdown("---")
  st.subheader(tr("detected_langs"))
  st.caption(tr("langs_caption"))
  if active_languages:
    l_cols = st.columns(6)
    for idx, lg in enumerate(list(active_languages)):
      if l_cols[idx % 6].button(f"{lg} ✕", key=f"rm_lg_{lg}_{idx}"):
        st.session_state.languages.remove(lg)
        st.rerun()

  st.text_input(
      "Add Language",
      placeholder=tr("add_lang_ph"),
      key="add_lang_box",
      on_change=add_item,
      args=("add_lang_box", "languages", True),
  )

  st.markdown("---")
  st.subheader(tr("jd_gap"))
  if not jd_text.strip():
    st.info(tr("jd_empty"))
  elif not jd_required_skills:
    st.warning(tr("jd_no_skills"))
  else:
    g1, g2 = st.columns(2)
    with g1:
      st.write(
          "**Matched with JD:** "
          + (", ".join(matched_jd_skills) if matched_jd_skills else "None")
      )
    with g2:
      st.write(
          "**Missing from Resume (for this JD):** "
          + (", ".join(missing_jd_skills) if missing_jd_skills else "None — Full Match!")
      )

# ---------- TAB 3: WORKFLOW & EXPORT ----------
with tab_export:
  st.subheader(tr("export_header"))
  report_payload = {
      "candidate": meta,
      "ats_score": ats_score,
      "target_threshold": ats_threshold,
      "shortlisted": ats_score >= ats_threshold,
      "top_role": top_role_name,
      "top_role_match_pct": top_role_pct,
      "jd_match_pct": jd_match_value,
      "detected_skills": active_skills,
      "languages": active_languages,
      "matched_jd_skills": matched_jd_skills,
      "missing_jd_skills": missing_jd_skills,
  }

  col_save, col_dl1, col_dl2 = st.columns(3)
  with col_save:
    if st.button(tr("save_btn"), use_container_width=True):
      log_analysis(
          st.session_state.current_user["username"],
          meta["name"],
          ats_score,
          jd_match_value,
          top_role_name,
      )
      show_user_history()
      st.success(tr("save_ok"))

  with col_dl1:
    st.download_button(
        "Download JSON Report",
        data=json.dumps(report_payload, indent=2),
        file_name=f"{meta['name'].replace(' ', '_')}_ATS_Report.json",
        mime="application/json",
        use_container_width=True,
    )

  with col_dl2:
    csv_df = pd.DataFrame([{
        "Candidate": meta["name"],
        "Email": meta["email"],
        "ATS Score (%)": ats_score,
        "JD Match (%)": jd_match_label.rstrip("%"),
        "Top Role": top_role_name,
        "Skills Count": len(active_skills),
        "Matched JD Skills": ", ".join(matched_jd_skills),
        "Missing JD Skills": ", ".join(missing_jd_skills),
    }])
    st.download_button(
        "Download CSV Summary",
        data=csv_df.to_csv(index=False),
        file_name=f"{meta['name'].replace(' ', '_')}_ATS_Summary.csv",
        mime="text/csv",
        use_container_width=True,
    )

# ---------- TAB 4: INTERVIEW PREP ----------
with tab_interview:
  st.subheader(tr("interview_header"))
  focus_skills = (matched_jd_skills or active_skills)[:6]
  if not focus_skills:
    st.info(tr("interview_empty"))
  else:
    question_bank = {
        "Python": "Explain how Python manages memory and the difference between a list, tuple, and generator.",
        "JavaScript": "How does the JavaScript event loop handle asynchronous promises and callbacks?",
        "React": "What is the difference between useState and useEffect, and how do you prevent unnecessary re-renders?",
        "SQL": "Explain the difference between INNER JOIN, LEFT JOIN, and how indexing improves query performance.",
        "HTML5": "What are semantic HTML5 tags and why are they important for accessibility and SEO?",
        "HTML": "What are semantic HTML5 tags and why are they important for accessibility and SEO?",
        "CSS": "Compare Flexbox and CSS Grid, and explain when you would choose one over the other.",
        "CSS3": "Compare Flexbox and CSS Grid, and explain when you would choose one over the other.",
        "Pandas": "How do you handle missing values and optimize memory usage on large DataFrames in Pandas?",
        "Git": "What is the difference between git merge and git rebase, and how do you resolve merge conflicts?",
        "Data Structures": "Compare time and space complexities of a hash map versus a balanced binary search tree.",
        "OOP": "Explain polymorphism and encapsulation with a real-world software design example.",
    }
    for skill in focus_skills:
      q = question_bank.get(
          skill,
          f"Walk through a project where you applied {skill} to solve a practical problem.",
      )
      st.markdown(f"**{skill}:** {q}")

# ---------- TAB 5: CHAT WITH RESUME AND JD ----------
with tab_chat:
  render_chat(resume_text, jd_text)
