import os
from dotenv import load_dotenv
from crewai import Agent, Task, LLM


load_dotenv(dotenv_path=".env")


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def get_jd_analyst_agent():
    """
    Creates and returns a CrewAI agent that analyzes job descriptions.
    """

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY or GOOGLE_API_KEY is missing. Please add it to your .env file."
        )

    llm = LLM(
        model="gemini/gemini-3.1-flash-lite",
        api_key=GEMINI_API_KEY,
        temperature=0.3,
    )

    agent = Agent(
        role="Job Description Analyst",
        goal=(
            "Analyze job descriptions and extract responsibilities, "
            "required skills, qualifications, and ATS keywords."
        ),
        backstory=(
            "You are an expert recruitment analyst who understands job descriptions, "
            "ATS systems, hiring requirements, technical skills, and soft skills."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    return agent


def create_jd_analysis_task(agent, job_description):
    """
    Creates a CrewAI task that asks the agent to analyze a job description.
    """

    task = Task(
        description=f"""
        Analyze the following job description:

        {job_description}

        Extract the following details:

        1. Job Summary
        2. Main Responsibilities
        3. Required Technical Skills
        4. Required Soft Skills
        5. Qualifications
        6. ATS Keywords
        7. Candidate Matching Advice
        """,
        expected_output=(
            "A structured analysis containing Job Summary, Main Responsibilities, "
            "Required Technical Skills, Required Soft Skills, Qualifications, "
            "ATS Keywords, and Candidate Matching Advice."
        ),
        agent=agent,
    )

    return task
