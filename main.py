from scraper import search_jobs
from tailor import load_resume, tailor_resume, score_job_fit

name = input("What is your name? ")
print("Hello", name)

job_input = input("What roles are you looking for? (comma separated): ")
job_name = [title.strip() for title in job_input.split(",")]
print("Searching for:", job_name)

location = input("What is your preferred location for the jobs you are looking for? ")
print("Your main preference for location is", location)

# Search for jobs
all_results = []
for title in job_name:
    results = search_jobs(title, location)
    all_results = all_results + results

print(f"\nTotal jobs found: {len(all_results)}\n")

# Display jobs with fit scores
print("=" * 60)
print("ANALYZING JOB FIT WITH YOUR RESUME...")
print("=" * 60)

resume = load_resume("resume.json")

for i, job in enumerate(all_results, 1):
    print(f"\n[Job {i}]")
    print("Title:", job["title"])
    print("Company:", job["company_name"])
    print("Location:", job["location"])
    print("Description:", job["description"][:200])
    print("\n--- FIT ANALYSIS ---")
    fit = score_job_fit(job, resume)
    print(fit)
    print("=" * 60)

# Let user pick a job to tailor resume for
print("\nWhich job would you like to tailor your resume for?")
choice = input(f"Enter job number (1-{len(all_results)}), or 0 to skip: ")

if choice.isdigit() and 1 <= int(choice) <= len(all_results):
    selected_job = all_results[int(choice) - 1]
    print(f"\nTailoring your resume for: {selected_job['title']} at {selected_job['company_name']}...")
    print("=" * 60)
    tailored = tailor_resume(selected_job, resume)
    print(tailored)
    print("=" * 60)
else:
    print("Skipping resume tailoring.")
