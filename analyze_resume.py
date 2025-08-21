import re

def analyze_resume(resume_text, job_description):
    if not resume_text:
        return {"error": "No text extracted from resume."}

    prompt = f"""
    You are an expert ATS (Applicant Tracking System) evaluator and HR professional.
    Compare the following resume with the job description and return the analysis in JSON format only.
    Do not include any extra commentary, code fences, or labels like 'json'.
    
    Resume:
    {resume_text}

    Job Description:
    {job_description}

    Your JSON must strictly follow this format:
    {{
        "ats_score": <ATS score out of 100>,
        "skills_found": [list of matched skills],
        "missing_skills": [list of missing skills],
        "suggestions": "Detailed suggestions for improvement",
        "recommended_courses": [list of recommended courses],
        "strengths": [list of strengths],
        "weaknesses": [list of weaknesses]
    }}
    """

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)

    try:
        # Remove markdown code block fences if present
        cleaned = re.sub(r"^```(?:json)?|```$", "", response.text.strip(), flags=re.MULTILINE).strip()
        return json.loads(cleaned)
    except Exception as e:
        return {"error": f"Failed to parse AI response: {e}", "raw": response.text}
