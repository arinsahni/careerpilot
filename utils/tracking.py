from datetime import datetime
from pathlib import Path
import csv

from docx import Document


def clean_filename(text):
    """
    Convert text into a safe filename.
    """

    safe_text = "".join(
        char if char.isalnum() or char in (" ", "-", "_") else "_" for char in str(text)
    )

    return safe_text.strip().replace(" ", "_")


def log_application(
    job_title,
    agency,
    resume_summary,
    log_path="data/application_log.csv",
):
    """
    Log application metadata to a CSV file.
    """

    log_file = Path(log_path)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    file_exists = log_file.exists()

    with open(log_file, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(
                [
                    "timestamp",
                    "job_title",
                    "agency",
                    "resume_summary",
                ]
            )

        writer.writerow(
            [
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                job_title,
                agency,
                resume_summary,
            ]
        )

    return log_file


def save_updated_resume_latex_file(
    job_title,
    agency,
    updated_resume_latex,
    output_dir="data/resumes",
):
    """
    Save the updated tailored resume as a LaTeX .tex file.
    """

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_job_title = clean_filename(job_title)
    safe_agency = clean_filename(agency)

    file_path = (
        folder / f"{timestamp}_{safe_job_title}_{safe_agency}_updated_resume.tex"
    )

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(str(updated_resume_latex).strip())

    return file_path


def save_cover_letter_file(
    job_title,
    agency,
    cover_letter,
    output_dir="data/cover_letters",
):
    """
    Save the cover letter as a plain text file.
    """

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_job_title = clean_filename(job_title)
    safe_agency = clean_filename(agency)

    file_path = folder / f"{timestamp}_{safe_job_title}_{safe_agency}_cover_letter.txt"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(str(cover_letter).strip())

    return file_path


def escape_latex(text):
    """
    Escape special LaTeX characters so normal cover letter text can be saved as valid LaTeX.
    """

    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }

    escaped = str(text)

    for original, replacement in replacements.items():
        escaped = escaped.replace(original, replacement)

    return escaped


def create_latex_cover_letter(job_title, agency, cover_letter):
    """
    Create full LaTeX code for the cover letter.
    """

    safe_agency = escape_latex(agency)
    safe_cover_letter = escape_latex(cover_letter)

    paragraphs = safe_cover_letter.split("\n\n")
    latex_paragraphs = "\n\n".join(
        paragraph.strip() for paragraph in paragraphs if paragraph.strip()
    )

    latex_code = rf"""
\documentclass[11pt]{{letter}}

\usepackage[margin=1in]{{geometry}}
\usepackage{{setspace}}
\usepackage{{hyperref}}

\signature{{Your Name}}
\address{{Your Name \\ Your Address \\ Your Email \\ Your Phone}}

\begin{{document}}

\begin{{letter}}{{Hiring Manager \\ {safe_agency}}}

\opening{{Dear Hiring Manager,}}

{latex_paragraphs}

\closing{{Sincerely,}}

\end{{letter}}

\end{{document}}
"""

    return latex_code.strip()


def save_cover_letter_latex_file(
    job_title,
    agency,
    cover_letter,
    output_dir="data/cover_letters",
):
    """
    Save the cover letter as a LaTeX .tex file.
    """

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_job_title = clean_filename(job_title)
    safe_agency = clean_filename(agency)

    file_path = folder / f"{timestamp}_{safe_job_title}_{safe_agency}_cover_letter.tex"

    latex_code = create_latex_cover_letter(
        job_title=job_title,
        agency=agency,
        cover_letter=cover_letter,
    )

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(latex_code)

    return file_path


def save_cover_letter_docx_file(
    job_title,
    agency,
    cover_letter,
    output_dir="data/cover_letters",
):
    """
    Save the cover letter as a Word .docx file.
    """

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_job_title = clean_filename(job_title)
    safe_agency = clean_filename(agency)

    file_path = folder / f"{timestamp}_{safe_job_title}_{safe_agency}_cover_letter.docx"

    document = Document()

    document.add_heading("Cover Letter", level=1)

    document.add_paragraph(f"Job Title: {job_title}")
    document.add_paragraph(f"Agency: {agency}")

    document.add_paragraph("")

    for paragraph in str(cover_letter).split("\n\n"):
        paragraph = paragraph.strip()
        if paragraph:
            document.add_paragraph(paragraph)

    document.save(file_path)

    return file_path


def save_cover_letter_all_formats(
    job_title,
    agency,
    cover_letter,
    output_dir="data/cover_letters",
):
    """
    Save the cover letter in TXT, LaTeX, and DOCX formats.

    Returns:
        dict: Paths of saved files.
    """

    txt_path = save_cover_letter_file(
        job_title=job_title,
        agency=agency,
        cover_letter=cover_letter,
        output_dir=output_dir,
    )

    tex_path = save_cover_letter_latex_file(
        job_title=job_title,
        agency=agency,
        cover_letter=cover_letter,
        output_dir=output_dir,
    )

    docx_path = save_cover_letter_docx_file(
        job_title=job_title,
        agency=agency,
        cover_letter=cover_letter,
        output_dir=output_dir,
    )

    return {
        "txt": txt_path,
        "tex": tex_path,
        "docx": docx_path,
    }
