import os
from dotenv import load_dotenv
from crewai import Agent, Task, LLM


load_dotenv(dotenv_path=".env")


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")


def get_messaging_agent():
    """
    Creates and returns a CrewAI agent specialized in writing
    professional outreach messages for job seekers.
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
        role="Job Outreach Messaging Specialist",
        goal=(
            "Write concise, professional, and personalized outreach messages "
            "for job seekers contacting recruiters, hiring managers, or employees."
        ),
        backstory=(
            "You are an expert career communication assistant. You help candidates "
            "write warm, respectful, and effective LinkedIn or email messages. "
            "Your messages are brief, natural, and tailored to the job, agency, "
            "and candidate background."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    return agent


def create_messaging_task(agent, job_summary, agency_name, user_bio):
    """
    Creates a CrewAI task that asks the messaging agent to write
    a professional outreach message.

    Parameters:
        agent (Agent): The CrewAI messaging agent.
        job_summary (str): The job description or job summary.
        agency_name (str): The agency or organization name.
        user_bio (str): Short candidate profile or resume summary.

    Returns:
        Task: A CrewAI task for outreach message generation.
    """

    task = Task(
        description=f"""
        Write a brief, professional outreach message for a job seeker.

        The message should be suitable for LinkedIn or email.

        AGENCY / ORGANIZATION:
        {agency_name}

        JOB SUMMARY:
        {job_summary}

        CANDIDATE BIO:
        {user_bio}

        Requirements:
        - Keep the message under 150 words.
        - Make it professional, respectful, and natural.
        - Mention interest in the role or organization.
        - Connect the candidate's background to the job.
        - Politely ask for guidance, a referral, or a quick conversation.
        - Do not sound desperate.
        - Do not invent experience.
        """,
        expected_output=(
            "A concise outreach message under 150 words, tailored for LinkedIn or email, "
            "expressing interest in the job and politely asking for guidance, referral, "
            "or a quick conversation."
        ),
        agent=agent,
        output_file="data/messaging_agent_output.txt",
    )

    return task
