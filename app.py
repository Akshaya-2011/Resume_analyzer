import streamlit as st
import fitz  # PyMuPDF
import re
import pandas as pd
import base64

# =========================
# BACKGROUND IMAGE FUNCTION
# =========================
def set_bg_local_image(image_file):
    with open(image_file, "rb") as f:
        img_bytes = f.read()
    encoded = base64.b64encode(img_bytes).decode()

    css = f"""
    <style>
    .stApp {{
        background-image: url("data:image/jpeg;base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: white;
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: #00BFFF !important;
        text-shadow: 1px 1px 2px black;
    }}
    .stFileuploade{{
     color:White!important;
    }}
    .stTable {{
        background-color: rgba(0, 0, 0, 0.6);
        color: white !important;
        border-radius: 10px;
    }}
    .stDataFrame, .stTable td, .stTable th {{
        color: white !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# =========================
# PDF TEXT EXTRACTION
# =========================
def extract_text_from_pdf(uploaded_file):
    text = ""
    with fitz.open(stream=uploaded_file.read(), filetype="pdf") as doc:
        for page in doc:
            text += page.get_text()
    return text


# =========================
# CLEANING FUNCTION
# =========================
def clean_text(text):
    return re.sub(r'\s+', ' ', text).strip().lower()


# =========================
# SPLIT PROJECTS
# =========================
def split_into_projects(text):
    # Only capture chunks after "project", "experience", or "internship"
    matches = re.findall(r"(?:project|experience|internship)[:\-]?\s+(.*?)(?=(?:project|experience|internship|skills|education|$))",
                         text, flags=re.IGNORECASE | re.DOTALL)
    
    # Clean and return only meaningful project descriptions
    projects = [m.strip() for m in matches if len(m.strip()) > 30]
    return projects



# =========================
# SKILL MATCH FUNCTION
# =========================
def find_skills_in_text(required_skills, text):
    found_skills = []
    missing_skills = []
    for skill in required_skills:
        if skill.lower() in text:
            found_skills.append(skill)
        else:
            missing_skills.append(skill)
    return found_skills, missing_skills


# =========================
# MAIN APP
# =========================
st.set_page_config(page_title="ATS + Project Scanner", layout="wide")

# ✅ Background image
set_bg_local_image("background.jpg")

st.title("📄 Smart Resume Screening and Project Analyzer")

# File Upload
uploaded_file = st.file_uploader("📄 Upload Resume (PDF)", type=["pdf"])

# Required Skills Input
skills_input = st.text_input("🛠 Enter required skills (comma-separated):")
required_skills = [s.strip().lower() for s in skills_input.split(",") if s.strip()]

if uploaded_file and required_skills:
    with st.spinner("Analyzing resume... ⏳"):
        resume_text = extract_text_from_pdf(uploaded_file)
        cleaned_resume_text = clean_text(resume_text)

        # Skill Analysis
        found_skills, missing_skills = find_skills_in_text(required_skills, cleaned_resume_text)

        # Project Analysis
        projects = split_into_projects(cleaned_resume_text)
        matched_projects = [p for p in projects if any(skill in p for skill in found_skills)]
        unmatched_projects = [p for p in projects if p not in matched_projects]

        # =========================
        # RESULTS SECTION
        # =========================
        st.subheader("📊 Skills Analysis")
        skills_df = pd.DataFrame({
            "Skill": required_skills,
            "Status": ["✅ Matched" if s in found_skills else "❌ Missing" for s in required_skills]
        })
        st.table(skills_df)

        st.subheader("📂 Project Analysis")
        if projects:
            proj_data = []
            for proj in projects:
                status = "✅ Matched" if proj in matched_projects else "❌ Not Matched"
                proj_data.append({
                    "Project": proj[:150] + ("..." if len(proj) > 150 else ""),
                    "Status": status
                })
            projects_df = pd.DataFrame(proj_data)
            st.table(projects_df)
        else:
            st.write("⚠️ No clear projects detected in the resume.")

        # =========================
        # FINAL RECOMMENDATION
        # =========================
        st.subheader("🎯 Final Recommendation")
        if not missing_skills and matched_projects:
            st.success("🎉 The resume is perfect for this job! ✅")
        elif not missing_skills:
            st.info("👍 The resume has all required skills, but projects do not explicitly match.")
        elif matched_projects:
            st.warning("⚠️ The resume has relevant projects, but some required skills are missing.")
        else:
            st.error("❌ The resume does not fully match the job requirements.")
