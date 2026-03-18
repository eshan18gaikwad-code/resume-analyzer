import streamlit as st
import pandas as pd
from extractor import extract_text_from_pdf, extract_text_from_textbox
from matcher import match_resume_to_job
from bulk_processor import process_bulk_resumes, process_csv_excel, filter_top_candidates
from analytics import plot_score_distribution, plot_top_candidates, plot_skills_gap, plot_score_gauge
from ai_summary import get_ai_summary

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main { background-color: #F8F9FA; }
    .stButton>button {
        background-color: #6C63FF;
        color: white;
        border-radius: 10px;
        padding: 10px 24px;
        border: none;
        font-weight: bold;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #5A52D5;
        color: white;
    }
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        text-align: center;
    }
    .skill-matched {
        background-color: #D4EDDA;
        color: #155724;
        padding: 5px 12px;
        border-radius: 20px;
        display: inline-block;
        margin: 3px;
        font-size: 13px;
    }
    .skill-missing {
        background-color: #F8D7DA;
        color: #721C24;
        padding: 5px 12px;
        border-radius: 20px;
        display: inline-block;
        margin: 3px;
        font-size: 13px;
    }
    .section-header {
        background: linear-gradient(90deg, #6C63FF, #A78BFA);
        color: white;
        padding: 12px 20px;
        border-radius: 10px;
        margin: 15px 0;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.image("https://img.icons8.com/color/96/resume.png", width=80)
st.sidebar.title("AI Resume Analyzer")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["Single Resume Analyzer", "Bulk Resume Analyzer", "Analytics Dashboard"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("Built with Python, NLP & ML")

# ─────────────────────────────────────────
# PAGE 1 — SINGLE RESUME ANALYZER
# ─────────────────────────────────────────
if page == "Single Resume Analyzer":
    st.markdown('<div class="section-header">📄 Single Resume Analyzer</div>', unsafe_allow_html=True)
    st.write("Analyze one resume against a job description with AI powered insights.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Step 1 — Upload Resume")
        upload_option = st.radio("Choose input type:", ["Upload PDF", "Paste Text"])
        resume_text = ""
        if upload_option == "Upload PDF":
            uploaded_file = st.file_uploader("Upload resume PDF", type=["pdf"])
            if uploaded_file:
                resume_text = extract_text_from_pdf(uploaded_file)
                st.session_state["single_resume"] = resume_text
                st.success("Resume uploaded successfully!")
            elif "single_resume" in st.session_state:
                resume_text = st.session_state["single_resume"]
                st.success("Resume already loaded!")
        else:
            resume_text = extract_text_from_textbox(
                st.text_area("Paste resume text here:", height=200)
            )

    with col2:
        st.subheader("Step 2 — Job Description")
        job_text = st.text_area("Paste job description here:",
            value=st.session_state.get("single_job", ""),
            height=230,
            key="job_input")
        st.session_state["single_job"] = job_text

    st.markdown("---")

    if st.button("Analyze Resume"):
        if not resume_text:
            st.error("Please upload or paste your resume!")
        elif not job_text:
            st.error("Please paste a job description!")
        else:
            with st.spinner("Analyzing resume..."):
                score, matched, missing = match_resume_to_job(resume_text, job_text)
                st.session_state["single_score"] = score
                st.session_state["single_matched"] = matched
                st.session_state["single_missing"] = missing
                st.session_state["single_resume"] = resume_text
                st.session_state["single_job"] = job_text

    if "single_score" in st.session_state:
        score = st.session_state["single_score"]
        matched = st.session_state["single_matched"]
        missing = st.session_state["single_missing"]
        resume_text = st.session_state.get("single_resume", "")
        job_text = st.session_state["single_job"]

        st.markdown('<div class="section-header">Your Results</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.plotly_chart(plot_score_gauge(score), use_container_width=True)
        with col2:
            st.metric("Matched Skills", len(matched))
        with col3:
            st.metric("Missing Skills", len(missing))

        if score >= 70:
            st.success("Strong match! This candidate is a great fit!")
        elif score >= 40:
            st.warning("Decent match. Some skills need improvement.")
        else:
            st.error("Low match. Significant skill gaps found.")

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Matched Skills")
            if matched:
                skills_html = " ".join([f'<span class="skill-matched">{s}</span>' for s in matched])
                st.markdown(skills_html, unsafe_allow_html=True)
            else:
                st.info("No matching skills found.")

        with col2:
            st.subheader("Missing Skills")
            if missing:
                skills_html = " ".join([f'<span class="skill-missing">{s}</span>' for s in missing])
                st.markdown(skills_html, unsafe_allow_html=True)
            else:
                st.success("No missing skills!")

        st.markdown("---")
        st.subheader("🤖 AI Powered Analysis")
        with st.spinner("Getting AI insights..."):
            try:
                summary = get_ai_summary(resume_text, job_text, score, matched, missing)
                st.info(summary)
            except Exception as e:
                st.warning(f"AI summary unavailable: {str(e)}")

# ─────────────────────────────────────────
# PAGE 2 — BULK RESUME ANALYZER
# ─────────────────────────────────────────
elif page == "Bulk Resume Analyzer":
    st.markdown('<div class="section-header">🗂 Bulk Resume Analyzer</div>', unsafe_allow_html=True)
    st.write("Upload multiple resumes and find the best candidates instantly.")

    job_text = st.text_area(
        "Paste Job Description here:",
        value=st.session_state.get("bulk_job", ""),
        height=150,
        key="bulk_job_input"
    )
    st.session_state["bulk_job"] = job_text

    # Upload type selection
    upload_type = st.radio(
        "Choose upload type:",
        ["Multiple PDFs", "CSV / Excel file"],
        horizontal=True
    )

    if upload_type == "Multiple PDFs":
        uploaded_files = st.file_uploader(
            "Upload multiple resume PDFs",
            type=["pdf"],
            accept_multiple_files=True
        )
        csv_file = None
        if uploaded_files:
            st.session_state["bulk_files_count"] = len(uploaded_files)
    else:
        csv_file = st.file_uploader(
            "Upload CSV or Excel file (must have a resume text column)",
            type=["csv", "xlsx", "xls"]
        )
        uploaded_files = None
        if csv_file:
            st.session_state["bulk_files_count"] = "CSV/Excel"

    col1, col2 = st.columns(2)
    with col1:
        top_percent = st.slider(
            "Show top % candidates",
            10, 100,
            st.session_state.get("bulk_percent", 20),
            key="bulk_percent_slider"
        )
        st.session_state["bulk_percent"] = top_percent
    with col2:
        st.metric(
            "Resumes Uploaded",
            st.session_state.get("bulk_files_count", 0)
        )

    st.markdown("---")

    if st.button("Analyze All Resumes"):
        if not job_text:
            st.error("Please paste a job description!")
        elif upload_type == "Multiple PDFs" and not uploaded_files:
            st.error("Please upload at least one PDF!")
        elif upload_type == "CSV / Excel file" and not csv_file:
            st.error("Please upload a CSV or Excel file!")
        else:
            if upload_type == "Multiple PDFs":
                with st.spinner(f"Processing {len(uploaded_files)} resumes..."):
                    df = process_bulk_resumes(uploaded_files, job_text)
            else:
                with st.spinner("Processing CSV/Excel file..."):
                    df = process_csv_excel(csv_file, job_text)
            st.session_state["bulk_df"] = df
            st.session_state["bulk_top_percent"] = top_percent
            st.success(f"Processed {len(df)} resumes successfully!")

    if "bulk_df" in st.session_state:
        df = st.session_state["bulk_df"]
        top_percent = st.session_state.get("bulk_top_percent", 20)

        filtered_df = filter_top_candidates(df, top_percent)
        st.subheader(f"Top {top_percent}% Candidates ({len(filtered_df)} of {len(df)})")
        st.dataframe(
            filtered_df,
            use_container_width=True,
            column_config={
                "Match Score (%)": st.column_config.ProgressColumn(
                    "Match Score (%)",
                    min_value=0,
                    max_value=100,
                    format="%.2f%%"
                )
            }
        )

        st.subheader("All Candidates Ranked")
        st.dataframe(
            df,
            use_container_width=True,
            column_config={
                "Match Score (%)": st.column_config.ProgressColumn(
                    "Match Score (%)",
                    min_value=0,
                    max_value=100,
                    format="%.2f%%"
                )
            }
        )

        csv = df.to_csv(index=False)
        st.download_button(
            label="Download Results as CSV",
            data=csv,
            file_name="resume_analysis_results.csv",
            mime="text/csv"
        )

# ─────────────────────────────────────────
# PAGE 3 — ANALYTICS DASHBOARD
# ─────────────────────────────────────────
elif page == "Analytics Dashboard":
    st.markdown('<div class="section-header">📊 Analytics Dashboard</div>', unsafe_allow_html=True)

    if "bulk_df" not in st.session_state:
        st.warning("No data yet! Please run Bulk Resume Analyzer first.")
        st.info("Go to Bulk Resume Analyzer → upload resumes → then come back here.")
    else:
        df = st.session_state["bulk_df"]

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Candidates", len(df))
        with col2:
            st.metric("Average Score", f"{df['Match Score (%)'].mean():.1f}%")
        with col3:
            st.metric("Top Score", f"{df['Match Score (%)'].max():.1f}%")
        with col4:
            st.metric("Lowest Score", f"{df['Match Score (%)'].min():.1f}%")

        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(plot_score_distribution(df), use_container_width=True)
        with col2:
            st.plotly_chart(plot_top_candidates(df), use_container_width=True)

        st.markdown("---")

        skills_gap_fig = plot_skills_gap(df)
        if skills_gap_fig:
            st.plotly_chart(skills_gap_fig, use_container_width=True)
        else:
            st.info("No skills gap data available.")