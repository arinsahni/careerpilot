from pathlib import Path

from crewai import Crew, Process

from agents.jd_analyst import get_jd_analyst_agent, create_jd_analysis_task
from agents.resume_cl_agent import get_resume_cl_agent, create_resume_cl_task
from agents.messaging_agent import get_messaging_agent, create_messaging_task
from usajobs_api import fetch_usajobs
from utils.tracking import (
    log_application,
    save_cover_letter_all_formats,
    save_updated_resume_latex_file,
)


def clean_text(text):
    """
    Clean long text from USAJOBS so it displays nicely.
    """

    if not text:
        return "Not available."

    text = str(text)
    text = " ".join(text.split())

    return text.strip()


def split_into_bullets(text):
    """
    Split long USAJOBS qualification text into readable bullet points.
    """

    text = clean_text(text)

    markers = [
        "A.",
        "B.",
        "C.",
        "D.",
        "GS-05:",
        "GS-07:",
        "GS-09:",
        "GS-11:",
        "GS-12:",
        "GS-13:",
        "GS-14:",
        "Specialized Experience:",
        "Education Substitution",
        "Creditable specialized experience includes:",
        "Experience refers to",
        "You must meet",
        "Applicants must",
        "To qualify",
    ]

    for marker in markers:
        text = text.replace(marker, f"\n\n{marker}")

    raw_chunks = text.replace("; ", ". ").split(". ")

    bullets = []

    for chunk in raw_chunks:
        chunk = clean_text(chunk)

        if len(chunk) < 20:
            continue

        if not chunk.endswith("."):
            chunk += "."

        bullets.append(chunk)

    return bullets


def load_resume(path="data/sample_resume.txt"):
    """
    Load the candidate resume text from a local file.
    """

    resume_path = Path(path)

    if not resume_path.exists():
        raise FileNotFoundError(
            f"Resume file not found at {path}. "
            "Please create data/sample_resume.txt or provide resume text from the UI."
        )

    resume_text = resume_path.read_text(encoding="utf-8").strip()

    if not resume_text:
        raise ValueError(
            f"The resume file at {path} is empty. "
            "Please paste your resume content into it."
        )

    return resume_text


def extract_job_details(job_post):
    """
    Extract useful job details from a USAJOBS job post.
    """

    descriptor = job_post.get("MatchedObjectDescriptor", {})

    job_title = clean_text(descriptor.get("PositionTitle", "No title available"))
    agency_name = clean_text(
        descriptor.get("OrganizationName", "No organization available")
    )

    qualification_summary = clean_text(
        descriptor.get("QualificationSummary", "No qualification summary available")
    )

    user_area = descriptor.get("UserArea", {})
    details = user_area.get("Details", {})

    job_summary = clean_text(details.get("JobSummary", "No job summary available"))
    major_duties = clean_text(details.get("MajorDuties", "Not available."))
    requirements = clean_text(details.get("Requirements", "Not available."))
    evaluations = clean_text(details.get("Evaluations", "Not available."))

    job_url = descriptor.get("PositionURI", "")

    qualification_bullets = split_into_bullets(qualification_summary)
    duty_bullets = split_into_bullets(major_duties)

    job_description = f"""
Job Title:
{job_title}

Agency / Organization:
{agency_name}

Job Summary:
{job_summary}

Major Duties:
{major_duties}

Qualification Summary:
{qualification_summary}

Requirements:
{requirements}

Evaluations:
{evaluations}
"""

    return {
        "job_title": job_title,
        "agency_name": agency_name,
        "job_summary": job_summary,
        "major_duties": major_duties,
        "requirements": requirements,
        "evaluations": evaluations,
        "qualification_summary": qualification_summary,
        "qualification_bullets": qualification_bullets,
        "duty_bullets": duty_bullets,
        "job_description": job_description[:3500],
        "job_url": job_url,
    }


def save_text_file(content, path):
    """
    Save text content to a file.
    """

    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(str(content), encoding="utf-8")


def save_report(content, path="data/report.md"):
    """
    Save final output to a markdown file.
    """

    report_path = Path(path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(str(content), encoding="utf-8")

    print(f"\nReport saved to: {report_path}")

    return report_path


def extract_between_markers(text, start_marker, end_marker=None):
    """
    Extract text between two markers.

    If end_marker is None, extract everything after start_marker.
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


def make_safe_filename(text):
    """
    Convert a title into a safe filename.
    """

    safe_title = "".join(
        char if char.isalnum() or char in (" ", "-", "_") else "_" for char in str(text)
    )

    return safe_title.strip().replace(" ", "_")


def run_pipeline(job_data, resume_text, user_bio):
    """
    Run the three-agent workflow for one selected job.

    Parameters:
        job_data (dict): One USAJOBS job post.
        resume_text (str): Resume text entered by the user or extracted from PDF.
        user_bio (str): Candidate bio entered by the user.

    Returns:
        str: Final output from the Crew workflow.
    """

    job_details = extract_job_details(job_data)

    job_title = job_details["job_title"]
    agency_name = job_details["agency_name"]
    job_description = job_details["job_description"]

    if not resume_text or not resume_text.strip():
        resume_text = load_resume()
    else:
        save_text_file(resume_text, "data/sample_resume.txt")

    if not user_bio or not user_bio.strip():
        user_bio = (
            "I'm a data professional passionate about public service, "
            "technology, analytics, and solving practical problems."
        )

    print("\nSelected Job:")
    print(f"Title: {job_title}")
    print(f"Agency: {agency_name}")

    print("\nCreating agents...")
    jd_agent = get_jd_analyst_agent()
    resume_agent = get_resume_cl_agent()
    messaging_agent = get_messaging_agent()

    print("\nCreating tasks...")
    jd_task = create_jd_analysis_task(
        agent=jd_agent,
        job_description=job_description,
    )

    resume_task = create_resume_cl_task(
        agent=resume_agent,
        job_summary=job_description,
        resume_text=resume_text,
    )

    messaging_task = create_messaging_task(
        agent=messaging_agent,
        job_summary=job_description,
        agency_name=agency_name,
        user_bio=user_bio,
    )

    crew = Crew(
        agents=[jd_agent, resume_agent, messaging_agent],
        tasks=[jd_task, resume_task, messaging_task],
        process=Process.sequential,
        verbose=True,
    )

    print("\nRunning three-agent CrewAI workflow...\n")

    result = crew.kickoff()

    resume_agent_output = str(resume_task.output)

    updated_resume_latex = extract_between_markers(
        resume_agent_output,
        "<<UPDATED_RESUME_LATEX>>",
        "<<COVER_LETTER>>",
    )

    cover_letter = extract_between_markers(
        resume_agent_output,
        "<<COVER_LETTER>>",
    )

    saved_resume_path = None
    saved_cover_letter_paths = {}

    if updated_resume_latex:
        saved_resume_path = save_updated_resume_latex_file(
            job_title=job_title,
            agency=agency_name,
            updated_resume_latex=updated_resume_latex,
        )

        print(f"Updated resume LaTeX saved to: {saved_resume_path}")

        log_application(
            job_title=job_title,
            agency=agency_name,
            resume_summary="Updated LaTeX resume generated and saved.",
        )
    else:
        log_application(
            job_title=job_title,
            agency=agency_name,
            resume_summary="Updated LaTeX resume was not generated.",
        )

    if cover_letter:
        saved_cover_letter_paths = save_cover_letter_all_formats(
            job_title=job_title,
            agency=agency_name,
            cover_letter=cover_letter,
        )

        print(f"Cover letter TXT saved to: {saved_cover_letter_paths['txt']}")
        print(f"Cover letter LaTeX saved to: {saved_cover_letter_paths['tex']}")
        print(f"Cover letter DOCX saved to: {saved_cover_letter_paths['docx']}")

    final_output = f"""
# AI Job Hunt Assistant Result

## Selected Job

**Title:** {job_title}

**Agency:** {agency_name}

## Job Summary

{job_details["job_summary"]}

## Saved Updated Resume

- LaTeX Resume: {saved_resume_path if saved_resume_path else "Not created"}

## Saved Cover Letter Files

- TXT: {saved_cover_letter_paths.get("txt", "Not created")}
- LaTeX: {saved_cover_letter_paths.get("tex", "Not created")}
- DOCX: {saved_cover_letter_paths.get("docx", "Not created")}

## Final Crew Output

{result}
"""

    safe_title = make_safe_filename(job_title)

    save_report(final_output, path=f"data/report_{safe_title}.md")

    return final_output


if __name__ == "__main__":
    jobs = fetch_usajobs(
        keyword="business analyst",
        location="United States",
        results_per_page=1,
    )

    if jobs:
        sample_resume = load_resume()
        sample_bio = (
            "I'm a Computer Engineering student and aspiring data professional "
            "with experience in Python, machine learning, data analysis, and SQL."
        )
        output = run_pipeline(jobs[0], sample_resume, sample_bio)
        print(output)
    else:
        print("No jobs found.")
