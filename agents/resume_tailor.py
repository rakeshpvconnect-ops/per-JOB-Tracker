"""
Resume Tailor — rewrites your professional summary to match the specific JD
Uses keywords, tone, and requirements from the JD analysis
"""

import os
from openai import OpenAI
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def tailor_resume_summary(
    resume: str,
    job_description: str,
    jd_analysis: dict,
    job_title: str
) -> str:
    """
    Rewrite only the professional summary section of the resume
    to be laser-targeted at this specific role.
    Returns the new summary as a plain string (3-5 sentences).
    """
    prompt = f"""
You are an expert resume writer. Rewrite the professional summary for this candidate
to perfectly match the job they're applying for.

Target Role: {job_title}
Company Tone: {jd_analysis.get('company_tone', 'professional')}
Top Keywords to naturally include: {', '.join(jd_analysis.get('top_3_keywords', []))}
Key Requirements to address: {', '.join(jd_analysis.get('requirements', [])[:3])}

Candidate's Current Resume:
{resume[:3000]}

Rules:
- 3-5 sentences only
- Start with their title and years of experience
- Naturally weave in the top keywords
- Match the company tone ({jd_analysis.get('company_tone', 'professional')})
- Be specific, not generic — no fluff like "passionate team player"
- Do NOT invent experience they don't have
- Write in first-person-free style (no "I")

Return ONLY the summary text, no labels or headers.
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    return response.choices[0].message.content.strip()
