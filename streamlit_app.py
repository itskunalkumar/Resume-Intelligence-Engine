
import streamlit as st
import requests
import os

# Backend API URL
API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)

st.set_page_config(
    page_title="Resume Intelligence Engine",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Resume Intelligence Engine")
st.caption(
    "AI-powered Resume and Job Description Matching"
)

st.divider()

# Backend status
try:
    response = requests.get(
        f"{API_URL}/health",
        timeout=5
    )
    if response.ok:
        st.success("Backend connected successfully")
    else:
        st.error("Backend is not responding")
except requests.RequestException:
    st.error("Cannot connect to FastAPI backend")

st.subheader("📄 Upload Your Resume")

resume = st.file_uploader(
    "Upload PDF, DOCX or TXT",
    type=["pdf", "docx", "txt"]
)

st.subheader("💼 Job Description")

job_description = st.text_area(
    "Paste the complete Job Description",
    height=250,
    placeholder="Paste your job description here..."
)

if st.button("🚀 Analyze Resume", type="primary"):

    if resume is None:
        st.warning("Please upload your resume.")

    elif not job_description.strip():
        st.warning("Please enter a job description.")

    else:
        with st.spinner("Analyzing your resume..."):

            try:
                files = {
                    "resume": (
                        resume.name,
                        resume.getvalue(),
                        resume.type
                    )
                }

                data = {
                    "job_description": job_description
                }

                response = requests.post(
                    f"{API_URL}/analyze",
                    files=files,
                    data=data,
                    timeout=300
                )

                if response.ok:
                    result = response.json()

                    if "error" in result:
                        st.error(result["error"])
                    else:
                        st.success("Analysis completed!")

                        # Overall score
                        score = result.get(
                            "overall_match_pct", 0
                        )

                        st.subheader("🎯 Resume Match Score")

                        col1, col2 = st.columns(2)

                        with col1:
                            st.metric(
                                "Overall Match",
                                f"{score}%"
                            )

                            st.progress(
                                max(0, min(100, float(score))) / 100
                            )

                        with col2:
                            st.metric(
                                "Keyword Coverage",
                                f"{result.get('keyword_coverage_pct', 0)}%"
                            )

                        st.divider()

                        # Section scores
                        st.subheader("📊 Section-wise Scores")

                        section_scores = result.get(
                            "section_scores", {}
                        )

                        if section_scores:
                            st.bar_chart(section_scores)

                        # Matched skills
                        st.subheader("✅ Matched Skills")

                        st.write(
                            result.get("matched_skills", [])
                        )

                        # Missing skills
                        st.subheader("⚠️ Missing Required Skills")

                        st.write(
                            result.get("must_have_missing", [])
                        )

                        st.subheader("⭐ Preferred Skills Gaps")

                        st.write(
                            result.get("nice_to_have_missing", [])
                        )

                        # Requirement coverage
                        st.subheader("📋 Requirement Coverage")

                        st.dataframe(
                            result.get("requirement_coverage", []),
                            use_container_width=True
                        )

                        # ATS findings
                        st.subheader("🔍 ATS Compatibility")

                        st.json(
                            result.get("ats_findings", [])
                        )

                        # Optimization plan
                        st.subheader("💡 Resume Optimization Plan")

                        st.json(
                            result.get("optimization_plan", {})
                        )

                        # Complete result
                        with st.expander("View Complete API Response"):
                            st.json(result)

                else:
                    st.error(
                        f"API Error {response.status_code}: "
                        f"{response.text}"
                    )

            except requests.RequestException as e:
                st.error(f"Connection error: {e}")

st.divider()

st.caption(
    "Built with Python | FastAPI | Streamlit | Sentence-BERT"
)
