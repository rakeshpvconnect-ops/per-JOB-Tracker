"""
Cover Letter Generator — writes a personalized, non-generic cover letter
Tailored to: company tone, role requirements, candidate's actual experience
"""

import os
from openai import OpenAI
import json
from datetime import date

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_cover_letter(
    name: str,
    email: str,
    job_title: str,
    company: str,
    job_description: str,
    resume: str,
    jd_analysis: dict
) -> str:
    """
    Generate a full, ready-to-send cover letter.
    3 paragraphs: hook → evidence → closing.
    """
    today = date.today().strftime("%B %d, %Y")

    prompt = f"""
You are an expert cover letter writer. Write a compelling, personalized cover letter.

Candidate: {name} | {email}
Role: {job_title} at {company}
Today's Date: {today}
Company Tone: {jd_analysis.get('company_tone', 'professional')}
Role Summary: {jd_analysis.get('role_summary', '')}
Top Requirements: {', '.join(jd_analysis.get('requirements', [])[:4])}
Key Skills Needed: {', '.join(jd_analysis.get('skills', [])[:4])}

Candidate Resume (for evidence):
{resume[:2500]}

Write a 3-paragraph cover letter:

Paragraph 1 (Hook — 2-3 sentences):
- Open with WHY this specific company excites you (not generic)
- Mention 1 specific thing about the role/company
- State your years of experience and primary stack

Paragraph 2 (Evidence — 3-4 sentences):
- Pick 2-3 SPECIFIC achievements from the resume that match the requirements
- Use numbers and impact where possible
- Connect them directly to what the role needs

Paragraph 3 (Closing — 2 sentences):
- Express enthusiasm, request interview
- Professional sign-off

Format:
{today}

Dear Hiring Manager,

[paragraph 1]

[paragraph 2]

[paragraph 3]

Warm regards,
{name}
{email}

Rules:
- Sound human, not robotic
- Never use: "I am writing to express", "I am passionate", "I would be a great fit"
- Be specific — mention actual technologies, actual results
- Match the {jd_analysis.get('company_tone', 'professional')} tone
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
    )

    return response.choices[0].message.content.strip()
