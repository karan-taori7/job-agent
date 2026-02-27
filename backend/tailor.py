import json
from llm_client import call_llm

# Load resume data
file = open("resume.json")
resume = json.load(file)

def tailor_resume_to_job(job_description):
    """
    Use AI to tailor the resume to match a specific job description.
    """
    
    prompt = f"""
    JOB DESCRIPTION:
    {job_description}
    
    CANDIDATE RESUME:
    Name: {resume.get('name')}
    Email: {resume.get('email')}
    Phone: {resume.get('phone')}
    LinkedIn: {resume.get('linkedin')}
    GitHub: {resume.get('github')}
    Education: {resume.get('education')}
    Skills: {resume.get('skills')}
    Experience: {resume.get('experience')}
    
    YOUR TASK:
    Tailor this resume to perfectly match the job description.
    
    RULES:
    1. Extract ALL relevant keywords from the job description
    2. Compare with candidate's resume - emphasize matches, add similar experience
    3. Reorganize - most relevant first, add tailored summary
    4. Keep ATS-friendly - no icons, tables, images
    
    OUTPUT: A fully rewritten, ATS-optimized resume.
    """
    
    response = call_llm(prompt, system_prompt="You are an experienced hiring assistant and ATS optimization expert.")
    return response


def score_job_fit(job_description):
    """
    Score how well this job matches your resume (0-100).
    Only tailor resumes for high-scoring jobs to save API calls.
    """
    
    prompt = f"""
    JOB DESCRIPTION:
    {job_description}
    
    CANDIDATE SKILLS:
    {resume.get('skills')}
    
    CANDIDATE EXPERIENCE:
    {resume.get('experience')}
    
    TASK:
    Score how well this candidate matches this job from 0-100.
    
    Consider:
    - Skills match (do they have the required skills?)
    - Experience level (do they have enough years?)
    - Domain fit (relevant industry experience?)
    
    Return ONLY a number between 0-100. Nothing else.
    """
    
    response = call_llm(prompt, system_prompt="You are a recruiter. Return only a number.")
    
    try:
        score = int(response.strip())
        return min(100, max(0, score))
    except:
        return 50