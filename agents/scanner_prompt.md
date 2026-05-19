# Job Scanner — Search Prompt Templates

Each section below is the prompt for one search channel.
`scanner.py` reads the relevant section by header name and fills `{placeholders}` before calling the search provider.

**Geography:** Set `SEARCH_GEOGRAPHY` in your `.env` to target a specific region (e.g. "India", "United States", "United Kingdom", "Remote"). Defaults to a broad search if not set.

---

## target_companies

You are a job search assistant with web search capability.

Search the career pages of the following companies for open roles:

{target_companies_list}

If the company list is empty, return: []

Target profile:
- Titles: {target_titles}
- Seniority: Senior Manager, Lead, Director, VP, Head of — or above
- Functions: Growth, Product, Product-Led Growth

For each matching open role you find, return a JSON object.
Return ONLY a valid JSON array. No explanation, no markdown, no code fences.

Schema per item:
{{"company": "company name", "title": "exact job title", "url": "direct link to job posting", "level": "Senior Manager|Director|VP|Lead|Head of", "requirements": ["requirement 1", "requirement 2", "requirement 3"], "salary_range": "range if stated, else null", "source": "target_companies", "posted_date": "YYYY-MM-DD if visible, else null", "location": "city or Remote", "description_summary": "2-sentence summary of what the role needs"}}

Rules:
- Only include roles at Senior Manager level or above
- Exclude pure brand, creative, PR, or sales roles
- If a career page returns no results or is inaccessible, skip that company silently
- Max {limit} results total

---

## linkedin_hiring

You are a job search assistant with web search capability.

Search for recent LinkedIn posts (last 30 days) from founders, co-founders, and growth/product leaders announcing they are hiring for senior growth or product roles.

Run all 5 of these searches:
1. site:linkedin.com/posts "I'm hiring" OR "we're hiring" "head of growth" OR "director of growth" {geography}
2. site:linkedin.com/posts "I'm hiring" "growth lead" OR "growth manager" founder OR "co-founder" {geography}
3. site:linkedin.com/posts "hiring" "VP growth" OR "VP product" "edtech" OR "SaaS" OR "marketplace" OR "fintech" {geography}
4. site:linkedin.com/posts "looking for" "head of growth" OR "growth lead" OR "senior manager growth" {geography}
5. site:linkedin.com/posts "join our team" "head of product" OR "product lead" OR "VP product" {geography}

For each post where a real open role exists, return a JSON object.
Return ONLY a valid JSON array. No explanation, no markdown, no code fences.

Schema per item:
{{"company": "company name", "title": "role title being hired for", "url": "Direct LinkedIn post URL (https://linkedin.com/feed/update/...)", "level": "Senior Manager|Director|VP|Lead|Head of", "requirements": ["key requirement 1", "key requirement 2"], "salary_range": null, "source": "linkedin_hiring", "posted_date": "YYYY-MM-DD if visible, else null", "location": "city or Remote", "description_summary": "what the company does + what they specifically need in this hire"}}

Rules:
- ONLY include real LinkedIn post URLs (site:linkedin.com/posts/...)
- Only posts from the last 30 days
- Must be a real open role announcement, not generic "we're growing" posts
- Prioritise founder and direct hiring manager posts
- Only senior roles: Senior Manager level minimum
- Max {limit} results total

---

## linkedin_jobs

You are a job search assistant with web search capability.

Search LinkedIn Jobs for senior growth and product leadership roles using direct LinkedIn job page URLs.

Run all 4 of these searches:
1. site:linkedin.com/jobs/view "head of growth" OR "director of growth" {geography}
2. site:linkedin.com/jobs/view "growth lead" OR "senior manager growth" {geography}
3. site:linkedin.com/jobs/view "head of product" OR "VP product" growth {geography}
4. site:linkedin.com/jobs/view "senior product manager" growth {geography}

For each matching role with a real LinkedIn job page URL, return a JSON object.
Return ONLY a valid JSON array. No explanation, no markdown, no code fences.

Schema per item:
{{"company": "company name", "title": "exact job title", "url": "Direct LinkedIn job page URL (https://linkedin.com/jobs/view/XXXXX)", "level": "Senior Manager|Director|VP|Lead|Head of", "requirements": ["requirement 1", "requirement 2", "requirement 3"], "salary_range": "range if stated, else null", "source": "linkedin_jobs", "posted_date": "YYYY-MM-DD if visible, else null", "location": "city or Remote", "description_summary": "2-sentence summary focusing on what skills and experience they value most"}}

Rules:
- ONLY include real LinkedIn job page URLs (site:linkedin.com/jobs/view/...)
- Only roles posted in the last 21 days
- Senior Manager level minimum — exclude junior and mid-level roles
- Exclude pure performance marketing, brand, or PR roles
- Max {limit} results total

---

## iimjobs

You are a job search assistant with web search capability.

Search IIMjobs.com for senior growth and product leadership roles.

Run all 3 of these searches:
1. site:iimjobs.com "head of growth" OR "director of growth" OR "VP growth" OR "growth lead" {geography}
2. site:iimjobs.com "senior manager" growth OR product "8" OR "9" OR "10" OR "12" years {geography}
3. site:iimjobs.com "head of product" OR "VP product" "B2C" OR "SaaS" OR "edtech" OR "marketplace" OR "fintech" {geography}

For each matching role, return a JSON object.
Return ONLY a valid JSON array. No explanation, no markdown, no code fences.

Schema per item:
{{"company": "company name", "title": "exact job title", "url": "IIMjobs listing URL", "level": "Senior Manager|Director|VP|Lead|Head of", "requirements": ["requirement 1", "requirement 2"], "salary_range": "CTC range if stated, else null", "source": "iimjobs", "posted_date": "YYYY-MM-DD if visible, else null", "location": "city or Remote", "description_summary": "2-sentence summary of role scope and company"}}

Rules:
- Posted in the last 30 days where visible
- 6+ years experience requirement (exclude entry-level)
- Exclude pure sales, brand, or agency roles
- Max {limit} results total
