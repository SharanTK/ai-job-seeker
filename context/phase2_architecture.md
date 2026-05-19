# Job Seeker — Architecture

*How the system works and why each piece is designed the way it is.*

---

## The Big Idea

The system uses different AI models for different jobs — because not every task deserves the same model, and some tasks are better suited to different models entirely:

| Task | Model | Why |
|------|-------|-----|
| Searching the web for jobs | **Gemini / OpenAI / Perplexity** | These providers have native web search. Fast and parallelisable — perfect for scanning 4 channels simultaneously. |
| Scoring roles and writing the daily digest | **Claude Sonnet (via Claude Code)** | Good reasoning at lower cost. Applies your rubric and formats a clean digest. |
| Writing your resume, cover letter, and outreach | **Claude Opus (via Claude Code)** | Highest quality — this output goes to actual employers. Worth the extra cost. |

---

## How a Daily Scan Works

```
"scan for jobs" (or 9 AM cron)
         ↓
scanner.py searches 4 channels simultaneously:
  1. Career pages of your target companies (from config.md)
  2. LinkedIn: founders/HMs posting "I'm hiring"
  3. LinkedIn: job listings (used as intelligence, not primary apply channel)
  4. IIMjobs (or your preferred job board): senior growth/product roles

Scanner returns structured JSON: company, title, link, requirements, salary, summary
         ↓
Claude Sonnet (job-scout agent):
  - Filters out roles seen in past digests
  - Applies your must-have/nice-to-have rubric from config.md
  - Scores each role: Strong / Good / Stretch
  - Shows you a table and waits for your approval
         ↓
On approval → writes jobs/digest/YYYY-MM-DD.md
```

You're always in the loop. Nothing gets written until you approve. Nothing ever gets applied to or messaged automatically.

---

## How a Package Gets Generated

When you pick a role from the digest and say "generate package for [company]":

```
Claude Opus (job-packager agent) reads:
  - The role entry from your digest
  - Your master resume (all achievement bullets)
  - All 3 templates (resume, cover letter, outreach)
  - Your preparation guide (reframing guide, strengths)
         ↓
Produces 4 documents:
  1. Resume — bullets selected from master resume, reworded to mirror JD language
  2. Cover letter — 3 paragraphs: hook → matched achievements → confident close
  3. People finder — 2-3 contacts at the company with LinkedIn search strings
  4. Outreach messages — connection request + follow-up for each person
         ↓
Saves everything to:  jobs/pipeline/COMPANY_ROLE_YYYYMMDD/
         ↓
Shows you each file and waits for your edits
```

---

## What a Daily Digest Looks Like

```markdown
# Job Digest — 2026-04-11

Scanned: 4 channels · Found: 23 raw results · Filtered: 5 duplicates · Shortlist: 7 roles

---

## Strong Match

### 1. Head of Growth — Acme Corp
Source: LinkedIn hiring post (founder)  |  Location: Remote  |  Salary: Not disclosed

Why strong:
- Full-funnel growth ownership — direct match to your experience
- Multi-market scope — direct match
- Experimentation culture — direct match

Nice-to-haves matched: 5/6
Gap: Fintech domain — new vertical, adjacent to your background

Requirements: 8-12 years, led teams of 5+, P&L ownership, SQL/analytics
```

---

## What a Pipeline Folder Looks Like

```
jobs/pipeline/ACMECORP_HEAD_OF_GROWTH_20260411/
  job.md           ← Original JD + source link + digest tier
  resume.md        ← Tailored resume (selected bullets from master resume)
  cover_letter.md  ← 3-paragraph cover letter, role-specific
  outreach.md      ← 2-3 contacts with LinkedIn search strings + messages
  status.md        ← Timeline tracker (dates, contacts reached, outcome)
```

---

## How Deduplication Works

Every job is given a "fingerprint" — a normalised version of `company + title` (all lowercase, no punctuation). Before Sonnet scores anything, it checks all your past digests and filters out any role whose fingerprint already appeared.

If a role appeared in last Tuesday's digest, it won't show up again this week. This keeps the digest fresh and focused on new opportunities.

To revisit an old role: copy the JD directly into `jobs/inbox/` and trigger the packager manually — dedup only applies to scanner output.

---

## Multi-LLM Scanner

The scanner (`agent_scripts/scanner.py`) supports three search providers, configured via `SCANNER_PROVIDER` in your `.env`:

| Provider | Search method | Setup |
|----------|--------------|-------|
| `gemini` (default) | Native Google Search via Gemini CLI | Install `gemini` CLI, run `gemini auth` |
| `openai` | Web search via OpenAI Responses API | Set `OPENAI_API_KEY` in `.env` |
| `perplexity` | Native web search via Perplexity API | Set `PERPLEXITY_API_KEY` in `.env` |

Gemini is recommended as the default — it has the most reliable Google Search grounding.
