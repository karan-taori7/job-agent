from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json

from scraper import search_jobs
from tailor import score_job_fit, tailor_resume_to_job, generate_cold_email
from resume_parser import parse_resume_to_json
import tracker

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


class SaveJobRequest(BaseModel):
    title: str
    company: str
    location: str
    description: str
    score: int
    tailored_resume: Optional[str] = ""
    job_url: Optional[str] = ""
    notes: Optional[str] = ""


class UpdateStatusRequest(BaseModel):
    status: str  # Saved | Applied | Interview | Rejected
    notes: Optional[str] = None


class ColdEmailRequest(BaseModel):
    job_description: str
    tailored_resume: str
    hiring_manager_name: str
    company_name: str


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


# --- Tracker endpoints ---

@app.get("/tracker")
def get_all_tracked_jobs():
    """Return all tracked jobs"""
    jobs = tracker.get_all_jobs()
    return {"jobs": jobs}


@app.post("/tracker")
def save_job(request: SaveJobRequest):
    """Save a job to the tracker"""
    job = tracker.add_job(
        title=request.title,
        company=request.company,
        location=request.location,
        description=request.description,
        score=request.score,
        tailored_resume=request.tailored_resume,
        job_url=request.job_url,
        notes=request.notes,
    )
    return job


@app.get("/tracker/{job_id}")
def get_tracked_job(job_id: int):
    """Get a single tracked job by id"""
    job = tracker.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.patch("/tracker/{job_id}")
def update_job_status(job_id: int, request: UpdateStatusRequest):
    """Update the status (and optionally notes) of a tracked job"""
    try:
        updated = tracker.update_status(job_id, request.status, request.notes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if updated is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return updated


@app.delete("/tracker/{job_id}")
def delete_tracked_job(job_id: int):
    """Delete a tracked job"""
    deleted = tracker.delete_job(job_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"success": True}


# --- Cold email endpoint ---

@app.post("/cold-email")
def cold_email(request: ColdEmailRequest):
    """Generate a cold outreach email for a job"""
    email = generate_cold_email(
        job_description=request.job_description,
        tailored_resume=request.tailored_resume,
        hiring_manager_name=request.hiring_manager_name,
        company_name=request.company_name,
    )
    return {"email": email}