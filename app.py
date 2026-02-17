import streamlit as st
import pandas as pd
import base64
import time
import datetime
import io
import random

from pyresparser import ResumeParser
from pdfminer.high_level import extract_text
from streamlit_tags import st_tags
from PIL import Image

from market_scraper import extract_top_market_skills
from rag_engine import compute_skill_gap


# ---------------- PDF Reader ---------------- #

def pdf_reader(file):
    return extract_text(file)


def show_pdf(file_path):
    with open(file_path, "rb") as f:
        base64_pdf = base64.b64encode(f.read()).decode("utf-8")

    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000"></iframe>'
    st.markdown(pdf_display, unsafe_allow_html=True)


# ---------------- Domain Detection ---------------- #

def detect_domain(skills):
    skills = [s.lower() for s in skills]

    if any(s in skills for s in ["tensorflow", "pytorch", "machine learning"]):
        return "data scientist"

    if any(s in skills for s in ["react", "node", "django"]):
        return "web developer"

    if any(s in skills for s in ["android", "kotlin"]):
        return "android developer"

    if any(s in skills for s in ["swift", "ios"]):
        return "ios developer"

    return "software engineer"


# ---------------- Streamlit App ---------------- #

st.set_page_config(page_title="AI Resume Analyzer", layout="wide")

def run():

    st.title("🚀 AI Resume Analyzer - Market Adaptive RAG Edition")

    pdf_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

    if pdf_file:

        with st.spinner("Analyzing Resume..."):
            time.sleep(2)

        save_path = f"./Uploaded_Resumes/{pdf_file.name}"
        with open(save_path, "wb") as f:
            f.write(pdf_file.getbuffer())

        show_pdf(save_path)

        resume_data = ResumeParser(save_path).get_extracted_data()

        if not resume_data:
            st.error("Could not parse resume.")
            return

        resume_text = pdf_reader(save_path)

        st.header("📌 Basic Info")

        st.write("**Name:**", resume_data.get("name"))
        st.write("**Email:**", resume_data.get("email"))
        st.write("**Pages:**", resume_data.get("no_of_pages"))

        resume_skills = resume_data.get("skills", [])

        st.subheader("🧠 Extracted Skills")
        st_tags(label="", value=resume_skills, key="skills")

        # ---- Detect Domain ---- #

        domain = detect_domain(resume_skills)
        st.success(f"Detected Domain: {domain}")

        # ---- Fetch Market Skills ---- #

        with st.spinner("Fetching Live Market Data..."):
            market_skills, skill_freq = extract_top_market_skills(domain)

        if not market_skills:
            st.warning("Could not fetch market data.")
            return

        st.subheader("🔥 Top Live Market Skills")
        st.write(market_skills)

        # ---- Compute Gap ---- #

        with st.spinner("Running RAG Skill Gap Analysis..."):
            gap_skills = compute_skill_gap(resume_skills, market_skills, skill_freq)

        st.subheader("🚀 High Impact Missing Skills")

        if gap_skills:
            for skill, score in gap_skills[:15]:
                st.write(f"• {skill}  (Impact Score: {score})")
        else:
            st.success("Your skills align strongly with market demand.")

        # ---- Resume Content Scoring ---- #

        st.subheader("📊 Resume Quality Score")

        score = 0
        sections = ["objective", "projects", "achievements", "declaration"]

        for sec in sections:
            if sec in resume_text.lower():
                score += 25

        st.progress(score / 100)
        st.success(f"Resume Structural Score: {score}/100")


if __name__ == "__main__":
    run()
