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
    page_title="Advanced AI Resume Analyzer Pro",
    page_icon="🤖",
    layout="wide",
)

DB_FILE = "resume_analyzer.db"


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
            timestamp TEXT
        )
        """
    )
    # Seed default accounts if they do not exist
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


def save_analysis_record(name, email, mobile, degree, top_role, ats_score, skills):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO analysis_records (candidate_name, email, mobile, degree, top_role, ats_score, skills, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            email,
            mobile,
            degree,
            top_role,
            ats_score,
            ", ".join(skills),
            datetime.now().strftime("%Y-%m-%d %H:%M"),
        ),
    )
    conn.commit()
    conn.close()


def fetch_all_records():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query(
        "SELECT candidate_name AS Name, email AS Email, top_role AS 'Top Role', ats_score AS 'ATS Score (%)', timestamp AS 'Analyzed On' FROM analysis_records ORDER BY id DESC",
        conn,
    )
    conn.close()
    return df


# Initialize SQLite database on startup
init_db()

# Initialize Session State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "ui_theme" not in st.session_state:
    st.session_state.ui_theme = "Ocean Light"
if "ats_threshold" not in st.session_state:
    st.session_state.ats_threshold = 75
if "last_saved_key" not in st.session_state:
    st.session_state.last_saved_key = ""


def apply_dynamic_theme():
    theme = st.session_state.ui_theme
    if theme == "Dark Cyber":
        bg_gradient = "linear-gradient(135deg, #0f172a 0%, #1e293b 100%)"
        card_bg = "rgba(30, 41, 59, 0.85)"
        text_color = "#f8fafc"
        accent = "#38bdf8"
        border_col = "rgba(56, 189, 248, 0.25)"
    elif theme == "Royal Lavender":
        bg_gradient = "linear-gradient(135deg, #f3e8ff 0%, #e0e7ff 100%)"
        card_bg = "rgba(255, 255, 255, 0.82)"
        text_color = "#1e1b4b"
        accent = "#7c3aed"
        border_col = "rgba(124, 58, 237, 0.2)"
    else:
        bg_gradient = "linear-gradient(135deg, #f0f4f8 0%, #d9e2ec 100%)"
        card_bg = "rgba(255, 255, 255, 0.85)"
        text_color = "#021659"
        accent = "#007bff"
        border_col = "rgba(0, 123, 255, 0.2)"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg_gradient};
            color: {text_color};
        }}
        .hero-banner {{
            background: linear-gradient(90deg, #021659 0%, {accent} 100%);
            padding: 22px 28px;
            border-radius: 16px;
            color: white;
            margin-bottom: 20px;
            box-shadow: 0 8px 20px rgba(0,0,0,0.12);
        }}
        .hero-banner h1 {{
            color: white !important;
            margin: 0;
            font-size: 2rem;
        }}
        .hero-banner p {{
            color: #e2e8f0;
            margin: 6px 0 0 0;
            font-size: 0.98rem;
        }}
        .skill-pill {{
            display: inline-block;
            background: {accent};
            color: white;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            margin: 4px 4px 4px 0;
        }}
        div.stButton > button {{
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.25s ease;
        }}
        div.stButton > button:hover {{
            transform: scale(1.03);
            background-color: {accent};
            color: white;
        }}
        div[data-testid="stVerticalBlock"] {{
            background: {card_bg};
            padding: 18px;
            border-radius: 15px;
            backdrop-filter: blur(8px);
            border: 1px solid {border_col};
            box-shadow: 0 4px 10px rgba(0,0,0,0.06);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def extract_pdf_text(uploaded_file):
    resource_manager = PDFResourceManager()
    fake_file_handle = io.StringIO()
    converter = TextConverter(
        resource_manager, fake_file_handle, laparams=LAParams()
    )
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


def auth_screen():
    apply_dynamic_theme()
    st.markdown(
        """
        <div class="hero-banner" style="text-align: center;">
            <h1>AI Resume Analyzer & Recruitment Portal 🔐</h1>
            <p>Persistent Account Access • ATS Screening • Smart Role Analytics</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_left, col_center, col_right = st.columns([1, 1.4, 1])
    with col_center:
        tab_login, tab_signup = st.tabs(["🔑 Login", "📝 Create Account"])

        with tab_login:
            login_id = st.text_input("Email or Username", placeholder="e.g., demo@user.com or admin")
            login_pass = st.text_input("Password", type="password", placeholder="Enter your password")

            if st.button("Login", use_container_width=True):
                user_record = get_user(login_id.strip())
                if user_record and user_record["password"] == hash_password(login_pass):
                    st.session_state.logged_in = True
                    st.session_state.current_user = {
                        "id": user_record["id"],
                        "name": user_record["name"],
                        "role": user_record["role"],
                    }
                    st.success(f"Welcome back, {user_record['name']}!")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Invalid Username/Email or Password.")

            st.caption("💡 **Default Demo Credentials:**")
            st.caption("• Candidate: `demo@user.com` / `user123`")
            st.caption("• Recruiter Admin: `admin` / `sneha123`")

        with tab_signup:
            new_name = st.text_input("Full Name", placeholder="e.g., Sneha Bhusari")
            new_email = st.text_input("Email Address", placeholder="e.g., sneha@example.com")
            new_pass = st.text_input("Create Password", type="password", key="signup_pass")
            confirm_pass = st.text_input("Confirm Password", type="password", key="signup_confirm")

            if st.button("Register Account", use_container_width=True):
                clean_email = new_email.strip()
                if not new_name.strip() or not clean_email or not new_pass:
                    st.warning("Please fill in all fields.")
                elif new_pass != confirm_pass:
                    st.error("Passwords do not match!")
                elif not create_user(clean_email, new_name.strip(), new_pass):
                    st.error("An account with this email already exists. Please sign in on the Login tab.")
                else:
                    st.success("Account saved permanently! Switch to the Login tab to sign in.")


def run():
    if not st.session_state.logged_in:
        auth_screen()
        return

    apply_dynamic_theme()
    user = st.session_state.current_user

    st.markdown(
        f"""
        <div class="hero-banner">
            <h1>AI Resume Analyzer & Recruitment Dashboard 🤖</h1>
            <p>Active Session: <b>{user['name']}</b> ({user['role']}) • Theme: <b>{st.session_state.ui_theme}</b> • Target ATS Threshold: <b>{st.session_state.ats_threshold}%</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(f"### 👋 Welcome, {user['name']}")
    st.sidebar.markdown(f"**Role:** `{user['role']}`")
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.current_user = None
        st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🧭 Navigation")

    if user["role"] == "Admin":
        activities = ["Admin Dashboard", "User Portal", "Feedback", "About"]
    else:
        activities = ["User Portal", "Feedback", "About"]

    choice = st.sidebar.selectbox("Go to Section:", activities)

    with st.sidebar.expander("⚙️ Workspace Settings", expanded=False):
        st.session_state.ui_theme = st.selectbox(
            "🎨 Dashboard Theme",
            ["Ocean Light", "Royal Lavender", "Dark Cyber"],
            index=["Ocean Light", "Royal Lavender", "Dark Cyber"].index(st.session_state.ui_theme),
        )
        st.session_state.ats_threshold = st.slider(
            "🎯 ATS Shortlist Threshold (%)",
            min_value=50,
            max_value=95,
            value=st.session_state.ats_threshold,
            step=5,
        )
        if st.button("Apply Settings", use_container_width=True):
            st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown("<b>Built with 🤍 by Sneha Bhusari</b>", unsafe_allow_html=True)
    st.sidebar.markdown(
        '<p>Database: <span style="color:green;font-weight:bold;">SQLite Connected</span></p>',
        unsafe_allow_html=True,
    )

    if choice == "User Portal":
        st.subheader("📂 Candidate Zone — Upload Resume & Target Job Description")

        col_up1, col_up2 = st.columns(2)
        with col_up1:
            uploaded_file = st.file_uploader("1. Upload your Resume (PDF format only)", type=["pdf"])
        with col_up2:
            jd_option = st.radio(
                "2. Add Target Job Description (Optional):",
                ["Paste JD Text", "Upload JD File (PDF/TXT)"],
                horizontal=True,
            )
            jd_text = ""
            if jd_option == "Paste JD Text":
                jd_text = st.text_area(
                    "Paste Job Description here for targeted ATS matching:",
                    height=110,
                    placeholder="e.g., Looking for a Python Developer with SQL, React, Git, and REST API skills...",
                )
            else:
                jd_file = st.file_uploader("Upload JD (PDF or TXT)", type=["pdf", "txt"])
                if jd_file is not None:
                    if jd_file.name.endswith(".pdf"):
                        jd_text, _ = extract_pdf_text(jd_file)
                    else:
                        jd_text = jd_file.read().decode("utf-8", errors="ignore")

        if uploaded_file is not None:
            with st.spinner("🔍 Running ATS Deep-Scan & Role Matching..."):
                resume_text, total_pages = extract_pdf_text(uploaded_file)
                time.sleep(0.6)

            if not resume_text.strip():
                st.error("Could not extract text from this PDF. Please upload a text-based PDF (not a scanned image).")
                st.stop()

            email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", resume_text)
            extracted_email = email_match.group(0) if email_match else "Not Found in PDF"

            phone_match = re.search(
                r"(?:\+?91[\s\-]?)?[6-9]\d{4}[\s\-]?\d{5}|(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
                resume_text,
            )
            extracted_mobile = phone_match.group(0) if phone_match else "Not Found in PDF"

            degree_match = re.search(
                r"\b(B\.?Tech|M\.?Tech|B\.?E|B\.?Sc|M\.?Sc|BCA|MCA|PhD)\b",
                resume_text,
                re.IGNORECASE,
            )
            extracted_degree = degree_match.group(0) if degree_match else "Not Mentioned"

            lines = [line.strip() for line in resume_text.split("\n") if line.strip()]
            extracted_name = lines[0] if lines else "Candidate"
            if len(extracted_name) > 35 or "@" in extracted_name:
                extracted_name = "Candidate"

            extracted_skills = []
            for skill in ALL_MASTER_SKILLS:
                pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"
                if re.search(pattern, resume_text, re.IGNORECASE):
                    if skill not in extracted_skills:
                        extracted_skills.append(skill)

            jd_required_skills = []
            jd_matched_skills = []
            jd_missing_skills = []
            jd_match_score = None

            if jd_text.strip():
                for skill in ALL_MASTER_SKILLS:
                    pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"
                    if re.search(pattern, jd_text, re.IGNORECASE):
                        jd_required_skills.append(skill)

                if jd_required_skills:
                    jd_matched_skills = [s for s in jd_required_skills if s in extracted_skills]
                    jd_missing_skills = [s for s in jd_required_skills if s not in extracted_skills]
                    jd_match_score = int((len(jd_matched_skills) / len(jd_required_skills)) * 100)
                else:
                    jd_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", jd_text.lower()))
                    res_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", resume_text.lower()))
                    common = jd_words.intersection(res_words)
                    jd_match_score = min(int((len(common) / max(len(jd_words), 1)) * 100), 95)

            role_blueprints = {
                "Python Backend Developer": ["Python", "Flask", "FastAPI", "Django", "SQL", "REST API", "Git", "Linux"],
                "Full-Stack Web Developer": ["HTML", "HTML5", "CSS", "JavaScript", "React", "Bootstrap", "Tailwind", "SQL"],
                "Data Science & AI Engineer": ["Python", "Machine Learning", "Data Science", "Pandas", "NumPy", "Deep Learning", "NLP"],
                "Data Analyst": ["Python", "SQL", "MySQL", "Pandas", "NumPy", "Matplotlib", "DBMS"],
                "Software Engineer (Core CS)": ["Java", "C++", "Python", "Data Structures", "Algorithms", "OOP", "Operating System", "Computer Networks"],
            }

            role_scores = {}
            for role, req_skills in role_blueprints.items():
                matched_count = sum(1 for s in req_skills if s in extracted_skills)
                fit_pct = min(int((matched_count / len(req_skills)) * 100) + 15, 96) if matched_count > 0 else 20
                role_scores[role] = fit_pct

            sorted_roles = sorted(role_scores.items(), key=lambda x: x[1], reverse=True)
            best_role, best_score = sorted_roles[0]

            skill_score = min(len(extracted_skills) * 4, 60)
            contact_score = (10 if extracted_email != "Not Found in PDF" else 0) + (
                10 if extracted_mobile != "Not Found in PDF" else 0
            )
            degree_score = 10 if extracted_degree != "Not Mentioned" else 0

            sections = ["experience", "projects", "internship", "certifications", "education"]
            found_sections = sum(1 for sec in sections if sec in resume_text.lower())
            section_score = min(found_sections * 2, 10)

            base_ats_score = skill_score + contact_score + degree_score + section_score

            if jd_match_score is not None:
                calculated_score = int((base_ats_score * 0.5) + (jd_match_score * 0.5))
            else:
                calculated_score = base_ats_score

            # Save record to SQLite once per unique file + score combination
            record_key = f"{uploaded_file.name}_{calculated_score}"
            if st.session_state.last_saved_key != record_key:
                save_analysis_record(
                    extracted_name,
                    extracted_email,
                    extracted_mobile,
                    extracted_degree,
                    best_role,
                    calculated_score,
                    extracted_skills,
                )
                st.session_state.last_saved_key = record_key

            st.success(f"✅ Analysis Ready for **{extracted_name}** | Best Fit: **{best_role} ({best_score}%)**")

            kpi1, kpi2, kpi3, kpi4 = st.columns(4)
            kpi1.metric("Overall ATS Score", f"{calculated_score}%", delta=f"Target: {st.session_state.ats_threshold}%")
            kpi2.metric("Skills Detected", f"{len(extracted_skills)}", delta="Verified Tokens")
            kpi3.metric("Top Role Fit", f"{best_score}%", delta=best_role)
            kpi4.metric(
                "JD Alignment",
                f"{jd_match_score}%" if jd_match_score is not None else "General Mode",
                delta="Targeted" if jd_match_score is not None else "No JD Uploaded",
            )

            tab1, tab2, tab3, tab4 = st.tabs([
                "📊 Overview & Role Fit",
                "🛠️ Skills & JD Gap Analysis",
                "🚀 Career Workflow & Export",
                "🎥 Interview Growth Hub",
            ])

            with tab1:
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("**Basic Profile Information 👀**")
                    st.markdown(f"**👤 Candidate Name:** {extracted_name}")
                    st.markdown(f"**📧 Email Address:** {extracted_email}")
                    st.markdown(f"**📱 Contact Number:** {extracted_mobile}")
                    st.markdown(f"**🎓 Target Degree:** {extracted_degree}")
                    st.markdown(f"**📄 Total Document Pages:** {total_pages}")

                    st.subheader("**AI ATS Compatibility Rating 📈**")
                    st.progress(calculated_score / 100.0)
                    if calculated_score >= st.session_state.ats_threshold:
                        st.success(f"Shortlisted! Score ({calculated_score}%) meets your {st.session_state.ats_threshold}% threshold.")
                    else:
                        st.warning(f"Below Threshold ({st.session_state.ats_threshold}%). Check the Skills & JD tab to optimize.")

                with col2:
                    st.subheader("**Role Eligibility Mapping 🎯**")
                    st.caption(f"🏆 Top Recommended Role: **{best_role} ({best_score}%)**")
                    for role, score in sorted_roles:
                        st.progress(score / 100.0, text=f"{role}: {score}% Fit")

            with tab2:
                st.subheader("**Interactive Skills Tag Editor & Categorized Breakdown 🛠️**")
                if extracted_skills:
                    st_tags(
                        label="Add or remove skills below to simulate profile updates:",
                        text="Type a skill & press Enter",
                        value=extracted_skills,
                        key="1",
                    )

                    pills_html = "".join([f'<span class="skill-pill">{s}</span>' for s in extracted_skills])
                    st.markdown(pills_html, unsafe_allow_html=True)
                    st.write("")

                    cat_cols = st.columns(3)
                    idx = 0
                    for category, cat_skills in SKILL_CATEGORIES.items():
                        matched_in_cat = [s for s in cat_skills if s in extracted_skills]
                        if matched_in_cat:
                            with cat_cols[idx % 3]:
                                st.markdown(f"**{category}**")
                                st.success(", ".join(matched_in_cat))
                            idx += 1
                else:
                    st.warning("No matching technical skills from the master list were detected in this PDF.")

                st.subheader("**AI Skill Gap Analysis & JD Comparison 🔍**")
                col_gap1, col_gap2 = st.columns(2)

                if jd_text.strip():
                    with col_gap1:
                        if jd_matched_skills:
                            st.success(f"Matched JD Skills: {', '.join(jd_matched_skills)}")
                        else:
                            st.warning("No exact master skills matched from JD.")
                    with col_gap2:
                        if jd_missing_skills:
                            st.error(f"Missing Skills Required by JD: {', '.join(jd_missing_skills)}")
                        else:
                            st.info("Great job! Your resume covers the key technical skills in this JD.")
                else:
                    default_missing = [
                        s
                        for s in ["Docker", "Kubernetes", "AWS", "REST API", "React"]
                        if s not in extracted_skills
                    ]
                    with col_gap1:
                        st.error(f"Missing Key Industry Tech: {', '.join(default_missing[:3]) or 'None'}")
                    with col_gap2:
                        st.info("Tip: Paste a Job Description above to see exact missing keywords for that specific job!")

            with tab3:
                st.subheader("**Smart Career Domain Recommendations 🚀**")
                st.warning(f"Primary Path Alignment: {best_role} ({best_score}% Match)")

                st.subheader("**Application Workflow Management 🗺️**")
                st.markdown(
                    "`Applied` ➡️ `AI Screening [Passed]` ➡️ `ATS Shortlisted 🌟` ➡️ `Technical Evaluation` ➡️ `Hiring Matrix Board`"
                )

                st.subheader("**Corporate Action Controls 💼**")
                decision = st.radio(
                    "HR Pipeline Decision (Interactive Simulation):",
                    [
                        "Shortlist Profile for Technical Interview",
                        "Hold Profile for Future Pools",
                        "Flag Out of Target Framework",
                    ],
                )
                st.caption(f"Current Pipeline Status: **{decision}**")

                st.subheader("**Download Comprehensive Performance Blueprint 📥**")
                report_text = (
                    "AI ATS EVALUATION DOSSIER\n"
                    f"Candidate Name: {extracted_name}\n"
                    f"Email: {extracted_email}\n"
                    f"Contact: {extracted_mobile}\n"
                    f"Top Role Match: {best_role} ({best_score}%)\n"
                    f"ATS Score: {calculated_score}%\n"
                    f"Captured Skill-Set: {', '.join(extracted_skills) or 'None'}\n"
                    f"Missing Components: {', '.join(jd_missing_skills) if jd_text.strip() else 'N/A (No JD Provided)'}"
                )
                st.download_button(
                    label="Generate TXT Assessment Report",
                    data=report_text,
                    file_name=f"ATS_Report_{extracted_name.replace(' ', '_')}.txt",
                    mime="text/plain",
                )

            with tab4:
                st.subheader("**Recommended Professional Growth Paths 🎥**")
                col_v1, col_v2 = st.columns(2)
                with col_v1:
                    st.markdown(
                        "🎬 **[System Design & Architecture For Beginners (FreeCodeCamp)](https://www.youtube.com/watch?v=F2FmTdLtb_4)**"
                    )
                    st.write("Understand how corporate enterprise software architectures are built and scaled globally.")
                with col_v2:
                    st.markdown(
                        "🎬 **[How to Crack Technical Coding Interviews (Google Engineers)](https://www.youtube.com/watch?v=XKu_SEDAykw)**"
                    )
                    st.write("Learn data structures patterns, algorithmic optimizations, and whiteboarding hacks.")

    elif choice == "Feedback":
        st.subheader("User Feedback Portal 📝")
        feed_name = st.text_input("Your Name", value=user["name"])
        feed_email = st.text_input("Your Email", value=user["id"] if "@" in user["id"] else "")
        feed_score = st.slider("Rate your experience (1 to 5)", 1, 5, 5)
        comments = st.text_area("Your Comments/Suggestions")
        if st.button("Submit Feedback"):
            if feed_name and comments:
                st.success(f"Thank you for your valuable feedback, {feed_name}!")
            else:
                st.warning("Please enter your name and comments before submitting.")

    elif choice == "About":
        st.subheader("About the AI Resume Analyzer Application")
        st.write(
            "This is a dynamic AI-powered Resume Analyzer built using Python, Streamlit, and SQLite. It parses candidate profiles, evaluates skill competencies, calculates profile matching scores against Job Descriptions, and provides custom learning recommendations."
        )

    elif choice == "Admin Dashboard":
        if user["role"] != "Admin":
            st.error("Access Denied: Admin privileges required.")
            st.stop()

        st.subheader("Enterprise Recruitment Analytics Dashboard 📊")
        st.info("Live SQLite Database Records & Recruitment Intake Analytics")

        records_df = fetch_all_records()
        if not records_df.empty:
            st.markdown("### 📋 Saved Candidate Evaluations (SQLite)")
            st.dataframe(records_df, use_container_width=True)
        else:
            st.caption("No candidate resumes analyzed yet in this database instance. Upload a resume in the User Portal to populate live records.")

        st.markdown("### Applications Domain Intake Trends")
        fields_data = ["Data Science", "Web Development", "Android App", "UI/UX Design"]
        count_data = list(range(15, 55, 10))

        mock_chart_df = pd.DataFrame(
            {"Applications Count": count_data, "Domain Fields": fields_data}
        ).set_index("Domain Fields")

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("#### Intake Volume Bar Distribution")
            st.bar_chart(mock_chart_df)
        with col_c2:
            st.markdown("#### Systems Trend Line Analysis")
            st.line_chart(mock_chart_df)


if __name__ == "__main__":
    run()
