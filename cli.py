"""
cli.py — Run the job tracker from command line (no server needed)
Usage: python cli.py
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()

from agents.jd_analyzer    import analyze_jd
from agents.resume_tailor  import tailor_resume_summary
from agents.cover_letter   import generate_cover_letter
from agents.match_scorer   import score_match
from tools.tracker_store   import TrackerStore
from tools.excel_exporter  import export_to_excel

store = TrackerStore()


def divider(title=""):
    line = "─" * 60
    if title:
        print(f"\n{line}\n  {title}\n{line}")
    else:
        print(line)


def run():
    print("\n🎯 Job Application Tracker — AI Pipeline")
    divider()

    # Get inputs
    job_title   = input("Job Title:   ").strip() or "Software Engineer"
    company     = input("Company:     ").strip() or "Acme Corp"
    job_url     = input("Job URL:     ").strip() or ""
    your_name   = input("Your Name:   ").strip() or "Rakesh P V"
    your_email  = input("Your Email:  ").strip() or "rakeshpvconnect@gmail.com"

    print("\nPaste the Job Description (type END on a new line when done):")
    jd_lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        jd_lines.append(line)
    job_description = "\n".join(jd_lines)

    print("\nPaste your Resume (type END on a new line when done):")
    resume_lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        resume_lines.append(line)
    your_resume = "\n".join(resume_lines)

    if not job_description or not your_resume:
        print("❌ JD and Resume are required.")
        sys.exit(1)

    # Run pipeline
    print("\n⏳ Analyzing job description...")
    jd_analysis = analyze_jd(job_description, job_title, company)

    print("⏳ Scoring your match...")
    match = score_match(your_resume, job_description, jd_analysis)

    print("⏳ Tailoring your resume summary...")
    tailored_summary = tailor_resume_summary(your_resume, job_description, jd_analysis, job_title)

    print("⏳ Writing your cover letter...")
    cover_letter = generate_cover_letter(
        your_name, your_email, job_title, company,
        job_description, your_resume, jd_analysis
    )

    # Log
    entry = store.add({
        "job_title":        job_title,
        "company":          company,
        "job_url":          job_url,
        "status":           "applied",
        "match_score":      match["score"],
        "match_reasons":    match["reasons"],
        "missing_skills":   match["missing"],
        "key_requirements": jd_analysis["requirements"],
        "key_skills":       jd_analysis["skills"],
        "tailored_summary": tailored_summary,
        "cover_letter":     cover_letter,
    })

    # Print results
    divider(f"MATCH SCORE: {match['score']}/10")
    print("✅ Why you match:")
    for r in match["reasons"]:
        print(f"   • {r}")
    if match["missing"]:
        print("\n⚠️  Missing:")
        for m in match["missing"]:
            print(f"   • {m}")

    divider("TAILORED SUMMARY (copy to resume)")
    print(tailored_summary)

    divider("COVER LETTER (copy and send)")
    print(cover_letter)

    divider(f"LOGGED — Application ID: {entry['id']}")
    print(f"Company:  {company}")
    print(f"Role:     {job_title}")
    print(f"Score:    {match['score']}/10")
    print(f"Status:   applied")

    # Export Excel
    export_path = export_to_excel(store.get_all())
    print(f"\n📊 Excel tracker saved to: {export_path}")
    divider()


if __name__ == "__main__":
    run()
