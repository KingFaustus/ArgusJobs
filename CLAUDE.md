# ArgusJobs — Project Context

## Overview

ArgusJobs is a competitive hiring intelligence system that monitors public job postings from consulting firms, European tech companies, and global enterprises.

**Goal**: Identify hiring signals, demand shifts, and talent strategies by analyzing:
- Product/Strategy/AI hiring (exclude heavy engineering)
- European tech hiring first (SAP, Siemens, Spotify, Zalando)
- Graduate program trends (Siemens, MBA programs)
- Regional hiring velocity and patterns

---

## Architecture

### Phase 1: Discovery, Fetch & Classify (Current)
- **discover.py** — Test Workday/Greenhouse/Lever board slugs for each company
- **main.py** — Orchestrate dual-source fetching (ATS + job boards), classify jobs by role, find graduate programs
- **config.py** — Companies (by region), role definitions, graduate program registry, job board config
- **role_classifier.py** — Tag jobs (Product/Strategy/AI/Ops/Business), exclude engineering
- **grad_program_finder.py** — Search for & track graduate programs, MBA programs
- **fetchers/** — Modular scrapers:
  - **ats/** — Workday, Greenhouse, Lever, Adzuna (company careers sites)
  - **job_boards/** — Indeed, Glassdoor, ZipRecruiter (via Adzuna aggregation)

### Phase 2: Deduplication & Parsing (Planned)
- SQLite database tracking jobs over time
- Duplicate detection (same role posted multiple times/regions)
- Extract key fields: required skills, experience level, compensation bands

### Phase 3: Regional Analysis (Planned)
- Salary normalization (convert to USD by region/role)
- Hiring velocity by region (jobs/week trend)
- Skill demand heatmaps (which regions hiring for what roles)
- Seniority shift analysis (junior vs senior hiring trends)

---

## Current Status

### What Works ✓
- ✓ Dual-source fetching (ATS + Indeed/Glassdoor/ZipRecruiter)
- ✓ SQLite database for job storage & deduplication
- ✓ Application tracking (mark applied, track status)
- ✓ Deadline parsing & warning tags
- ✓ Interactive CLI (view.py) for browsing jobs
- ✓ Role classification (Product/Strategy/AI/Ops/Business, excludes engineering)
- ✓ Graduate program registry & search
- ✓ Config for 14 companies (6 European + 8 North American)

### Blockers / Next Steps
- **European companies** — Verify Greenhouse/Lever board tokens for SAP, Spotify
- **Workday slugs** — Run discover.py to confirm: "bcg" vs "bcg-careers" etc.
- **JS-rendered boards** — Siemens, Zalando may need Selenium for full scraping
- **Deadline parsing** — Improving accuracy of deadline detection from descriptions
- **UI expansion** — Could add web dashboard instead of just CLI

---

## Key Files

**Fetching & Classification:**
| File | Purpose |
|------|---------|
| `config.py` | Companies (by region), ATS types, role definitions, grad registry, job board config |
| `role_classifier.py` | Classify jobs (Product/Strategy/AI/Ops), exclude engineering roles |
| `grad_program_finder.py` | Search for graduate programs, MBA programs across companies |
| `discover.py` | Test Workday/Greenhouse/Lever slug variants |
| `main.py` | Orchestrate dual-source fetching, classify, store in DB |

**Fetchers:**
| File | Purpose |
|------|---------|
| `fetchers/workday.py` | Workday board scraper (most consulting firms) |
| `fetchers/greenhouse.py` | Greenhouse public API (SAP, Spotify) |
| `fetchers/adzuna.py` | Adzuna aggregator (fallback for custom portals) |
| `fetchers/job_boards.py` | Indeed, Glassdoor, ZipRecruiter fetchers (via Adzuna) |

**Database & Tracking:**
| File | Purpose |
|------|---------|
| `database.py` | SQLite schema & operations (jobs, applications, tags, fetch history) |
| `deadline_parser.py` | Parse deadlines from job descriptions, calculate warnings |
| `view.py` | Interactive CLI for browsing & managing jobs |

---

## Next Steps

1. **Run discovery**: `python discover.py` to find correct Workday slugs
2. **Update config.py** with confirmed slugs
3. **Run main.py** to verify fetching works
4. **Implement Phase 2** once we have consistent job data flowing

---

## Design Notes

### Role Classification
- Keyword-based matching on job title + description
- Confidence scoring (multiple matches = higher score)
- Excludes: backend, frontend, DevOps, infrastructure, engineer, developer
- Fallback: jobs without a role are marked as "other"

### Graduate Programs
- Known programs: hardcoded registry (Siemens Grad, SAP YP, BCG Early Careers)
- Auto-discovery: Adzuna search for "graduate program", "MBA", "internship" terms
- Results de-duplicated and grouped by company

### Output Structure
```
output/
├── jobs_YYYYMMDD_HHMMSS.json  # Jobs organized by role category
├── grad_programs_*.json       # Graduate & MBA program registry
└── summary_*.json            # Fetch statistics
```

### Expansion Roadmap
1. **Media/Studios** (Phase 2) — Netflix, Disney, Warner Bros, Apple TV+, Amazon Studios
2. **More European** (Phase 2) — Zalando, SoundCloud, Checkout.com
3. **Selenium support** (Phase 3) — JavaScript-rendered boards (Siemens, Zalando)
4. **Database tracking** (Phase 3) — SQLite deduplication, historical trends

---

## Questions?

Check README.md for setup instructions. All fetchers are ready to extend.
