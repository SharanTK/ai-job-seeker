# Job Seeker — Feature Roadmap

Product backlog for the job search system, prioritised by impact.

---

## P0 — Foundation (must-have before anything else)

| Feature | Status | Notes |
|---------|--------|-------|
| Master resume in structured format | Done | `master_resume/resume.md` — fill from `resume_example.md` |
| Target role config + relevance rubric | Done | `config.md` — fill from `config.example.md` |
| Preparation guide | Done | `context/preparation_guide.md` — frameworks + your personal skills gap |
| Resume template (ATS rules) | Done | `templates/resume_template.md` |
| Cover letter template | Done | `templates/cover_letter_template.md` |
| Outreach template | Done | `templates/outreach_template.md` |

## P1 — Daily Scanner Agent

| Feature | Status | Notes |
|---------|--------|-------|
| Scanner agent definition | Done | `.claude/agents/job-scout.md` — model: sonnet |
| Scanner prompt with search strategies | Done | `agents/scanner_prompt.md` — 4 channel prompts |
| LinkedIn hiring post scanning | Done | Channel: `linkedin_hiring` in scanner.py |
| LinkedIn job listing scanning (intelligence) | Done | Channel: `linkedin_jobs` in scanner.py |
| IIMjobs scanning | Done | Channel: `iimjobs` in scanner.py |
| Target company career page scanning | Done | Channel: `target_companies` — from your config.md |
| Daily digest output | Done | `jobs/digest/YYYY-MM-DD.md` — scored shortlist with dedup |
| Multi-LLM scanner support | Done | Gemini (default), OpenAI, Perplexity via SCANNER_PROVIDER env var |
| Daily schedule (cron) | To build | Schedule via Claude Code `/schedule` skill |

## P1 — Package Generator (on demand)

| Feature | Status | Notes |
|---------|--------|-------|
| Resume tailoring (ATS-optimised) | Done | job-packager agent — selects from master resume |
| Cover letter generation | Done | 3 paragraphs: hook → matched achievements → close |
| People finder | Done | 2-3 contacts with LinkedIn search strings |
| Outreach message drafting | Done | Connection request + Day 2-3 follow-up per contact |
| Pipeline folder creation | Done | `jobs/pipeline/COMPANY_ROLE_DATE/` with 5 files |

## P2 — Pipeline & Intelligence

| Feature | Status | Notes |
|---------|--------|-------|
| Application pipeline tracker | To build | `status.md` per role with stage tracking |
| Target company list (auto-populated) | To build | Scanner surfaces companies worth tracking → add to config |
| Funding/growth signal monitoring | To build | Spot companies in growth mode via news/Crunchbase |
| Skills/keyword trend tracking | To build | What skills are most demanded in your target roles right now? |

## P3 — Network & Recruiter

| Feature | Status | Notes |
|---------|--------|-------|
| Network mapping | To build | Map your connections to target companies |
| Recruiter outreach automation | To build | Identify and track recruiter relationships |
| Warm intro request workflow | To build | Structure asks for referrals through mutual connections |
