# Job Application Tracker — AI-Powered Pipeline

> Paste a job description + your resume → AI scores your match, rewrites your summary, writes a cover letter, and logs everything to a searchable Excel tracker.

Built with **FastAPI + OpenAI GPT-4o-mini + openpyxl**.

---

## What This Does

```
You paste JD + Resume
         │
         ▼
┌─────────────────────────────────────────────────────┐
│                   AI Pipeline                        │
│                                                      │
│  Step 1: JD Analyzer                                 │
│    → Extracts: skills, requirements, tone, keywords  │
│                                                      │
│  Step 2: Match Scorer                                │
│    → Score 1-10 + reasons you match + gaps           │
│                                                      │
│  Step 3: Resume Tailor                               │
│    → Rewrites your summary for this exact role       │
│                                                      │
│  Step 4: Cover Letter Generator                      │
│    → 3-paragraph personalized letter, ready to send  │
│                                                      │
│  Step 5: Log + Export                                │
│    → Saves to JSON + generates Excel tracker         │
└─────────────────────────────────────────────────────┘
         │
         ▼
   Match Score + Tailored Summary + Cover Letter + Excel
```

---

## Project Structure

```
job-tracker/
├── main.py                      # FastAPI app (REST API mode)
├── cli.py                       # Command-line mode (no server needed)
│
├── agents/
│   ├── jd_analyzer.py           # Parses JD → skills, requirements, tone
│   ├── match_scorer.py          # Scores resume vs JD (1-10 with reasons)
│   ├── resume_tailor.py         # Rewrites your summary for the role
│   └── cover_letter.py          # Generates personalized cover letter
│
├── tools/
│   ├── tracker_store.py         # JSON-persistent application store
│   └── excel_exporter.py        # Exports tracker to formatted .xlsx
│
├── outputs/                     # Auto-created: stores JSON + Excel files
├── requirements.txt
├── .env.example
└── README.md
```

---

## Step-by-Step Setup

### Step 1 — Clone

```bash
git clone https://github.com/YOUR_USERNAME/job-tracker.git
cd job-tracker
```

### Step 2 — Virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Add your OpenAI key

```bash
cp .env.example .env
# Edit .env:  OPENAI_API_KEY=sk-your-key-here
```

---

## Two Ways to Use It

### Option A — Command Line (quickest)

```bash
python cli.py
```

Follow the prompts:
```
Job Title:   Software Engineer - Backend
Company:     Securonix
Job URL:     https://securonix.com/careers/...

Paste the Job Description (type END when done):
> We are looking for a Python/Java engineer...
> END

Paste your Resume (type END when done):
> Software Engineer with 2+ years...
> END

⏳ Analyzing job description...
⏳ Scoring your match...
⏳ Tailoring your resume summary...
⏳ Writing your cover letter...
```

Output:
```
── MATCH SCORE: 8/10 ──────────────────────────
✅ Why you match:
   • 2+ years Python and Java backend experience matches exactly
   • FastAPI and Spring Boot in your stack align with their requirements
   • Agile delivery and CI/CD experience directly stated

⚠️  Missing:
   • Laravel/PHP (listed as nice-to-have)

── TAILORED SUMMARY ───────────────────────────
Software Engineer with 2+ years building scalable...

── COVER LETTER ───────────────────────────────
March 01, 2026
Dear Hiring Manager,
...

── LOGGED — Application ID: a1b2c3d4 ──────────
📊 Excel tracker saved to: outputs/job_applications.xlsx
```

---

### Option B — REST API (for automation)

Start the server:
```bash
uvicorn main:app --reload --port 8002
```

Docs at: `http://localhost:8002/docs`

#### Process a new application

```bash
curl -X POST http://localhost:8002/apply \
  -H "Content-Type: application/json" \
  -d '{
    "job_title": "Software Engineer - Backend",
    "company": "Securonix",
    "job_description": "We are looking for...",
    "your_resume": "Software Engineer with 2+ years...",
    "your_name": "Rakesh P V",
    "your_email": "rakeshpvconnect@gmail.com",
    "job_url": "https://securonix.com/careers/123"
  }'
```

Response:
```json
{
  "application_id": "a1b2c3d4",
  "match_score": "8/10",
  "match_reasons": ["Python/Java matches...", "..."],
  "missing_skills": ["Laravel/PHP"],
  "tailored_summary": "Software Engineer with 2+ years...",
  "cover_letter": "March 01, 2026\n\nDear Hiring Manager..."
}
```

#### View all applications

```bash
curl http://localhost:8002/applications
```

#### Update status after interview

```bash
curl -X POST http://localhost:8002/status/a1b2c3d4 \
  -H "Content-Type: application/json" \
  -d '{"status": "interview"}'
```

Status options: `applied` | `interview` | `offer` | `rejected` | `withdrawn`

#### Download Excel tracker

```bash
curl http://localhost:8002/export --output my_applications.xlsx
```

#### View stats dashboard

```bash
curl http://localhost:8002/stats
```

```json
{
  "total_applications": 12,
  "by_status": {"applied": 8, "interview": 3, "offer": 1},
  "avg_match_score": 7.4,
  "high_match_jobs": [{"company": "Securonix", "score": 8}],
  "interview_rate": "25%"
}
```

---

## Excel Output

The exported Excel has 2 sheets:

**Sheet 1 — Applications** (color-coded):
| ID | Company | Job Title | Status | Match Score | Applied At | URL | Skills | Missing |
|---|---|---|---|---|---|---|---|---|
| a1b2 | Securonix | SW Engineer | INTERVIEW 🟢 | 8/10 🟢 | 2026-03-01 | ... | Python, Java | Laravel |

- 🟢 Green = interview/offer/high score
- 🟡 Yellow = applied/medium score
- 🔴 Red = rejected/low score

**Sheet 2 — Summary**:
- Total applications, by-status breakdown
- Average match score, high-match count

---

## AI Agent Breakdown

| Agent | Model | What it does |
|---|---|---|
| `jd_analyzer` | GPT-4o-mini | Extracts skills, requirements, tone, keywords from JD as structured JSON |
| `match_scorer` | GPT-4o-mini | Compares resume vs JD, returns 1-10 score with reasons and gaps |
| `resume_tailor` | GPT-4o-mini | Rewrites summary using JD keywords, company tone, and your actual experience |
| `cover_letter` | GPT-4o-mini | Generates 3-para cover letter with real evidence from your resume |

---

## Cost Estimate

Each application run calls GPT-4o-mini 4 times:
- ~1000-2000 tokens per call
- ~$0.002-0.004 total per application

**Processing 100 applications ≈ $0.40**

---

## Tech Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| LLM | OpenAI GPT-4o-mini |
| Persistence | JSON file (swap for PostgreSQL) |
| Export | openpyxl (Excel) |
| CLI | Python stdin |

---

## Resume Line

> *Built an AI-powered job application tracker using FastAPI and GPT-4o-mini — automates JD analysis, resume tailoring, cover letter generation, and application logging with Excel export; reduced job application prep time by ~80%.*
