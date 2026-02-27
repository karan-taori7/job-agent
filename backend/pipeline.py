from scraper import search_jobs
from tailor import score_job_fit, tailor_resume_to_job

def run_pipeline(job_title, location, max_jobs=5, min_score=70):
    """
    Complete pipeline:
    1. Find jobs
    2. Score each job
    3. Only tailor resume for high-scoring jobs (above min_score)
    """
    
    print(f"🔍 Searching for {job_title} in {location}...")
    jobs = search_jobs(job_title, location)
    
    if not jobs:
        print("No jobs found.")
        return []
    
    print(f"✅ Found {len(jobs)} jobs. Scoring top {max_jobs}...\n")
    
    results = []
    
    for i, job in enumerate(jobs[:max_jobs]):
        title = job.get('title', 'Unknown')
        company = job.get('company_name', 'Unknown')
        description = job.get('description', '')
        
        print(f"📋 Job {i+1}: {title} at {company}")
        
        # Score the job
        print("   Scoring...", end=" ")
        score = score_job_fit(description)
        print(f"Score: {score}/100")
        
        if score >= min_score:
            print(f"   ✅ Good match! Tailoring resume...")
            tailored = tailor_resume_to_job(description)
            
            results.append({
                "title": title,
                "company": company,
                "score": score,
                "tailored_resume": tailored
            })
            print(f"   ✅ Done!")
        else:
            print(f"   ⏭️  Skipping (below {min_score} threshold)")
        
        print()
    
    print(f"\n{'='*50}")
    print(f"SUMMARY: {len(results)} jobs matched out of {max_jobs} checked")
    print(f"{'='*50}")
    
    return results


if __name__ == "__main__":
    results = run_pipeline(
        job_title="Backend Developer",
        location="Texas, United States",
        max_jobs=3,
        min_score=60
    )
    
    # Show tailored resume for best match
    if results:
        best = max(results, key=lambda x: x['score'])
        print(f"\n🏆 BEST MATCH: {best['title']} at {best['company']} (Score: {best['score']})")
        print(f"\nTAILORED RESUME:")
        print(best['tailored_resume'])