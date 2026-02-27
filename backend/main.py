from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json

from scraper import search_jobs
from tailor import score_job_fit, tailor_resume_to_job
from resume_parser import parse_resume_to_json

# Create the API
app = FastAPI(title="Job Agent API")

# Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define what data looks like
class JobSearchRequest(BaseModel):
    job_title: str
    location: str
    max_jobs: int = 5
    min_score: int = 60


# API Endpoints

@app.get("/")
def home():
    """Check if API is running"""
    return {"status": "running", "message": "Job Agent API"}


@app.post("/search")
def search(request: JobSearchRequest):
    """Search for jobs"""
    jobs = search_jobs(request.job_title, request.location)
    
    results = []
    for job in jobs[:request.max_jobs]:
        results.append({
            "title": job.get("title", "Unknown"),
            "company": job.get("company_name", "Unknown"),
            "location": job.get("location", "Unknown"),
            "description": job.get("description", "")[:500]
        })
    
    return {"jobs": results, "count": len(results)}


@app.post("/score")
def score(job_description: str):
    """Score how well a job matches your resume"""
    score = score_job_fit(job_description)
    return {"score": score}


@app.post("/tailor")
def tailor(job_description: str):
    """Tailor resume for a specific job"""
    tailored = tailor_resume_to_job(job_description)
    return {"tailored_resume": tailored}


@app.post("/pipeline")
def run_full_pipeline(request: JobSearchRequest):
    """Run the complete pipeline: search, score, and tailor"""
    
    jobs = search_jobs(request.job_title, request.location)
    
    if not jobs:
        return {"jobs": [], "count": 0, "message": "No jobs found"}
    
    results = []
    
    for job in jobs[:request.max_jobs]:
        title = job.get("title", "Unknown")
        company = job.get("company_name", "Unknown")
        location = job.get("location", "Unknown")
        description = job.get("description", "")
        
        job_score = score_job_fit(description)
        
        result = {
            "title": title,
            "company": company,
            "location": location,
            "description": description[:500],
            "score": job_score,
            "tailored_resume": None
        }
        
        if job_score >= request.min_score:
            result["tailored_resume"] = tailor_resume_to_job(description)
        
        results.append(result)
    
    results.sort(key=lambda x: x["score"], reverse=True)
    
    return {
        "jobs": results,
        "count": len(results),
        "matched": len([r for r in results if r["tailored_resume"]])
    }


@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    """Upload a PDF resume and convert to JSON"""
    
    if not file.filename.endswith('.pdf'):
        return {"error": "Please upload a PDF file"}
    
    try:
        resume_data = parse_resume_to_json(file.file)
        
        if resume_data:
            with open("resume.json", "w") as f:
                json.dump(resume_data, f, indent=2)
            
            return {
                "success": True,
                "message": "Resume uploaded and parsed successfully",
                "data": resume_data
            }
        else:
            return {"error": "Failed to parse resume"}
            
    except Exception as e:
        return {"error": str(e)}


@app.get("/resume")
def get_resume():
    """Get current resume data"""
    try:
        with open("resume.json", "r") as f:
            return json.load(f)
    except:
        return {"error": "No resume found"}