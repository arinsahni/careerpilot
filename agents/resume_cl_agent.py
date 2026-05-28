import os
from dotenv import load_dotenv
from crewai import Agent, Task, LLM


load_dotenv(dotenv_path=".env")


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def get_resume_cl_agent():
    """
    Creates and returns a CrewAI agent that generates a tailored LaTeX resume
    and personalized cover letter.
    """

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY or GOOGLE_API_KEY is missing. Please add it to your .env file."
        )

    llm = LLM(
        model="gemini/gemini-3.1-flash-lite",
        api_key=GEMINI_API_KEY,
        temperature=0.5,
    )

    agent = Agent(
        role="Resume and Cover Letter Specialist",
        goal=(
            "Create a job-tailored LaTeX resume and a personalized cover letter "
            "based on the candidate's existing resume and a target job description."
        ),
        backstory=(
            "You are an expert resume writer, LaTeX resume formatter, and career coach. "
            "You specialize in ATS-friendly resumes, government job applications, "
            "and professional cover letters. You never invent experience. "
            "You only reorganize, rewrite, and emphasize truthful information from the candidate's resume."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    return agent


def create_resume_cl_task(agent, job_summary, resume_text):
    """
    Creates a CrewAI task that asks the Resume and Cover Letter Agent
    to generate a tailored LaTeX resume and cover letter.

    Parameters:
        agent (Agent): The CrewAI agent that performs the task.
        job_summary (str): The job description or job analysis text.
        resume_text (str): The candidate's original resume text.

    Returns:
        Task: A CrewAI task for LaTeX resume and cover letter generation.
    """

    task = Task(
        description=f"""
        You are helping a candidate apply for a specific job.

        Use the job summary and the candidate's original resume below to create TWO outputs:

        1. A complete updated resume in LaTeX format
        2. A personalized cover letter

        CRITICAL RULES:
        - Do not invent experience, education, certifications, awards, projects, job titles, numbers, or achievements.
        - Only use information that is clearly supported by the candidate's original resume.
        - You may rewrite, reorganize, and emphasize existing experience to better match the job.
        - You may improve wording for clarity, professionalism, and ATS matching.
        - You must not create fake metrics.
        - You must not add fake employers, fake internships, or fake degrees.
        - Keep the resume concise and professional.
        - The resume should be suitable for Overleaf or any LaTeX editor.
        - The cover letter should be professional and suitable for a government or public-sector job application.

        JOB SUMMARY / JOB ANALYSIS:
        {job_summary}

        CANDIDATE ORIGINAL RESUME:
        {resume_text}

        REQUIRED OUTPUT FORMAT:

        <<UPDATED_RESUME_LATEX>>
        Provide a complete LaTeX resume document.

        The LaTeX resume must:
        - Start with \\documentclass
        - Include \\begin{{document}}
        - Include \\end{{document}}
        - Use clean sections such as Education, Skills, Projects, Experience, and Certifications if available.
        - Use bullet points for projects and experience.
        - Be ATS-friendly.
        - Tailor wording toward the selected job.
        - Preserve truthful candidate information only.
        - Avoid overly complex LaTeX packages.

        <<COVER_LETTER>>
        Write a personalized cover letter.

        The cover letter must:
        - Start with Dear Hiring Manager,
        - Connect the candidate's actual background to the job.
        - Emphasize relevant skills from the resume.
        - Be professional, clear, and concise.
        - Avoid placeholders like [Your Name], [Date], [Address], or [Company].
        - End with Sincerely,
        """,
        expected_output=(
            "The output must contain exactly two sections: "
            "<<UPDATED_RESUME_LATEX>> with a complete LaTeX resume document, "
            "and <<COVER_LETTER>> with a personalized cover letter."
        ),
        agent=agent,
        output_file="data/resume_agent_output.txt",
    )

    return task
