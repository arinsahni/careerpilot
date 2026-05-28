from pathlib import Path

import streamlit as st
from pypdf import PdfReader

from usajobs_api import fetch_usajobs
from orchestrator import run_pipeline, extract_job_details


st.set_page_config(
    page_title="CareerPilot",
    page_icon="🤖",
    layout="wide",
)


st.markdown(
    """
    <style>
    /* Main app background */
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(59, 130, 246, 0.22), transparent 32%),
            radial-gradient(circle at top right, rgba(168, 85, 247, 0.20), transparent 30%),
            radial-gradient(circle at bottom left, rgba(34, 197, 94, 0.12), transparent 28%),
            linear-gradient(135deg, #020617 0%, #0f172a 45%, #111827 100%);
        color: #f9fafb;
    }

    /* Main content area */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, rgba(15, 23, 42, 0.96), rgba(2, 6, 23, 0.98));
        border-right: 1px solid rgba(148, 163, 184, 0.22);
    }

    /* Hero card */
    .hero {
        padding: 2.2rem;
        border-radius: 26px;
        background:
            linear-gradient(135deg, rgba(15, 23, 42, 0.88), rgba(30, 41, 59, 0.72));
        border: 1px solid rgba(148, 163, 184, 0.28);
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
        margin-bottom: 1.5rem;
        backdrop-filter: blur(14px);
    }

    .hero h1 {
        font-size: 2.9rem;
        margin-bottom: 0.5rem;
        color: #f8fafc;
        letter-spacing: -0.04em;
    }

    .hero p {
        font-size: 1.08rem;
        color: #cbd5e1;
        line-height: 1.7;
        max-width: 900px;
    }

    /* General cards */
    .section-card {
        padding: 1.25rem;
        border-radius: 20px;
        border: 1px solid rgba(148, 163, 184, 0.24);
        background: rgba(15, 23, 42, 0.72);
        box-shadow: 0 14px 40px rgba(0, 0, 0, 0.22);
        margin-bottom: 1.25rem;
        backdrop-filter: blur(12px);
    }

    .success-box {
        padding: 1rem;
        border-radius: 18px;
        border: 1px solid rgba(34, 197, 94, 0.55);
        background: rgba(22, 163, 74, 0.12);
        margin-top: 1rem;
        margin-bottom: 1rem;
    }

    .warning-box {
        padding: 1rem;
        border-radius: 18px;
        border: 1px solid rgba(245, 158, 11, 0.55);
        background: rgba(245, 158, 11, 0.12);
        margin-bottom: 1rem;
    }

    /* Streamlit containers/cards */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 20px;
        background: rgba(15, 23, 42, 0.68);
        border: 1px solid rgba(148, 163, 184, 0.20);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.20);
    }

    /* Inputs */
    .stTextInput input,
    .stTextArea textarea {
        background-color: rgba(15, 23, 42, 0.88) !important;
        color: #f8fafc !important;
        border-radius: 14px !important;
        border: 1px solid rgba(148, 163, 184, 0.35) !important;
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(15, 23, 42, 0.65);
        border-radius: 18px;
        padding: 0.75rem;
        border: 1px dashed rgba(96, 165, 250, 0.55);
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button {
        border-radius: 14px;
        border: 1px solid rgba(96, 165, 250, 0.45);
        background: linear-gradient(135deg, #2563eb, #7c3aed);
        color: white;
        font-weight: 650;
        box-shadow: 0 10px 25px rgba(37, 99, 235, 0.28);
        transition: all 0.18s ease-in-out;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 14px 32px rgba(124, 58, 237, 0.35);
        border-color: rgba(191, 219, 254, 0.8);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 14px;
        background: rgba(15, 23, 42, 0.70);
        border: 1px solid rgba(148, 163, 184, 0.20);
        padding: 0.7rem 1rem;
    }

    /* Expanders */
    .streamlit-expanderHeader {
        background: rgba(15, 23, 42, 0.60);
        border-radius: 14px;
    }

    /* Code blocks */
    pre {
        border-radius: 18px !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
    }

    /* Footer */
    .footer {
        margin-top: 3rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(148, 163, 184, 0.24);
        color: #94a3b8;
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>🤖 CareerPilot</h1>
        <p>
            Search real USAJOBS postings, upload your resume, select jobs, and run a
            multi-agent AI workflow that generates a tailored LaTeX resume, a cover
            letter, and an outreach message.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="warning-box">
        <strong>Quota note:</strong> This workflow uses Gemini API calls. Each selected job
        may use multiple requests, so test with one job at a time.
    </div>
    """,
    unsafe_allow_html=True,
)


def read_output_file(file_path):
    """
    Safely read an output file.

    Returns:
        str or None: File content if available, otherwise None.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read().strip()

        if content:
            return content

        return None

    except FileNotFoundError:
        return None


def extract_between_markers(text, start_marker, end_marker=None):
    """
    Extract text between two markers.
    """

    if not text:
        return ""

    text = str(text)

    start_index = text.find(start_marker)

    if start_index == -1:
        return ""

    start_index += len(start_marker)

    if end_marker:
        end_index = text.find(end_marker, start_index)

        if end_index == -1:
            return text[start_index:].strip()

        return text[start_index:end_index].strip()

    return text[start_index:].strip()


def find_latest_file(folder_path, file_suffix):
    """
    Find the newest file in a folder matching a suffix.
    """

    folder = Path(folder_path)

    if not folder.exists():
        return None

    matching_files = list(folder.glob(f"*{file_suffix}"))

    if not matching_files:
        return None

    latest_file = max(matching_files, key=lambda file: file.stat().st_mtime)

    return latest_file


def read_binary_file(file_path):
    """
    Read a file in binary mode for download buttons.
    Useful for DOCX files.
    """

    if not file_path:
        return None

    try:
        with open(file_path, "rb") as file:
            return file.read()

    except FileNotFoundError:
        return None


def read_uploaded_pdf(uploaded_file):
    """
    Extract text from an uploaded PDF resume.
    """

    if uploaded_file is None:
        return ""

    try:
        reader = PdfReader(uploaded_file)

        extracted_text = []

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                extracted_text.append(page_text)

        resume_text = "\n".join(extracted_text).strip()

        if not resume_text:
            st.error(
                "Could not extract text from this PDF. "
                "This can happen if the PDF is scanned or image-based."
            )
            return ""

        return resume_text

    except Exception as error:
        st.error("Could not read the uploaded PDF.")
        st.exception(error)
        return ""


def display_job_details(job_details):
    """
    Display one job in a cleaner readable format.
    """

    st.markdown(f"### {job_details['job_title']}")
    st.markdown(f"**Agency:** {job_details['agency_name']}")

    if job_details.get("job_url"):
        st.markdown(f"[Open original job posting]({job_details['job_url']})")

    st.markdown("#### Job Summary")
    st.write(job_details["job_summary"])

    if job_details.get("duty_bullets"):
        st.markdown("#### Major Duties")
        for bullet in job_details["duty_bullets"][:8]:
            st.markdown(f"- {bullet}")

    st.markdown("#### Qualification Summary")

    bullets = job_details.get("qualification_bullets", [])

    if bullets:
        for bullet in bullets[:12]:
            st.markdown(f"- {bullet}")
    else:
        st.write(job_details["qualification_summary"])


def display_result_tabs(
    index,
    result,
    final_resume_latex,
    cover_letter_text,
    message_output,
):
    """
    Display generated outputs in clean tabs.
    """

    tab_resume, tab_cover, tab_message, tab_report = st.tabs(
        [
            "📄 Updated Resume LaTeX",
            "✉️ Cover Letter",
            "💬 Outreach Message",
            "📊 Final Report",
        ]
    )

    with tab_resume:
        if final_resume_latex:
            st.code(final_resume_latex, language="latex")

            st.download_button(
                label="Download Updated Resume LaTeX",
                data=final_resume_latex,
                file_name=f"job_{index + 1}_updated_resume.tex",
                mime="text/plain",
                key=f"download_resume_latex_tab_{index}",
            )
        else:
            st.info("Updated resume LaTeX was not found.")

        with tab_cover:
            if cover_letter_text:
                st.write(cover_letter_text)

                cover_letter_files = st.session_state.cover_letter_files.get(index, {})

                txt_path = cover_letter_files.get("txt")
                tex_path = cover_letter_files.get("tex")
                docx_path = cover_letter_files.get("docx")

                col1, col2, col3 = st.columns(3)

                with col1:
                    txt_data = (
                        read_output_file(txt_path) if txt_path else cover_letter_text
                    )

                    st.download_button(
                        label="Download TXT",
                        data=txt_data,
                        file_name=f"job_{index + 1}_cover_letter.txt",
                        mime="text/plain",
                        key=f"download_cover_letter_txt_tab_{index}",
                    )

                with col2:
                    tex_data = read_output_file(tex_path) if tex_path else None

                    if tex_data:
                        st.download_button(
                            label="Download LaTeX",
                            data=tex_data,
                            file_name=f"job_{index + 1}_cover_letter.tex",
                            mime="text/plain",
                            key=f"download_cover_letter_tex_tab_{index}",
                        )
                    else:
                        st.info("LaTeX file not found.")

                with col3:
                    docx_data = read_binary_file(docx_path) if docx_path else None

                    if docx_data:
                        st.download_button(
                            label="Download DOCX",
                            data=docx_data,
                            file_name=f"job_{index + 1}_cover_letter.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            key=f"download_cover_letter_docx_tab_{index}",
                        )
                    else:
                        st.info("DOCX file not found.")
            else:
                st.info("Cover letter was not found.")

    with tab_message:
        if message_output:
            st.markdown(message_output)

            st.download_button(
                label="Download Outreach Message",
                data=message_output,
                file_name=f"job_{index + 1}_outreach_message.txt",
                mime="text/plain",
                key=f"download_message_tab_{index}",
            )
        else:
            st.info("Outreach message was not found.")

    with tab_report:
        st.markdown(result)

        st.download_button(
            label="Download Final Report",
            data=result,
            file_name=f"job_{index + 1}_final_report.md",
            mime="text/markdown",
            key=f"download_final_report_tab_{index}",
        )


if "jobs" not in st.session_state:
    st.session_state.jobs = []

if "selected_indices" not in st.session_state:
    st.session_state.selected_indices = []

if "results" not in st.session_state:
    st.session_state.results = {}

if "resume_outputs" not in st.session_state:
    st.session_state.resume_outputs = {}

if "message_outputs" not in st.session_state:
    st.session_state.message_outputs = {}

if "resume_latex_files" not in st.session_state:
    st.session_state.resume_latex_files = {}

if "cover_letters" not in st.session_state:
    st.session_state.cover_letters = {}

if "cover_letter_files" not in st.session_state:
    st.session_state.cover_letter_files = {}

if "uploaded_resume_text" not in st.session_state:
    st.session_state.uploaded_resume_text = ""


st.sidebar.header("⚙️ Search Settings")

keyword = st.sidebar.text_input(
    "Job keyword",
    value="business analyst",
    placeholder="Example: data scientist",
)

location = st.sidebar.text_input(
    "Location",
    value="United States",
    placeholder="Example: remote, New York, United States",
)

max_jobs = st.sidebar.slider(
    "Number of jobs to fetch",
    min_value=1,
    max_value=10,
    value=5,
)

show_resume_preview = st.sidebar.checkbox(
    "Show extracted resume preview",
    value=True,
)

show_job_details_by_default = st.sidebar.checkbox(
    "Open job detail expanders by default",
    value=False,
)


st.markdown("## 👤 Candidate Information")

left_col, right_col = st.columns([2, 1])

with left_col:
    st.markdown("### Resume Input")

    uploaded_resume = st.file_uploader(
        "Upload your resume as a PDF",
        type=["pdf"],
    )

    if uploaded_resume is not None:
        st.session_state.uploaded_resume_text = read_uploaded_pdf(uploaded_resume)

        if st.session_state.uploaded_resume_text:
            st.success("PDF resume uploaded and text extracted successfully.")

            if show_resume_preview:
                with st.expander("Preview extracted resume text", expanded=False):
                    st.text(st.session_state.uploaded_resume_text)

    manual_resume_text = st.text_area(
        "Or paste/edit your resume text manually",
        height=250,
        value=st.session_state.uploaded_resume_text,
        placeholder="Paste your resume here if you do not upload a PDF...",
    )

    resume_text = manual_resume_text.strip()

with right_col:
    st.markdown("### Outreach Bio")

    user_bio = st.text_area(
        "Short bio for outreach message",
        height=250,
        value=(
            "I'm a Computer Engineering student and aspiring data professional "
            "with experience in Python, machine learning, data analysis, SQL, "
            "dashboarding, and building AI-powered projects."
        ),
    )

    st.markdown(
        """
        <div class="section-card">
            <strong>Tip:</strong>
            Keep the bio short and focused. Mention your background, strongest skills,
            and the type of work you want to do.
        </div>
        """,
        unsafe_allow_html=True,
    )


st.markdown("## 🔎 Search Jobs")

search_clicked = st.button("Run CareerPilot", type="primary")

if search_clicked:
    if not keyword.strip():
        st.error("Please enter a job keyword.")
    elif not location.strip():
        st.error("Please enter a location.")
    elif not resume_text.strip():
        st.error("Please upload your resume PDF or paste your resume text.")
    elif not user_bio.strip():
        st.error("Please enter a short bio.")
    else:
        try:
            with st.spinner("Fetching jobs from USAJOBS..."):
                jobs = fetch_usajobs(
                    keyword=keyword,
                    location=location,
                    results_per_page=max_jobs,
                )

            if not jobs:
                st.error("No jobs found. Try a different keyword or location.")
            else:
                st.session_state.jobs = jobs
                st.session_state.selected_indices = []
                st.session_state.results = {}
                st.session_state.resume_outputs = {}
                st.session_state.message_outputs = {}
                st.session_state.resume_latex_files = {}
                st.session_state.cover_letters = {}
                st.session_state.cover_letter_files = {}
                st.success(
                    f"Found {len(jobs)} jobs. Select the jobs you want to process."
                )

        except Exception as error:
            st.error("Something went wrong while fetching jobs.")
            st.exception(error)


if st.session_state.jobs:
    st.markdown("## ✅ Select Jobs")

    selected_indices = []

    for index, job in enumerate(st.session_state.jobs):
        job_details = extract_job_details(job)

        with st.container(border=True):
            checked = st.checkbox(
                f"{index + 1}. {job_details['job_title']}",
                key=f"job_checkbox_{index}",
            )

            st.markdown(f"**Agency:** {job_details['agency_name']}")

            preview_summary = job_details["job_summary"]

            if len(preview_summary) > 280:
                preview_summary = preview_summary[:280] + "..."

            st.caption(preview_summary)

            with st.expander(
                f"View full details for job {index + 1}",
                expanded=show_job_details_by_default,
            ):
                display_job_details(job_details)

        if checked:
            selected_indices.append(index)

    st.session_state.selected_indices = selected_indices

    st.markdown("## 🚀 Run Workflow")

    apply_clicked = st.button("Apply to Selected Job", type="primary")

    if apply_clicked:
        if not st.session_state.selected_indices:
            st.error("Please select at least one job.")
        elif not resume_text.strip():
            st.error("Please upload your resume PDF or paste your resume text.")
        else:
            total_selected = len(st.session_state.selected_indices)

            progress_bar = st.progress(0)
            status_text = st.empty()

            for selected_count, index in enumerate(
                st.session_state.selected_indices, start=1
            ):
                job = st.session_state.jobs[index]
                job_details = extract_job_details(job)

                st.markdown("---")
                st.markdown(f"## Processing: {job_details['job_title']}")
                st.write(f"**Agency:** {job_details['agency_name']}")

                try:
                    status_text.write(
                        f"Running agents for job {selected_count} of {total_selected}: "
                        f"{job_details['job_title']}"
                    )

                    progress_bar.progress(
                        int(((selected_count - 1) / total_selected) * 100)
                    )

                    with st.spinner(
                        f"Analyzing job and generating materials for {job_details['job_title']}..."
                    ):
                        result = run_pipeline(
                            job_data=job,
                            resume_text=resume_text,
                            user_bio=user_bio,
                        )

                    resume_output = read_output_file("data/resume_agent_output.txt")
                    message_output = read_output_file("data/messaging_agent_output.txt")

                    updated_resume_latex = ""
                    cover_letter_text = ""

                    if resume_output:
                        updated_resume_latex = extract_between_markers(
                            resume_output,
                            "<<UPDATED_RESUME_LATEX>>",
                            "<<COVER_LETTER>>",
                        )

                        cover_letter_text = extract_between_markers(
                            resume_output,
                            "<<COVER_LETTER>>",
                        )

                    latest_resume_latex_file = find_latest_file(
                        folder_path="data/resumes",
                        file_suffix="_updated_resume.tex",
                    )
                    latest_cover_letter_txt_file = find_latest_file(
                        folder_path="data/cover_letters",
                        file_suffix="_cover_letter.txt",
                    )
                    latest_cover_letter_tex_file = find_latest_file(
                        folder_path="data/cover_letters",
                        file_suffix="_cover_letter.tex",
                    )
                    latest_cover_letter_docx_file = find_latest_file(
                        folder_path="data/cover_letters",
                        file_suffix="_cover_letter.docx",
                    )
                    saved_resume_latex_content = None

                    if latest_resume_latex_file:
                        saved_resume_latex_content = read_output_file(
                            latest_resume_latex_file
                        )

                    final_resume_latex = (
                        updated_resume_latex or saved_resume_latex_content or ""
                    )

                    st.session_state.results[index] = result
                    st.session_state.resume_outputs[index] = resume_output
                    st.session_state.message_outputs[index] = message_output
                    st.session_state.resume_latex_files[index] = {
                        "path": str(latest_resume_latex_file)
                        if latest_resume_latex_file
                        else None,
                        "content": final_resume_latex,
                    }
                    st.session_state.cover_letters[index] = cover_letter_text
                    st.session_state.cover_letter_files[index] = {
                        "txt": str(latest_cover_letter_txt_file)
                        if latest_cover_letter_txt_file
                        else None,
                        "tex": str(latest_cover_letter_tex_file)
                        if latest_cover_letter_tex_file
                        else None,
                        "docx": str(latest_cover_letter_docx_file)
                        if latest_cover_letter_docx_file
                        else None,
                    }
                    progress_bar.progress(int((selected_count / total_selected) * 100))

                    st.markdown(
                        """
                        <div class="success-box">
                            <strong>Workflow completed successfully.</strong>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    display_result_tabs(
                        index=index,
                        result=result,
                        final_resume_latex=final_resume_latex,
                        cover_letter_text=cover_letter_text,
                        message_output=message_output,
                    )

                except Exception as error:
                    st.error(f"Workflow failed for {job_details['job_title']}.")
                    st.exception(error)

            progress_bar.progress(100)
            status_text.success("All selected jobs processed.")


if st.session_state.results:
    st.markdown("---")
    st.markdown("## 📌 Session Summary")

    metric_col1, metric_col2, metric_col3 = st.columns(3)

    with metric_col1:
        st.metric("Jobs Processed", len(st.session_state.results))

    with metric_col2:
        st.metric("Resume Files", len(st.session_state.resume_latex_files))

    with metric_col3:
        st.metric("Messages Created", len(st.session_state.message_outputs))

    st.markdown("## 🗂 Previous Results This Session")

    for index, result in st.session_state.results.items():
        job_details = extract_job_details(st.session_state.jobs[index])

        with st.expander(f"Result: {job_details['job_title']}"):
            resume_latex_data = st.session_state.resume_latex_files.get(index, {})
            cover_letter_text = st.session_state.cover_letters.get(index)
            message_output = st.session_state.message_outputs.get(index)

            display_result_tabs(
                index=index,
                result=result,
                final_resume_latex=resume_latex_data.get("content", ""),
                cover_letter_text=cover_letter_text,
                message_output=message_output,
            )


st.markdown(
    """
    <div class="footer">
        Built with Streamlit, CrewAI, Gemini, and the USAJOBS API.
    </div>
    """,
    unsafe_allow_html=True,
)
