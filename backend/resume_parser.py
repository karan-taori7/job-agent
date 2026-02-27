import json
import PyPDF2
from llm_client import call_llm

def extract_text_from_pdf(pdf_file):
    """
    Extract all text from a PDF file.
    """
    text = ""
    reader = PyPDF2.PdfReader(pdf_file)
    
    for page in reader.pages:
        text += page.extract_text() + "\n"
    
    return text


def parse_resume_to_json(pdf_file):
    """
    Takes a PDF resume and converts it to structured JSON using AI.
    """
    
    # Step 1: Extract text from PDF
    raw_text = extract_text_from_pdf(pdf_file)
    
    # Step 2: Use AI to structure it
    prompt = f"""
    Here is a resume in raw text format:
    
    {raw_text}
    
    Convert this resume into a JSON object with this exact structure:
    {{
        "name": "Full Name",
        "email": "email@example.com",
        "phone": "phone number",
        "linkedin": "linkedin url or null",
        "github": "github url or null",
        "education": [
            {{
                "school": "University Name",
                "degree": "Degree Name",
                "dates": "Start - End"
            }}
        ],
        "skills": {{
            "languages": ["Python", "Java"],
            "frameworks": ["Flask", "Django"],
            "cloud": ["AWS", "Docker"],
            "databases": ["PostgreSQL"],
            "tools": ["Git", "Jenkins"]
        }},
        "experience": [
            {{
                "company": "Company Name",
                "title": "Job Title",
                "location": "City, Country",
                "dates": "Start - End",
                "bullets": [
                    "Achievement 1",
                    "Achievement 2"
                ]
            }}
        ]
    }}
    
    Return ONLY valid JSON. No explanation, no markdown, no code blocks.
    """
    
    response = call_llm(prompt, system_prompt="You are a resume parser. Return only valid JSON, nothing else.")
    
    # Step 3: Parse the JSON response
    try:
        # Clean up response if needed
        response = response.strip()
        if response.startswith("```"):
            response = response.split("```")[1]
            if response.startswith("json"):
                response = response[4:]
        response = response.strip()
        
        resume_json = json.loads(response)
        return resume_json
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        print(f"Response was: {response[:500]}")
        return None