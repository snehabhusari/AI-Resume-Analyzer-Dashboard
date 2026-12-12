import hashlib
import io
import re
import time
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

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #f0f2f6 0%, #dbe2ef 100%); 
    }
    div.stButton > button:hover {
        transform: scale(1.05);
        background-color: #007bff;
        color: white;
        transition: 0.3s;
    }
    div[data-testid="stVerticalBlock"] {
        background: rgba(255, 255, 255, 0.7);
        padding: 20px;
        border-radius: 15px;
        backdrop-filter: blur(5px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()


# Initialize Session State for Authentication
if "users_db" not in st.session_state:
    st.session_state.users_db = {
        "admin": {
            "name": "Sneha Bhusari (Admin)",
            "password": hash_password("sneha123"),
            "role": "Admin",
        },
        "demo@user.com": {
            "name": "Demo Candidate",
            "password": hash_password("user123"),
            "role": "Candidate",
        },
    }

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = None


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
    st.markdown(
        "<h1 style='text-align: center; color: #021659;'>AI Resume Analyzer & Recruitment Portal 🔐</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align: center; color: #333;'>Sign in to analyze resumes, match Job Descriptions, or access the Recruiter Admin Dashboard.</p>",
        unsafe_allow_html=True,
    )

    col_left, col_center, col_right = st.columns([1, 1.4, 1])
    with col_center:
        tab_login, tab_signup = st.tabs(["🔑 Login", "📝 Create Account"])

        with tab_login:
            login_id = st.text_input("Email or Username", placeholder="e.g., demo@user.com or admin")
            login_pass = st.text_input("Password", type="password", placeholder="Enter password")

            if st.button("Login", use_container_width=True):
                user_record = st.session_state.users_db.get(login_id.strip())
                if user_record and user_record["password"] == hash_password(login_pass):
                    st.session_state.logged_in = True
                    st.session_state.current_user = {
                        "id": login_id.strip(),
                        "name": user_record["name"],
                        "role": user_record["role"],
                    }
                    st.success(f"Welcome back, {user_record['name']}!")
                    time.sleep(0.6)
                    st.rerun()
                else:
                    st.error("Invalid Username/Email or Password.")

            st.caption("💡 **Quick Test Credentials:**")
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
                elif clean_email in st.session_state.users_db:
                    st.error("An account with this email already exists. Please login.")
                else:
                    st.session_state.users_db[clean_email] = {
                        "name": new_name.strip(),
                        "password": hash_password(new_pass),
                        "role": "Candidate",
                    }
                    st.success("Account created successfully! Switch to the Login tab to sign in.")


def run():
    if not st.session_state.logged_in:
        auth_screen()
        return

    user = st.session_state.current_user

    st.markdown(
        "<h1 style='text-align: center; color: #021659;'>AI Resume Analyzer & Recruitment Dashboard 🤖</h1>",
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(f"### 👋 Welcome, {user['name']}")
    st.sidebar.markdown(f"**Role:** `{user['role']}`")
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.current_user = None
        st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown("# Navigation")

    if user["role"] == "Admin":
        activities = ["Admin Dashboard", "User Portal", "Feedback", "About"]
    else:
        activities = ["User Portal", "Feedback", "About"]

    choice = st.sidebar.selectbox("Choose among the given options:", activities)
    st.sidebar.markdown("<b>Built with 🤍 by Sneha Bhusari</b>", unsafe_allow_html=True)
    st.sidebar.markdown(
        '<p>ATS Engine Status: <span style="color:green;font-weight:bold;">Online</span></p>',
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("<p>Processed Records: <b>1,482</b></p>", unsafe_allow_html=True)

    if choice == "User Portal":
        st.subheader("Candidate Zone - Upload Resume & Job Description")

        col_up1, col_up2 = st.columns(2)
        with col_up1:
            uploaded_file = st.file_uploader("1. Upload your Resume (PDF format only)", type=["pdf"])
        with col_up2:
            jd_option = st.radio("2. Add Target Job Description (Optional):", ["Paste JD Text", "Upload JD File (PDF/TXT)"], horizontal=True)
            jd_text = ""
            if jd_option == "Paste JD Text":
                jd_text = st.text_area("Paste Job Description here for targeted ATS matching:", height=110, placeholder="e.g., Looking for a Python Developer with SQL, React, Git, and REST API skills...")
            else:
                jd_file = st.file_uploader("Upload JD (PDF or TXT)", type=["pdf", "txt"])
                if jd_file is not None:
                    if jd_file.name.endswith(".pdf"):
                        jd_text, _ = extract_pdf_text(jd_file)
                    else:
                        jd_text = jd_file.read().decode("utf-8", errors="ignore")

        if uploaded_file is not None:
            with st.spinner("ATS Deep-Scan Algorithm Processing Resume & JD..."):
                resume_text, total_pages = extract_pdf_text(uploaded_file)
                time.sleep(1)

            if not resume_text.strip():
                st.error("Could not extract text from this PDF. Please upload a text-based PDF (not a scanned image).")
                st.stop()

            st.header("**Resume Parsing & ATS Metrics Results 🤘**")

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

            st.success(f"Parsing Complete for: {extracted_name}")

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

            col1, col2 = st.columns(2)
            with col1:
                st.subheader("**Basic Profile Information 👀**")
                st.text(f"Candidate Name: {extracted_name}")
                st.text(f"Email Address: {extracted_email}")
                st.text(f"Contact Number: {extracted_mobile}")
                st.text(f"Target Degree: {extracted_degree}")
                st.text(f"Total Document Pages: {total_pages}")

                st.subheader("**Role Eligibility Mapping 🎯**")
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
                st.caption(f"🏆 Top Recommended Role: **{best_role} ({best_score}%)**")

                for role, score in sorted_roles[:3]:
                    st.progress(score / 100.0, text=f"{role}: {score}% Fit")

            with col2:
                st.subheader("**AI ATS Compatibility Rating 📈**")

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
                    st.metric(
                        label="JD-Targeted ATS Score",
                        value=f"{calculated_score}%",
                        delta=f"JD Skill Match: {jd_match_score}%",
                    )
                else:
                    calculated_score = base_ats_score
                    st.metric(
                        label="General ATS Score Index",
                        value=f"{calculated_score}%",
                        delta="Excellent Compatibility" if calculated_score >= 75 else "Needs Optimization",
                    )

                st.write("ATS Compatibility Progress:")
                st.progress(calculated_score / 100.0)

                if calculated_score > 75:
                    st.info("Candidate Framework Level: Advanced Professional / Strong Fresher")
                else:
                    st.info("Candidate Framework Level: Intermediate Core Engineer")

            st.subheader("**Skills Analysis & Categorized Breakdown 🛠️**")
            if extracted_skills:
                st_tags(
                    label="Extracted Resume Skills (You can add/remove tags to test):",
                    text="Type a skill & press Enter",
                    value=extracted_skills,
                    key="1",
                )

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

            st.subheader("**AI Skill Gap Analysis & Upskilling Framework 🔍**")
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

            st.subheader("**Smart Career Domain Recommendations 🚀**")
            st.warning(f"Primary Path Alignment: {best_role} ({best_score}% Match)")

            st.subheader("**Application Workflow Management 🗺️**")
            st.markdown(
                "`Applied` ➡️ `AI Screening [Passed]` ➡️ `ATS Shortlisted 🌟` ➡️ `Technical Evaluation` ➡️ `Hiring Matrix Board`"
            )

            st.subheader("**Corporate Action Controls 💼**")
            st.radio(
                "HR Pipeline Decision (Mockup System Entry):",
                [
                    "Shortlist Profile for Technical Interview",
                    "Hold Profile for Future Pools",
                    "Flag Out of Target Framework",
                ],
            )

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
            "This is a dynamic AI-powered Resume Analyzer built using Python and Streamlit. It parses candidate profiles, evaluates skill competencies, calculates profile matching scores against Job Descriptions, and provides custom learning recommendations."
        )

    elif choice == "Admin Dashboard":
        if user["role"] != "Admin":
            st.error("Access Denied: Admin privileges required.")
            st.stop()

        st.subheader("Enterprise Recruitment Analytics Dashboard 📊")
        st.info("Visualizing Analytics Data for Received Corporate Applications")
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
