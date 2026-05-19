#!/usr/bin/env python3
"""
agent_scripts/scanner.py
Searches for senior growth/product job postings across 4 channels.
Supports multiple search providers: gemini (default), openai, perplexity.
Outputs a JSON array of fresh (deduplicated) job postings to stdout.
Status messages go to stderr so the job-scout agent can parse stdout cleanly.

Usage:
  python3 agent_scripts/scanner.py                   # run all 4 channels
  python3 agent_scripts/scanner.py --dry-run         # print JSON only (no side-effects)
  python3 agent_scripts/scanner.py --channel iimjobs # single channel only
  python3 agent_scripts/scanner.py --limit 5         # max results per channel (default: 10)

Provider selection:
  Set SCANNER_PROVIDER in .env: gemini (default) | openai | perplexity
  See .env.example for required API keys per provider.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    sys.exit("Missing: pip install python-dotenv")

# ── Paths ──────────────────────────────────────────────────────────────────────

REPO_ROOT    = Path(__file__).parent.parent
DIGEST_DIR   = REPO_ROOT / "jobs" / "digest"
PROMPT_FILE  = REPO_ROOT / "agents" / "scanner_prompt.md"

# Config: personal/config.md takes precedence over config.md
_personal_config = REPO_ROOT / "personal" / "config.md"
_default_config  = REPO_ROOT / "config.md"
CONFIG_FILE = _personal_config if _personal_config.exists() else _default_config

load_dotenv(REPO_ROOT / ".env")

SCANNER_PROVIDER = os.getenv("SCANNER_PROVIDER", "gemini").lower()
SEARCH_GEOGRAPHY = os.getenv("SEARCH_GEOGRAPHY", "")

CHANNELS = [
    "target_companies",
    "linkedin_hiring",
    "linkedin_jobs",
    "iimjobs",
]


# ── Config parsing ─────────────────────────────────────────────────────────────

def parse_config(config_path: Path) -> dict:
    """Parse config.md into a structured dict."""
    if not config_path.exists():
        print(f"  [scanner] WARNING: config not found at {config_path}", file=sys.stderr)
        print(f"  [scanner] Copy config.example.md to config.md and fill in your details.", file=sys.stderr)
        return {"target_titles": "", "target_domains": "", "target_companies": []}

    text = config_path.read_text(encoding="utf-8")

    titles_match = re.search(r"\*\*Titles:\*\*\s*(.+)", text)
    target_titles = titles_match.group(1).strip() if titles_match else "Growth Lead, Head of Growth, Director of Growth, VP Growth"

    domain_match = re.search(r"\*\*Domain:\*\*\s*(.+)", text)
    target_domains = domain_match.group(1).strip() if domain_match else "B2C, B2B, SaaS, marketplace"

    company_lines = re.findall(r"^(?!<!--)\s*([^|#\n]+)\s*\|\s*(https?://[^\s|]+)", text, re.MULTILINE)
    target_companies = [{"name": name.strip(), "url": url.strip()} for name, url in company_lines]

    return {
        "target_titles": target_titles,
        "target_domains": target_domains,
        "target_companies": target_companies,
    }


# ── Prompt loading ─────────────────────────────────────────────────────────────

def load_prompt_template(channel: str) -> str:
    """Load the search prompt template for the given channel from scanner_prompt.md."""
    text = PROMPT_FILE.read_text(encoding="utf-8")
    pattern = rf"## {re.escape(channel)}\n(.*?)(?=\n## |\Z)"
    match = re.search(pattern, text, re.DOTALL)
    if not match:
        raise ValueError(f"Prompt template for channel '{channel}' not found in {PROMPT_FILE}")
    return match.group(1).strip()


def build_prompt(channel: str, config: dict, limit: int) -> str:
    """Fill placeholders in the prompt template with config values."""
    template = load_prompt_template(channel)

    companies = config.get("target_companies", [])
    if companies:
        companies_list = "\n".join(f"- {c['name']}: {c['url']}" for c in companies)
    else:
        companies_list = "(No specific companies configured — skip this channel and return: [])"

    geography = SEARCH_GEOGRAPHY if SEARCH_GEOGRAPHY else ""

    return (
        template
        .replace("{target_titles}", config.get("target_titles", ""))
        .replace("{target_domains}", config.get("target_domains", ""))
        .replace("{target_companies_list}", companies_list)
        .replace("{geography}", geography)
        .replace("{limit}", str(limit))
    )


# ── JSON parsing (shared) ──────────────────────────────────────────────────────

def _parse_json_response(output: str) -> list[dict]:
    """Strip markdown code fences if present, then parse as JSON array."""
    text = output.strip()

    if text.startswith("```"):
        lines = text.splitlines()
        inner = []
        for line in lines[1:]:
            if line.strip() == "```":
                break
            inner.append(line)
        text = "\n".join(inner)

    try:
        items = json.loads(text)
        return items if isinstance(items, list) else []
    except json.JSONDecodeError:
        match = re.search(r"\[.*\]", text, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError(f"Could not parse response as JSON:\n{text[:300]}")


# ── Provider implementations ───────────────────────────────────────────────────

def _call_gemini(prompt: str, channel: str) -> list[dict]:
    """Call Gemini CLI with native Google Search. Requires `gemini` CLI installed and authenticated."""
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-pro")

    for attempt in range(2):
        try:
            result = subprocess.run(
                ["gemini", "-m", model, "-p", prompt],
                capture_output=True,
                text=True,
                timeout=180,
            )
            if result.returncode != 0:
                raise RuntimeError(f"gemini CLI error (exit {result.returncode}): {result.stderr.strip()}")
            return _parse_json_response(result.stdout)
        except subprocess.TimeoutExpired:
            if attempt == 0:
                print(f"  [scanner] {channel}: gemini timeout, retrying...", file=sys.stderr)
                continue
            raise RuntimeError(f"gemini timed out twice for channel '{channel}'")
        except (RuntimeError, ValueError) as e:
            if attempt == 0:
                print(f"  [scanner] {channel}: gemini error ({e}), retrying...", file=sys.stderr)
                continue
            raise


def _call_openai(prompt: str, channel: str) -> list[dict]:
    """Call OpenAI Responses API with web_search_preview tool. Requires OPENAI_API_KEY."""
    try:
        from openai import OpenAI
    except ImportError:
        sys.exit("Missing: pip install openai")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set in .env")

    model = os.getenv("OPENAI_MODEL", "gpt-4o")
    client = OpenAI(api_key=api_key)

    for attempt in range(2):
        try:
            response = client.responses.create(
                model=model,
                tools=[{"type": "web_search_preview"}],
                input=prompt,
            )
            return _parse_json_response(response.output_text)
        except Exception as e:
            if attempt == 0:
                print(f"  [scanner] {channel}: openai error ({e}), retrying...", file=sys.stderr)
                continue
            raise RuntimeError(f"OpenAI failed for channel '{channel}': {e}")


def _call_perplexity(prompt: str, channel: str) -> list[dict]:
    """Call Perplexity API (sonar-pro model with built-in web search). Requires PERPLEXITY_API_KEY."""
    try:
        from openai import OpenAI
    except ImportError:
        sys.exit("Missing: pip install openai")

    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        raise RuntimeError("PERPLEXITY_API_KEY is not set in .env")

    model = os.getenv("PERPLEXITY_MODEL", "sonar-pro")
    client = OpenAI(api_key=api_key, base_url="https://api.perplexity.ai")

    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
            )
            return _parse_json_response(response.choices[0].message.content)
        except Exception as e:
            if attempt == 0:
                print(f"  [scanner] {channel}: perplexity error ({e}), retrying...", file=sys.stderr)
                continue
            raise RuntimeError(f"Perplexity failed for channel '{channel}': {e}")


def call_search_provider(prompt: str, channel: str) -> list[dict]:
    """Route to the configured search provider."""
    if SCANNER_PROVIDER == "gemini":
        return _call_gemini(prompt, channel)
    elif SCANNER_PROVIDER == "openai":
        return _call_openai(prompt, channel)
    elif SCANNER_PROVIDER == "perplexity":
        return _call_perplexity(prompt, channel)
    else:
        raise ValueError(
            f"Unknown SCANNER_PROVIDER: '{SCANNER_PROVIDER}'. "
            f"Valid options: gemini, openai, perplexity"
        )


# ── Job validation & normalisation ────────────────────────────────────────────

VALID_LEVELS = {"Senior Manager", "Director", "VP", "Lead", "Head of", "C-Suite"}


def validate_job(job: dict) -> bool:
    """Return False for jobs missing required fields or obviously malformed."""
    if not isinstance(job, dict):
        return False
    if not job.get("company") or not job.get("title") or not job.get("url"):
        return False
    return True


def normalise_job(job: dict, channel: str) -> dict:
    """Ensure all expected keys exist, normalise level strings, add scan_date."""
    level = job.get("level", "")
    if not any(v in level for v in VALID_LEVELS):
        level = "Not specified"

    return {
        "company":             job.get("company", "").strip(),
        "title":               job.get("title", "").strip(),
        "url":                 job.get("url", "").strip(),
        "level":               level,
        "requirements":        job.get("requirements", []) if isinstance(job.get("requirements"), list) else [],
        "salary_range":        job.get("salary_range"),
        "source":              channel,
        "posted_date":         job.get("posted_date"),
        "location":            job.get("location"),
        "description_summary": job.get("description_summary", ""),
        "scan_date":           date.today().isoformat(),
    }


# ── Channel runner ─────────────────────────────────────────────────────────────

def run_channel(channel: str, config: dict, limit: int) -> list[dict]:
    """Build prompt → call provider → validate and normalise. Never raises."""
    try:
        prompt = build_prompt(channel, config, limit)
        raw = call_search_provider(prompt, channel)
        results = [normalise_job(job, channel) for job in raw if validate_job(job)]
        return results[:limit]
    except Exception as e:
        print(f"  [scanner] WARNING: channel '{channel}' failed — {e}", file=sys.stderr)
        return []


# ── Deduplication ──────────────────────────────────────────────────────────────

def _normalise_fingerprint(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower().strip())


def make_fingerprint(job: dict) -> str:
    return _normalise_fingerprint(job["company"]) + "|" + _normalise_fingerprint(job["title"])


def load_seen_fingerprints(digest_dir: Path) -> set[str]:
    """Scan all prior digest *.md files and extract company+title fingerprints."""
    seen: set[str] = set()
    if not digest_dir.exists():
        return seen

    entry_re = re.compile(r"^#{2,4}\s+\d+\.\s+(.+?)\s+—\s+(.+)$", re.MULTILINE)

    for digest_file in sorted(digest_dir.glob("*.md")):
        if digest_file.name == ".gitkeep":
            continue
        text = digest_file.read_text(encoding="utf-8")
        for match in entry_re.finditer(text):
            title, company = match.group(1).strip(), match.group(2).strip()
            fp = _normalise_fingerprint(company) + "|" + _normalise_fingerprint(title)
            seen.add(fp)

    return seen


def deduplicate(jobs: list[dict], seen: set[str]) -> tuple[list[dict], int]:
    """Filter out jobs whose fingerprint appears in seen."""
    fresh, skipped = [], 0
    for job in jobs:
        if make_fingerprint(job) in seen:
            skipped += 1
        else:
            fresh.append(job)
    return fresh, skipped


# ── Summary ────────────────────────────────────────────────────────────────────

def print_summary(jobs: list[dict], channel_stats: dict[str, int], skipped: int):
    total_raw = sum(channel_stats.values())
    print(f"\n[scanner] Scan complete (provider: {SCANNER_PROVIDER}):", file=sys.stderr)
    for ch, count in channel_stats.items():
        print(f"  {ch:20s}: {count} result(s)", file=sys.stderr)
    print(f"  {'TOTAL RAW':20s}: {total_raw}", file=sys.stderr)
    print(f"  {'Duplicates filtered':20s}: {skipped}", file=sys.stderr)
    print(f"  {'Fresh for scoring':20s}: {len(jobs)}", file=sys.stderr)


# ── Main ───────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scan job boards for senior growth/product roles")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print JSON to stdout without any file writes")
    parser.add_argument("--channel", choices=CHANNELS,
                        help="Run only this channel (default: all 4)")
    parser.add_argument("--limit", type=int, default=10,
                        help="Max results per channel (default: 10)")
    parser.add_argument("--provider", choices=["gemini", "openai", "perplexity"],
                        help="Override SCANNER_PROVIDER from .env")
    return parser.parse_args()


def main():
    args = parse_args()

    # CLI provider flag overrides env var
    global SCANNER_PROVIDER
    if args.provider:
        SCANNER_PROVIDER = args.provider

    if not CONFIG_FILE.exists():
        sys.exit(
            f"Error: no config found.\n"
            f"Copy config.example.md to config.md and fill in your details."
        )

    config = parse_config(CONFIG_FILE)
    print(f"[scanner] Config: {CONFIG_FILE.name} | Provider: {SCANNER_PROVIDER}", file=sys.stderr)
    if SEARCH_GEOGRAPHY:
        print(f"[scanner] Geography filter: {SEARCH_GEOGRAPHY}", file=sys.stderr)

    channels_to_run = [args.channel] if args.channel else CHANNELS
    channel_stats: dict[str, int] = {}
    all_jobs: list[dict] = []

    print(f"[scanner] Running {len(channels_to_run)} channel(s)...", file=sys.stderr)

    with ThreadPoolExecutor(max_workers=3) as pool:
        future_to_channel = {
            pool.submit(run_channel, ch, config, args.limit): ch
            for ch in channels_to_run
        }
        for future in as_completed(future_to_channel):
            ch = future_to_channel[future]
            try:
                results = future.result()
                channel_stats[ch] = len(results)
                all_jobs.extend(results)
                print(f"  [scanner] {ch}: {len(results)} result(s)", file=sys.stderr)
            except Exception as e:
                print(f"  [scanner] ERROR {ch}: {e}", file=sys.stderr)
                channel_stats[ch] = 0

    seen = load_seen_fingerprints(DIGEST_DIR)
    fresh_jobs, skipped = deduplicate(all_jobs, seen)

    print_summary(fresh_jobs, channel_stats, skipped)

    if args.dry_run:
        print("[scanner] --dry-run: outputting JSON only.", file=sys.stderr)

    print(json.dumps(fresh_jobs, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
