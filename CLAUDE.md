# AI Job Seeker — System Design

## Vision

A multi-channel automated job search system that discovers relevant senior growth/product roles, prepares tailored application materials, and identifies people to reach at target companies. Human-in-the-loop: all applying, messaging, and connecting is done by you after review.

## How It Works

### Daily Scanner Agent (`.claude/agents/job-scout.md`)

Runs daily or when you say "scan for jobs" / "run job scout".

**Channel priority (highest to lowest conversion):**
1. **Target company monitoring** — Check career pages of companies you're tracking (from `config.md`)
2. **LinkedIn hiring posts** — Founders/HMs posting "I'm hiring" (warmer, less competitive)
3. **LinkedIn job listings (as intelligence)** — Not primarily to apply through, but to understand what companies want and spot companies worth approaching through warmer channels
4. **IIMjobs** — Senior growth/product roles (swap for your preferred job board)

**Output:** `jobs/digest/YYYY-MM-DD.md` — a shortlist of 3-8 roles with relevance scores, match notes, and gap notes. You review and pick which to pursue.

### Package Generator (on demand)

When you pick a role from the digest, say "generate package for [company]":
1. Tailored resume from `master_resume/resume.md` (ATS-optimised)
2. Cover letter (3 paragraphs: hook → matched achievements → confident close)
3. People to reach at the company (2-3 people: titles, LinkedIn search terms)
4. Outreach messages (connection request + follow-up per person type)
5. Saves to `jobs/pipeline/COMPANY_ROLE_DATE/`

### Core Principles
- **Human-in-the-loop** — Never apply, send messages, or connect on your behalf
- **Digest first, packages second** — Surface the shortlist, you pick, then generate
- **Intelligence over volume** — LinkedIn posts are research, not the primary apply channel
- **ATS-friendly** — Resumes use standard headers, plain text, keyword matching
- **Tailored, not generic** — Every resume and cover letter is customised to the specific role

## Folder Structure

```
job_seeker/
  master_resume/
    resume.md               <- your master resume (gitignored — fill from resume_example.md)
    resume_example.md       <- template to get started
  config.md                 <- your target roles and rubric (gitignored — fill from config.example.md)
  config.example.md         <- template to get started
  personal/                 <- gitignored — any extra personal files (company research, PDF resume, etc.)
  context/
    feature_roadmap.md      <- product backlog for this system
    preparation_guide.md    <- interview frameworks + fill in your personal strengths/gaps
    phase2_architecture.md  <- how the system works
    company_research.md     <- guide to building your target company list
  agents/
    scanner_prompt.md       <- search prompt templates for the scanner (geography-configurable)
  agent_scripts/
    scanner.py              <- multi-LLM scanner (gemini / openai / perplexity)
  templates/
    resume_template.md      <- ATS formatting rules
    cover_letter_template.md
    outreach_template.md
  jobs/
    digest/                 <- daily scan digests (gitignored)
    pipeline/               <- tailored application packages (gitignored)
  .env                      <- your API keys (gitignored — fill from .env.example)
  .env.example              <- template
  .claude/
    agents/
      job-scout.md          <- Claude Code agent for daily scanning
      job-packager.md       <- Claude Code agent for package generation
```

## Setup

1. Copy `config.example.md` → `config.md` and fill in your target roles and companies
2. Copy `master_resume/resume_example.md` → `master_resume/resume.md` and fill in your achievements
3. Copy `.env.example` → `.env` and set your `SCANNER_PROVIDER` + API key
4. Say "scan for jobs" to run your first digest

## Multi-LLM Configuration

Set `SCANNER_PROVIDER` in `.env`:

| Value | Provider | What you need |
|-------|----------|---------------|
| `gemini` (default) | Gemini CLI | Install `gemini` CLI, run `gemini auth` |
| `openai` | OpenAI gpt-4o | `OPENAI_API_KEY` in `.env` |
| `perplexity` | Perplexity sonar-pro | `PERPLEXITY_API_KEY` in `.env` |

The package generation agents (job-scout, job-packager) run via Claude Code and use Claude natively.
