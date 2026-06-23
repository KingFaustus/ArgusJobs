# ArgusJobs — Project Context

## Overview

ArgusJobs is a competitive hiring intelligence system that monitors public job postings from consulting firms (McKinsey, BCG, Bain, Deloitte, etc.) across their various ATS platforms.

**Goal**: Identify hiring signals, demand shifts, and skill requirements by analyzing when/where/how these firms are hiring.

---

## Architecture

### Phase 1: Discovery & Fetch (Current)
- **discover.py** — Test which Workday/Greenhouse/Lever board slugs actually exist for each company
- **main.py** — Orchestrate fetching from all configured ATS platforms
- **config.py** — Company metadata and board configurations
- **fetchers/** — Modular scrapers for each ATS platform

### Phase 2: Deduplication & Parsing (Planned)
- SQLite database to track jobs over time
- Duplicate detection (same job posted multiple times/locations)
- Extract key fields: required skills, experience level, compensation bands

### Phase 3: Analysis (Planned)
- Salary normalization across locations/levels
- Hiring velocity trends (jobs/week by company)
- Skill demand heatmaps
- Seniority level shift analysis

---

## Current Status

### What Works
- ✓ Config structure for all 8 companies
- ✓ Workday, Greenhouse, Lever, Adzuna fetchers (scaffolding complete)
- ✓ discover.py tests slug variations automatically
- ✓ main.py orchestrates fetching and saves JSON output

### Blockers / In Progress
- **Workday slugs** — Need to run `discover.py` and confirm which slugs actually work (e.g., "bcg" vs "bcg-careers" vs "careers-bcg")
- **Greenhouse/Lever** — No companies currently configured; these platforms ready for integration once board tokens/IDs discovered
- **Custom portals** — McKinsey, Accenture, EY need either web scraping or Adzuna fallback

---

## Key Files

| File | Purpose |
|------|---------|
| `config.py` | Company list, ATS types, board slugs (update this after discover.py runs) |
| `discover.py` | Test all slug variants, print working URLs |
| `main.py` | Fetch from all configured companies, save to JSON |
| `fetchers/workday.py` | Workday board scraper (most used) |
| `fetchers/adzuna.py` | Adzuna aggregator (fallback for custom portals) |

---

## Next Steps

1. **Run discovery**: `python discover.py` to find correct Workday slugs
2. **Update config.py** with confirmed slugs
3. **Run main.py** to verify fetching works
4. **Implement Phase 2** once we have consistent job data flowing

---

## Notes for Future Work

- Workday URLs follow pattern: `https://{slug}.wd1.myworkdayjobs.com/en-US/jobs`
- Many Workday boards paginate via JavaScript (may need Selenium for full scrape later)
- Adzuna requires API credentials (free tier available)
- Consider rate limiting if scaling to more companies

---

## Questions?

Check README.md for setup instructions. All fetchers are ready to extend.
