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