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


init_db()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = {"id": "guest", "name": "Guest User", "role": "Guest"}
if "ui_theme" not in st.session_state:
    st.session_state.ui_theme = "Ocean Light"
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
                    st.warning("Sab fields bharo.")
                elif not create_user(clean_email, new_name.strip(), new_pass):
                    st.error("Ye email pehle se registered hai.")
                else:
                    st.success("Account ban gaya! Ab Login tab se sign in karein.")


def run():
    apply_dynamic_theme()
    user = st.session_state.current_user

    st.markdown(
        f"""
        <div class="hero-banner">
            <h1>AI Resume Analyzer & Recruitment Dashboard</h1>
            <p>Mode: <b>{user['name']}</b> ({user['role']}) • Target ATS: <b>{st.session_state.ats_threshold}%</b></p>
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

    with st.sidebar.expander("Workspace Settings", expanded=False):
        st.session_state.ui_theme = st.selectbox(
            "Theme",
            ["Ocean Light", "Royal Lavender", "Dark Cyber"],
            index=["Ocean Light", "Royal Lavender", "Dark Cyber"].index(st.session_state.ui_theme),
        )
        st.session_state.ats_threshold = st.slider(
            "ATS Shortlist Threshold (%)",
            min_value=50,
            max_value=95,
            value=st.session_state.ats_threshold,
            step=5,
        )

    st.sidebar.markdown("---")
    st.sidebar.caption("Built by Sneha Bhusari • SQLite Enabled")

    if choice == "User Portal":
        st.subheader("Upload Resume & Target Job Description")

        col_up1, col_up2 = st.columns(2)
        with col_up1:
            uploaded_file = st.file_uploader("1. Upload Resume (PDF)", type=["pdf"])
        with col_up2:
            jd_option = st.radio(
                "2. Target Job Description (Optional)",
                ["Paste JD Text", "Upload JD File (PDF/TXT)"],
                horizontal=True,
            )
            jd_text = ""
            if jd_option == "Paste JD Text":
                jd_text = st.text_area(
                    "Paste Job Description",
                    height=105,
                    placeholder="e.g., Looking for Python, SQL, React, REST API, Git...",
                )
            else:
                jd_file = st.file_uploader("Upload JD (PDF or TXT)", type=["pdf", "txt"])
                if jd_file is not None:
                    if jd_file.name.endswith(".pdf"):
                        jd_text, _ = extract_pdf_text(jd_file)
                    else:
                        jd_text = jd_file.read().decode("utf-8", errors="ignore")

        if uploaded_file is not None:
            resume_text, total_pages = extract_pdf_text(uploaded_file)

            if not resume_text.strip():
                st.error("Is PDF se text extract nahi ho paaya. Kripya text-based PDF upload karein.")
                st.stop()

            email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", resume_text)
            extracted_email = email_match.group(0) if email_match else "Not Found in PDF"

            phone_match = re.search(r"(?:\+91[\s\-]?|0)?[6-9]\d{4}[\s\-]?\d{5}", resume_text)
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
                if re.search(pattern, resume_text, re.IGNORECASE) and skill not in extracted_skills:
                    extracted_skills.append(skill)

            jd_required_skills = []
            jd_matched_skills = []
            jd_missing_skills = []
            jd_match_score = None

            if jd_text.strip():
                for skill in ALL_MASTER_SKILLS:
                    pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"
                    if re.search(pattern, jd_text, re.IGNORECASE) and skill not in jd_required_skills:
                        jd_required_skills.append(skill)

                if jd_required_skills:
                    jd_matched_skills = [s for s in jd_required_skills if s in extracted_skills]
                    jd_missing_skills = [s for s in jd_required_skills if s not in extracted_skills]
                    jd_match_score = round((len(jd_matched_skills) / len(jd_required_skills)) * 100)
                else:
                    jd_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", jd_text.lower()))
                    res_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", resume_text.lower()))
                    common = jd_words.intersection(res_words)
                    jd_match_score = round((len(common) / max(len(jd_words), 1)) * 100)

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
                role_scores[role] = round((matched_count / len(req_skills)) * 100)

            sorted_roles = sorted(role_scores.items(), key=lambda x: x[1], reverse=True)
            best_role, best_score = sorted_roles[0]

            # Honest rule-based ATS score out of 100:
            # 60 pts skills (3 pts per skill, max 60) + 20 pts contact + 10 pts degree + 10 pts key sections
            skill_score = min(len(extracted_skills) * 3, 60)
            contact_score = (10 if extracted_email != "Not Found in PDF" else 0) + (
                10 if extracted_mobile != "Not Found in PDF" else 0
            )
            degree_score = 10 if extracted_degree != "Not Mentioned" else 0

            sections = ["experience", "projects", "internship", "certifications", "education"]
            found_sections = sum(1 for sec in sections if sec in resume_text.lower())
            section_score = min(found_sections * 2, 10)

            base_ats_score = skill_score + contact_score + degree_score + section_score
            calculated_score = (
                round((base_ats_score * 0.5) + (jd_match_score * 0.5))
                if jd_match_score is not None
                else base_ats_score
            )

            record_key = f"{uploaded_file.name}_{calculated_score}_{best_role}"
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

            st.success(f"Analysis ready for **{extracted_name}** — Top Role Match: **{best_role} ({best_score}%)**")

            kpi1, kpi2, kpi3, kpi4 = st.columns(4)
            kpi1.metric("ATS Score", f"{calculated_score}%", delta=f"Target: {st.session_state.ats_threshold}%")
            kpi2.metric("Skills Found", f"{len(extracted_skills)}")
            kpi3.metric("Top Role Fit", f"{best_score}%", delta=best_role)
            kpi4.metric(
                "JD Match",
                f"{jd_match_score}%" if jd_match_score is not None else "No JD",
            )

            tab1, tab2, tab3, tab4 = st.tabs([
                "Overview & Role Fit",
                "Skills & JD Gap",
                "Workflow & Export",
                "Interview Prep",
            ])

            with tab1:
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("#### Candidate Details")
                    st.write(f"**Name:** {extracted_name}")
                    st.write(f"**Email:** {extracted_email}")
                    st.write(f"**Phone:** {extracted_mobile}")
                    st.write(f"**Degree:** {extracted_degree}")
                    st.write(f"**Pages:** {total_pages}")

                    st.markdown("#### Threshold Status")
                    st.progress(calculated_score / 100.0)
                    if calculated_score >= st.session_state.ats_threshold:
                        st.success(f"Meets threshold ({st.session_state.ats_threshold}%).")
                    else:
                        st.warning(f"Below threshold ({st.session_state.ats_threshold}%).")

                with col2:
                    st.markdown("#### Role Match Breakdown")
                    for role, score in sorted_roles:
                        st.progress(score / 100.0, text=f"{role}: {score}%")

            with tab2:
                st.markdown("#### Detected Skills")
                if extracted_skills:
                    st_tags(
                        label="Edit skills to preview updates:",
                        text="Type skill & press Enter",
                        value=extracted_skills,
                        key="skills_tag_editor",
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
                                st.write(", ".join(matched_in_cat))
                            idx += 1
                else:
                    st.info("Master skill list se koi skill match nahi hui.")

                st.markdown("#### JD Skill Gap")
                if jd_text.strip():
                    col_g1, col_g2 = st.columns(2)
                    with col_g1:
                        st.write("**Matched with JD:**", ", ".join(jd_matched_skills) if jd_matched_skills else "None")
                    with col_g2:
                        st.write("**Missing from Resume (for this JD):**", ", ".join(jd_missing_skills) if jd_missing_skills else "None")
                else:
                    st.caption("JD paste ya upload karne par exact missing skills yahan dikhenge.")

            with tab3:
                st.markdown("#### Hiring Stage Simulation")
                decision = st.radio(
                    "Stage:",
                    ["Shortlist for Technical Round", "Hold for Future Role", "Not Fit for Current Role"],
                )
                st.caption(f"Selected stage: **{decision}**")

                st.markdown("#### Export Report")
                report_text = (
                    "AI RESUME ANALYSIS REPORT\n"
                    f"Name: {extracted_name}\n"
                    f"Email: {extracted_email}\n"
                    f"Phone: {extracted_mobile}\n"
                    f"Top Role: {best_role} ({best_score}%)\n"
                    f"ATS Score: {calculated_score}%\n"
                    f"Skills: {', '.join(extracted_skills) or 'None'}\n"
                    f"JD Missing Skills: {', '.join(jd_missing_skills) if jd_text.strip() else 'No JD provided'}\n"
                )
                st.download_button(
                    label="Download TXT Report",
                    data=report_text,
                    file_name=f"ATS_Report_{extracted_name.replace(' ', '_')}.txt",
                    mime="text/plain",
                )

            with tab4:
                st.markdown("#### Learning Resources")
                st.markdown("- [System Design & Architecture For Beginners (FreeCodeCamp)](https://www.youtube.com/watch?v=F2FmTdLtb_4)")
                st.markdown("- [How to Crack Technical Coding Interviews (Google Engineers)](https://www.youtube.com/watch?v=XKu_SEDAykw)")

    elif choice == "Feedback":
        st.subheader("Feedback")
        feed_name = st.text_input("Name", value="" if user["role"] == "Guest" else user["name"])
        feed_email = st.text_input("Email", value=user["id"] if "@" in user["id"] else "")
        feed_score = st.slider("Rating (1 to 5)", 1, 5, 4)
        comments = st.text_area("Comments / Suggestions")
        if st.button("Submit Feedback"):
            if feed_name.strip() and comments.strip():
                st.success(f"Shukriya {feed_name}, aapka feedback ({feed_score}/5) submit ho gaya.")
            else:
                st.warning("Kripya naam aur comments likhein.")

    elif choice == "About":
        st.subheader("About")
        st.write(
            "Ye Streamlit aur SQLite par bana ek Resume Analyzer hai jo PDF resumes se contact info, skills aur role alignment nikaalta hai, aur optional Job Description ke saath skill gap compare karta hai."
        )

    elif choice == "Admin Dashboard":
        if user["role"] != "Admin":
            st.error("Ye section sirf Admin ke liye hai. Kripya sidebar se Admin account se login karein.")
            st.stop()

        st.subheader("Admin Dashboard")
        records_df = fetch_all_records()
        if not records_df.empty:
            st.markdown("#### Saved Candidate Records")
            st.dataframe(records_df, use_container_width=True)
        else:
            st.info("Abhi koi resume record database mein save nahi hua hai.")

        st.markdown("#### Domain Intake Overview")
        fields_data = ["Data Science", "Web Development", "Android App", "UI/UX Design"]
        count_data = [25, 40, 15, 20]
        chart_df = pd.DataFrame({"Applications": count_data, "Domain": fields_data}).set_index("Domain")

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.bar_chart(chart_df)
        with col_c2:
            st.line_chart(chart_df)


if __name__ == "__main__":
    run()
