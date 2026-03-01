"""
Match Scorer — scores how well your resume matches a JD (1-10)
Returns: score, reasons you match, skills you're missing
"""

import os, json
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def score_match(resume: str, job_description: str, jd_analysis: dict) -> dict:
    """
    Compare resume vs JD and return a match score with breakdown.
    """
    prompt = f"""
You are an expert technical recruiter. Score how well this resume matches the job description.

Job Requirements: {json.dumps(jd_analysis.get('requirements', []))}
Required Skills:  {json.dumps(jd_analysis.get('skills', []))}
Top Keywords:     {json.dumps(jd_analysis.get('top_3_keywords', []))}

Resume:
{resume[:3000]}

Return ONLY valid JSON:
{{
  "score": 7,
  "reasons": ["reason you match 1", "reason you match 2", "reason you match 3"],
  "missing": ["skill or exp you lack 1", "skill or exp you lack 2"],
  "recommendation": "1-sentence advice to improve chances"
}}

Score guide: 9-10=perfect fit, 7-8=strong match, 5-6=partial match, 3-4=weak match, 1-2=poor fit
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)
