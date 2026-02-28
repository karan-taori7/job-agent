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

STRICT CONSTRAINTS:
1. NEVER fabricate experience, skills, projects, or qualifications not in source resume
2. NEVER change job titles, company names, dates, or metrics
3. MAY: reorder bullets, reword to incorporate JD keywords (preserving meaning), reorder skill categories, write tailored summary

OUTPUT FORMAT (use these headers verbatim):
PROFESSIONAL SUMMARY / TECHNICAL SKILLS / PROFESSIONAL EXPERIENCE / EDUCATION / CONTACT
"""

    response = call_llm(prompt, system_prompt="You are an experienced hiring assistant and ATS optimization expert.")
    return response


def score_job_fit(job_description):
    """
    Score how well this job matches your resume (0-100).
    Only tailor resumes for high-scoring jobs to save API calls.
    """

    prompt = f"""
CANDIDATE PROFILE:
- Education: {resume.get('education')}
- Skills: {resume.get('skills')}
- Experience: {resume.get('experience')}

JOB DESCRIPTION: {job_description}

SCORING RUBRIC (return weighted total as a single integer):
1. TECHNICAL SKILLS MATCH (40pts): 36-40 = 90%+ skills match; 28-35 = 70-89%; 20-27 = 50-69%; 10-19 = 30-49%; 0-9 = <30%
2. EXPERIENCE LEVEL (35pts): 32-35 = years match + relevant domain; 25-31 = 1-2yrs short or adjacent domain; 16-24 = 2-3yrs short; 8-15 = significantly under; 0-7 = entry applying to senior
3. EDUCATION FIT (15pts): 13-15 = degree+field match; 10-12 = related field; 6-9 = unrelated but experience compensates; 0-5 = no degree where required
4. LOCATION/LOGISTICS (10pts): 9-10 = location match or remote; 5-8 = willing to relocate; 0-4 = mismatch, no remote

Return ONLY the total integer. No text.
"""

    response = call_llm(
        prompt,
        system_prompt="You are a senior technical recruiter with 10+ years of experience. You evaluate candidates objectively. Return only a single integer.",
        temperature=0.1
    )

    try:
        score = int(response.strip())
        return min(100, max(0, score))
    except:
        return 50


def generate_cold_email(job_description, tailored_resume, hiring_manager_name, company_name):
    """
    Generate a concise cold outreach email for a job application.
    """

    prompt = f"""
JOB DESCRIPTION:
{job_description}

CANDIDATE TAILORED RESUME:
{tailored_resume}

HIRING MANAGER: {hiring_manager_name}
COMPANY: {company_name}

Write a cold outreach email following these rules:
- Exactly 3 paragraphs, under 200 words total
- Para 1: mention the specific role and ONE genuine reason you are interested in this company
- Para 2: highlight ONE quantified achievement from the resume that is directly relevant to the JD (do NOT fabricate)
- Para 3: CTA — ask for a 15-minute call; include the candidate's email and LinkedIn from the resume
- Start the output with "Subject: ..." on the first line
- Do NOT fabricate any experience or metrics not present in the resume
"""

    response = call_llm(
        prompt,
        system_prompt="You are a professional career coach who writes concise, compelling cold outreach emails.",
    )
    return response
