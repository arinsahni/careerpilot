import os
import requests
from dotenv import load_dotenv


load_dotenv()


USAJOBS_EMAIL = os.getenv("USAJOBS_EMAIL")
USAJOBS_API_KEY = os.getenv("USAJOBS_API_KEY")


def fetch_usajobs(keyword, location="remote", results_per_page=5):
    """
    Fetch live job listings from the USAJOBS API.

    Parameters:
        keyword (str): The job keyword to search for.
        location (str): The job location. Default is "remote".
        results_per_page (int): Number of job results to return. Default is 5.

    Returns:
        list: A list of job posting items from USAJOBS.
    """

    if not USAJOBS_EMAIL:
        raise ValueError("USAJOBS_EMAIL is missing. Please add it to your .env file.")

    if not USAJOBS_API_KEY:
        raise ValueError("USAJOBS_API_KEY is missing. Please add it to your .env file.")

    url = "https://data.usajobs.gov/api/search"

    headers = {
        "Host": "data.usajobs.gov",
        "User-Agent": USAJOBS_EMAIL,
        "Authorization-Key": USAJOBS_API_KEY,
    }

    params = {
        "Keyword": keyword,
        "LocationName": location,
        "ResultsPerPage": results_per_page,
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=20,
    )

    if response.status_code != 200:
        raise Exception(
            f"USAJOBS API request failed. "
            f"Status code: {response.status_code}. "
            f"Message: {response.text}"
        )

    data = response.json()

    job_items = data.get("SearchResult", {}).get("SearchResultItems", [])

    return job_items


if __name__ == "__main__":
    jobs = fetch_usajobs(
        keyword="data analyst",
        location="United States",
        results_per_page=5,
    )

    print(f"Found {len(jobs)} jobs.\n")

    for index, job in enumerate(jobs, start=1):
        descriptor = job.get("MatchedObjectDescriptor", {})

        title = descriptor.get("PositionTitle", "No title")
        organization = descriptor.get("OrganizationName", "No organization")
        job_url = descriptor.get("PositionURI", "No URL")

        print(f"{index}. {title}")
        print(f"   Organization: {organization}")
        print(f"   URL: {job_url}")
        print()
