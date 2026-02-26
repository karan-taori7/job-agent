import requests
import os
from dotenv import load_dotenv

load_dotenv()

def search_jobs(job_title, location):
    api_key = os.getenv("SERPAPI_KEY")

    params = {
        "engine": "google_jobs",
        "q": job_title,
        "location": location,
        "api_key": api_key
    }

    response = requests.get("https://serpapi.com/search.json", params=params)
    data = response.json()

    if "error" in data:
        print(f"⚠️  SerpAPI error for '{job_title}': {data['error']}")
        return []

    jobs = data.get("jobs_results", [])

    if not jobs:
        print(f"⚠️  No jobs found for '{job_title}' in '{location}'")

    return jobs