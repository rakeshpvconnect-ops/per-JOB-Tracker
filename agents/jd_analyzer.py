"""
JD Analyzer — extracts structured info from a job description
Output: role summary, required skills, nice-to-have, experience level, key responsibilities
"""

import os, json
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def analyze_jd(job_description: str, job_title: str, company: str) -> dict:
    """
    Parse a raw JD into structured fields using GPT-4o-mini.
    Returns a dict with: requirements, skills, nice_to_have, experience, tone
    """
    prompt = f"""
You are a professional job analyst. Analyze this job description and return a JSON object.

Job Title: {job_title}
Company: {company}

Job Description:
{job_description}

Return ONLY valid JSON (no markdown, no explanation) with this exact structure:
{{
  "role_summary": "2-sentence summary of what this role does",
  "requirements": ["req1", "req2", "req3"],
  "skills": ["skill1", "skill2", "skill3"],
  "nice_to_have": ["optional1", "optional2"],
  "experience_level": "junior|mid|senior",
  "company_tone": "startup|corporate|technical|creative",
  "top_3_keywords": ["kw1", "kw2", "kw3"]
}}
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"}
    )

    raw = response.choices[0].message.content
    return json.loads(raw)
