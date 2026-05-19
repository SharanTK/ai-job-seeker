# AI Job Seeker

An automated job search system that discovers relevant senior roles, scores them against your profile, and generates fully tailored application packages — resume, cover letter, LinkedIn outreach, and people-to-reach — on demand.

Human-in-the-loop by design: the system surfaces opportunities and prepares materials. You decide what to send and to whom.

---

## What it does

**Daily scan:** Searches 4 channels in parallel (target company career pages, LinkedIn hiring posts, LinkedIn job listings, IIMjobs) and produces a scored shortlist with match rationale.

**Package generation:** When you pick a role, generates an ATS-optimised resume (drawn from your master resume), a tailored cover letter, LinkedIn search strings for 2-3 relevant contacts, and outreach messages for each.

**Deduplication:** Roles seen in previous digests are filtered out automatically so the feed stays fresh.

---

## Architecture

```
You: "scan for jobs"
         ↓
scanner.py (Python) — calls your search provider in parallel across 4 channels
  Provider options: Gemini CLI | OpenAI gpt-4o | Perplexity sonar-pro
         ↓
job-scout (Claude Sonnet) — scores roles against your config rubric, writes digest
         ↓
You pick a role: "generate package for Acme Corp"
         ↓
job-packager (Claude Opus) — tailors resume, writes cover letter, finds people, drafts outreach
         ↓
jobs/pipeline/ACMECORP_HEAD_OF_GROWTH_YYYYMMDD/
  resume.md · cover_letter.md · outreach.md · job.md · status.md
```

The scanner uses web-search-capable models to find jobs. The package generator uses Claude (via Claude Code) for highest-quality writing. See [architecture docs](context/phase2_architecture.md) for more detail.

---

## Requirements

- Python 3.11+
- [Claude Code](https://claude.ai/code) (for the job-scout and job-packager agents)
- One of these for web search (configure in `.env`):
  - **Gemini CLI** (default) — [install here](https://github.com/google-gemini/gemini-cli), run `gemini auth`
  - **OpenAI API key** — needs gpt-4o access with web search
  - **Perplexity API key** — uses the `sonar-pro` model

---

## Quick start

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/ai-job-seeker.git
cd ai-job-seeker

# 2. Install Python dependencies
pip install python-dotenv openai   # openai package is used by all three providers

# 3. Set up your config
cp config.example.md config.md        # fill in your target roles and companies
cp master_resume/resume_example.md master_resume/resume.md  # fill in your achievements

# 4. Set up your search provider
cp .env.example .env
# Edit .env: set SCANNER_PROVIDER and the matching API key

# 5. Open Claude Code in this folder
claude

# 6. Run your first scan
# Say: "scan for jobs"
```

---

## File structure

```
ai-job-seeker/
  config.md                  ← your target roles + rubric (gitignored, fill from config.example.md)
  config.example.md          ← template
  master_resume/
    resume.md                ← all your career achievements (gitignored, fill from resume_example.md)
    resume_example.md        ← template
  personal/                  ← gitignored — put any extra personal files here
  context/
    preparation_guide.md     ← interview frameworks + fill in your personal strengths/gaps
    phase2_architecture.md   ← how the system works
    feature_roadmap.md       ← backlog of planned features
    company_research.md      ← guide to building your target company list
  agents/
    scanner_prompt.md        ← search prompts for each channel (geography-configurable)
  agent_scripts/
    scanner.py               ← multi-LLM scanner (runs the search)
  templates/
    resume_template.md       ← ATS formatting rules
    cover_letter_template.md ← tone and structure rules
    outreach_template.md     ← message templates for different contact types
  jobs/
    digest/                  ← daily digests land here (gitignored)
    pipeline/                ← application packages land here (gitignored)
  .claude/
    agents/
      job-scout.md           ← Claude Code agent for scanning + scoring
      job-packager.md        ← Claude Code agent for package generation
  .env                       ← your API keys (gitignored)
  .env.example               ← template
```

---

## Configuration

### config.md — your job search profile

Copy from `config.example.md`. Key sections:

- **Target roles** — job titles, seniority level, function, domain, geography
- **Strengths to emphasise** — what to highlight in every application
- **Company preferences** — stage, culture, international scope
- **Target companies** — career page URLs for direct monitoring (format: `Company | URL | Why`)
- **Relevance rubric** — must-haves and nice-to-haves that drive scoring

### master_resume/resume.md — your achievement bank

Copy from `master_resume/resume_example.md`. Write 10-15 bullets per role — more than you'll ever send. The packager agent selects the best 4-8 for each application based on the JD.

Every bullet should:
- Lead with the quantified result ("Grew ARR 40% by..." not "Led initiative to...")
- Have a number ($X revenue, X% improvement, team of X)
- Be grouped by theme so the packager can find the right cluster

### Search provider

Set `SCANNER_PROVIDER` in `.env`:

| Provider | Best for | Setup |
|----------|----------|-------|
| `gemini` (default) | Best Google Search quality | Install [Gemini CLI](https://github.com/google-gemini/gemini-cli), run `gemini auth` |
| `openai` | Good results, API-based | Set `OPENAI_API_KEY` in `.env` |
| `perplexity` | Simple setup, good search | Set `PERPLEXITY_API_KEY` in `.env` |

### Geography

Set `SEARCH_GEOGRAPHY` in `.env` to filter searches by location:

```
SEARCH_GEOGRAPHY=India
SEARCH_GEOGRAPHY=United States
SEARCH_GEOGRAPHY=Remote
```

Leave blank for a broad global search.

---

## Usage

All commands are spoken to Claude Code (open Claude Code in this folder with `claude`):

| What to say | What happens |
|-------------|--------------|
| `"scan for jobs"` | Runs the scanner, scores roles, shows you the digest table for approval |
| `"generate package for [Company]"` | Builds tailored resume, cover letter, people finder, outreach for the role |
| `"show me today's digest"` | Reads and displays the current digest |
| `"what's the status of my Acme Corp application?"` | Reads the pipeline status file for that company |

---

## Privacy

Your personal data never touches the repo:
- `config.md` — gitignored
- `master_resume/resume.md` — gitignored
- `jobs/digest/*.md` — gitignored
- `jobs/pipeline/*/` — gitignored
- `personal/` — gitignored
- `.env` — gitignored

Only framework files (templates, agents, scanner code) are committed.

---

## Roadmap

See [context/feature_roadmap.md](context/feature_roadmap.md) for the full backlog. Planned features include pipeline tracking, funding signal monitoring, and network mapping.

---

## Contributing

PRs welcome. The most useful contributions are:
- New search channels (additional job boards, niche communities)
- Additional search provider implementations
- Improvements to the scoring rubric or digest format

---

## License

MIT
