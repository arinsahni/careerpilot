# CareerPilot

CareerPilot is a multi-agent job application workflow that helps users search jobs, analyze job descriptions, generate tailored LaTeX resumes, create personalized cover letters, write outreach messages, and track applications.

## Features

- Search live job postings from the USAJOBS API
- Upload a resume as a PDF
- Extract resume text using pypdf
- Select one or more jobs from search results
- Analyze job descriptions using a CrewAI agent
- Generate a tailored LaTeX resume
- Generate a personalized cover letter
- Generate a recruiter/hiring manager outreach message
- Save cover letters in TXT, LaTeX, and DOCX formats
- Log application details in a CSV file
- Run everything from a Streamlit web interface

## Tech Stack

- Python
- Streamlit
- CrewAI
- Google Gemini API
- USAJOBS API
- pypdf
- python-docx

## Project Structure

```text
careerpilot/
├── agents/
│   ├── jd_analyst.py
│   ├── resume_cl_agent.py
│   └── messaging_agent.py
├── utils/
│   ├── tracking.py
│   └── config.py
├── data/
├── streamlit_app.py
├── orchestrator.py
├── usajobs_api.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
