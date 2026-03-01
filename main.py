"""
Job Application Tracker — AI-Powered Pipeline
=============================================
Features:
  POST /apply        - Paste JD + your resume → get tailored summary + cover letter + log entry
  GET  /applications - View all logged applications
  GET  /applications/{id} - Full detail of one application
  POST /status/{id}  - Update application status (applied/interview/offer/rejected)
  GET  /export       - Download tracker as Excel file
  GET  /stats        - Dashboard stats (total, by status, match scores)
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn

from agents.jd_analyzer import analyze_jd
from agents.resume_tailor import tailor_resume_summary
from agents.cover_letter import generate_cover_letter
from agents.match_scorer import score_match
from tools.tracker_store import TrackerStore
from tools.excel_exporter import export_to_excel

app = FastAPI(
    title="Job Application Tracker",
    description="Paste a JD + your resume → AI tailors your pitch, writes a cover letter, logs everything.",
    version="1.0.0"
)

store = TrackerStore()


# ── REQUEST / RESPONSE MODELS ─────────────────────────────────────────────────

class ApplyRequest(BaseModel):
    job_title: str
    company: str
    job_description: str
    your_resume: str                    # paste your full resume as text
    your_name: str = "Rakesh P V"
    your_email: str = "rakeshpvconnect@gmail.com"
    job_url: Optional[str] = ""

class StatusUpdate(BaseModel):
    status: str                         # applied | interview | offer | rejected | withdrawn


# ── ROUTES ────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "message": "Job Application Tracker API",
        "endpoints": {
            "POST /apply":            "Process a new job application",
            "GET  /applications":     "List all applications",
            "GET  /applications/:id": "Get full detail",
            "POST /status/:id":       "Update status",
            "GET  /export":           "Download Excel tracker",
            "GET  /stats":            "Dashboard statistics",
        }
    }


@app.post("/apply", summary="Process a new job application")
def apply(req: ApplyRequest):
    """
    Full pipeline:
    1. Analyze the JD → extract role, skills, requirements
    2. Score how well your resume matches
    3. Tailor your professional summary for this specific role
    4. Generate a personalized cover letter
    5. Log everything to the tracker
    """
    # Step 1: Analyze JD
    jd_analysis = analyze_jd(req.job_description, req.job_title, req.company)

    # Step 2: Score match
    match = score_match(req.your_resume, req.job_description, jd_analysis)

    # Step 3: Tailor resume summary
    tailored_summary = tailor_resume_summary(
        req.your_resume, req.job_description, jd_analysis, req.job_title
    )

    # Step 4: Generate cover letter
    cover_letter = generate_cover_letter(
        name=req.your_name,
        email=req.your_email,
        job_title=req.job_title,
        company=req.company,
        job_description=req.job_description,
        resume=req.your_resume,
        jd_analysis=jd_analysis
    )

    # Step 5: Log to tracker
    entry = store.add({
        "job_title":        req.job_title,
        "company":          req.company,
        "job_url":          req.job_url,
        "status":           "applied",
        "match_score":      match["score"],
        "match_reasons":    match["reasons"],
        "missing_skills":   match["missing"],
        "key_requirements": jd_analysis["requirements"],
        "key_skills":       jd_analysis["skills"],
        "tailored_summary": tailored_summary,
        "cover_letter":     cover_letter,
    })

    return {
        "application_id":   entry["id"],
        "company":          req.company,
        "job_title":        req.job_title,
        "match_score":      f"{match['score']}/10",
        "match_reasons":    match["reasons"],
        "missing_skills":   match["missing"],
        "tailored_summary": tailored_summary,
        "cover_letter":     cover_letter,
        "message":          "✅ Application logged. Copy the tailored summary and cover letter before applying!",
    }


@app.get("/applications", summary="List all tracked applications")
def list_applications():
    apps = store.get_all()
    return {
        "total": len(apps),
        "applications": [
            {
                "id":          a["id"],
                "company":     a["company"],
                "job_title":   a["job_title"],
                "status":      a["status"],
                "match_score": a["match_score"],
                "applied_at":  a["applied_at"],
                "job_url":     a.get("job_url", ""),
            }
            for a in apps
        ]
    }


@app.get("/applications/{app_id}", summary="Get full application detail")
def get_application(app_id: str):
    app = store.get(app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")
    return app


@app.post("/status/{app_id}", summary="Update application status")
def update_status(app_id: str, update: StatusUpdate):
    valid = {"applied", "interview", "offer", "rejected", "withdrawn"}
    if update.status not in valid:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Choose from: {', '.join(valid)}"
        )
    app = store.update_status(app_id, update.status)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")
    return {"message": f"Status updated to '{update.status}'", "application": app}


@app.get("/export", summary="Download all applications as Excel file")
def export():
    path = export_to_excel(store.get_all())
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="job_applications.xlsx"
    )


@app.get("/stats", summary="Dashboard statistics")
def stats():
    apps = store.get_all()
    if not apps:
        return {"message": "No applications tracked yet."}

    from collections import Counter
    status_counts = Counter(a["status"] for a in apps)
    scores = [a["match_score"] for a in apps if a["match_score"] > 0]

    return {
        "total_applications": len(apps),
        "by_status": dict(status_counts),
        "avg_match_score":  round(sum(scores) / len(scores), 1) if scores else 0,
        "high_match_jobs":  [
            {"company": a["company"], "job_title": a["job_title"], "score": a["match_score"]}
            for a in apps if a["match_score"] >= 7
        ],
        "interview_rate":   f"{round(status_counts.get('interview', 0) / len(apps) * 100)}%",
    }


@app.get("/health")
def health():
    return {"status": "ok", "tracked": len(store.get_all())}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)
