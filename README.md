# ArgusJobs

**Competitive hiring intelligence and application tracking. Fourteen companies. Two data sources. Zero missed deadlines.**

ArgusJobs processes competitor job postings through an intelligent pipeline — fetching from company ATS systems and public job boards, classifying roles by category, parsing application deadlines, detecting warnings, and storing everything in a persistent database. Built in Python with SQLite, multi-source fetchers, and an interactive CLI. Monitor when competitors hire, where, and for which roles. Track your own applications across multiple sources without the friction.

| Manual Job Search | ArgusJobs |
|------------------|-----------|
| Check 14 company websites individually | Fetches from ATS + Indeed + Glassdoor automatically |
| Sift through 100+ generic roles per company | Filters to Product/Strategy/AI roles only (excludes engineering noise) |
| Lose track of application deadlines | Auto-detects deadlines and flags urgency (3 days, 7 days, missed) |
| Recheck same boards weekly for new jobs | Database stores jobs once; only new ones fetched next run |
| Apply then forget which stage each is at | Track status per job (applied, interviewed, rejected, offered) |
| Manually analyze competitor hiring trends | Aggregated view of who's hiring for what, across regions |
| No deadline visibility across applications | Dashboard shows deadline warnings sorted by urgency |

![Python](https://img.shields.io/badge/Python-3.7+-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![SQLite](https://img.shields.io/badge/Database-SQLite-lightblue) ![Job-Search](https://img.shields.io/badge/Use-Job%20Search-red)

---

## The Problem

Specialized job searches—especially for Product Manager, Strategy, and AI roles—span multiple sources and platforms. Company ATS systems (Workday, Greenhouse) have the authoritative job listings but require visiting each company individually. Public job boards (Indeed, Glassdoor, ZipRecruiter) aggregate across companies but mix in noise (backend engineer roles, contractor positions, old postings). Application tracking is fragmented: spreadsheets, email drafts, browser bookmarks. Deadlines slip because they're buried in job descriptions. Hiring trends at competitors go unnoticed.

The friction is threefold:
1. **Data fragmentation** — Information scattered across 14 company sites + 3 job boards
2. **Cognitive overhead** — Manually filtering 100+ irrelevant roles per company to find 5 that match your target profile
3. **Deadline blindness** — Application deadlines parsed manually from descriptions, easy to miss or lose track of

This toolkit addresses all three. It centralizes job discovery, applies intelligent filtering, and creates a single source of truth for tracking applications and deadlines.

---

## What It Does

Given configuration for 14 companies across Europe and North America, ArgusJobs fetches jobs continuously from both official ATS systems and public job boards, classifies them by role, parses deadlines, and stores everything in a local SQLite database.

**Pipeline output per job:**

| # | Feature | Description |
|---|---------|-------------|
| 1 | Dual-Source Fetch | Queries both company ATS (Workday, Greenhouse, Lever) and job boards (Indeed, Glassdoor, ZipRecruiter) |
| 2 | Intelligent Classification | Categorizes into Product, Strategy, AI, Operations, or Business roles using keyword matching + confidence scoring |
| 3 | Role Filtering | Excludes irrelevant engineering roles (Backend, Frontend, DevOps, Infrastructure) while keeping product-focused AI/ML roles |
| 4 | Deadline Extraction | Parses application deadlines from job descriptions using 15+ regex patterns and date formats |
| 5 | Deadline Warnings | Tags with urgency (OK: 7+ days, SOON: 3-6 days, URGENT: <3 days, MISSED: passed) |
| 6 | Deduplication | Tracks same job across multiple sources and platforms; detects true duplicates vs. multiple postings |
| 7 | Application Tracking | Records when you applied, application status, and custom notes per job |
| 8 | Database Storage | Stores in SQLite; only fetches new jobs on subsequent runs (eliminates redundant scrapes) |
| 9 | Salary Extraction | Captures salary ranges, currency, and location for trend analysis |
| 10 | Interactive CLI | Browse by role, filter by status (new / applied / interviewing), view deadline warnings |
| 11 | Graduate Program Registry | Dedicated tracking for grad programs and MBA hiring at each company |
| 12 | Fetch History | Tracks when each company/source was last fetched; prevents duplicate work |

**Sample CLI session:**

```
ArgusJobs - Job Management System
════════════════════════════════════════════════════════════════════════════════

> stats

JOB DATABASE STATS
════════════════════════════════════════════════════════════════════════════════
Total jobs: 2,847
Total companies: 14
Already applied: 23
Deadline warnings: 12

Jobs by role:
   product:        892 jobs
   strategy:       754 jobs
   ai:             647 jobs
   operations:     412 jobs
   business:       142 jobs

> deadlines

DEADLINE WARNINGS
════════════════════════════════════════════════════════════════════════════════
1. BCG - Product Manager (San Francisco)
   Deadline: MISSED 2 days ago

2. Spotify - AI Strategy Lead (Stockholm)
   Deadline: URGENT: 1 day left

3. SAP - Product Manager (Berlin)
   Deadline: URGENT: 2 days left

> role product

PRODUCT ROLES
════════════════════════════════════════════════════════════════════════════════
Total product jobs: 892

Not applied (847):
1. McKinsey - Senior Product Manager
   Location: New York
   Role: product | Source: ats
   Deadline: OK: 14 days

2. Spotify - Product Manager  
   Location: Stockholm
   Role: product | Source: job_boards
   Deadline: OK: 21 days
```

---

## Why This Matters

### Competitive Advantage
Knowing where competitors are hiring, in which roles, and at what velocity is a strategic signal. If Spotify and SAP both post 5 AI Strategy roles in a week, you know that space is heating up. Tracking this across all 14 companies reveals hiring trends that job boards do not surface. For career planning and skill development, this intelligence is invaluable.

### Time Savings
A professional spending 5–10 minutes per day checking job boards across 14 sites is investing 1.5–3 hours per week on discovery. ArgusJobs reduces that to a one-time setup and 2–3 minutes per week to review new roles. That reclaims 1–2.5 hours per week, or 50–130 hours per year. At a consultant's typical billing rate, that is $7,500–$30,000 in recovered capacity per year.

### Deadline Management
The average job application window is 2–4 weeks. Applications across 14 companies mean 5–10 concurrent opportunities. Manual deadline tracking (spreadsheet, calendar entries, email reminders) easily loses one or two. Missing a deadline on a target role because the deadline was buried in a job description three weeks ago is frustrating and entirely preventable. ArgusJobs surfaces deadlines proactively, sorted by urgency.

### Application Cohesion
Most professionals applying to multiple roles use fragmented tracking: browser bookmarks, email drafts, a spreadsheet. ArgusJobs centralizes everything—one database, one CLI, one source of truth for "which jobs have I applied to, which am I interviewing for, which have I been rejected from?"

---

## Architecture

The system runs in layers: fetch, classify, store, query.

```
Company ATS Systems                Job Boards
(Workday, Greenhouse, Lever)   (Indeed, Glassdoor, ZipRecruiter)
    │                                   │
    └─────────────┬─────────────────────┘
                  │
                  ▼
            [Fetchers]
          (Multi-source)
                  │
                  ▼
         [Role Classifier]
      (Product/Strategy/AI/Ops)
                  │
                  ▼
       [Deadline Parser]
     (Extract & calculate warnings)
                  │
                  ▼
           [Deduplicator]
      (job_id + source keys)
                  │
                  ▼
         [SQLite Database]
      (Jobs, Applications, Tags)
                  │
                  ▼
           [CLI Interface]
      (Browse, filter, track)
```

**Component responsibilities:**

| Component | File | Input | Output |
|-----------|------|-------|--------|
| Workday Fetcher | `fetchers/workday.py` | Workday slug | Job listings + metadata |
| Greenhouse Fetcher | `fetchers/greenhouse.py` | Board token | Job listings via public API |
| Adzuna Fetcher | `fetchers/adzuna.py` | Company name | Job listings from aggregator |
| Job Board Fetcher | `fetchers/job_boards.py` | Company name | Indeed/Glassdoor/ZipRecruiter jobs |
| Role Classifier | `role_classifier.py` | Job title + description | Role category + confidence score (0–1) |
| Deadline Parser | `deadline_parser.py` | Job description | Deadline string (YYYY-MM-DD) or "rolling" |
| Database | `database.py` | Classified job | Stored in SQLite; tracks new vs. existing |
| CLI | `view.py` | User command | Filtered/sorted view of database |

**Database schema:**

```
jobs
├── job_id (PRIMARY KEY: company-title-location-date)
├── company, title, location, source
├── role_category (product/strategy/ai/operations/business)
├── role_confidence (0.0–1.0)
├── salary_min, salary_max, salary_currency
├── url, description, posted_date, deadline
└── fetched_at (ISO timestamp)

applications
├── job_id, source (FOREIGN KEYS)
├── applied_at (ISO timestamp)
├── status (applied/rejected/interviewing/offered/withdrawn)
└── notes (custom text)

job_tags
├── job_id, source (FOREIGN KEYS)
├── tag (deadline_urgent/deadline_missed/deadline_soon/applied)
└── value (e.g., days until deadline)

fetch_history
├── company, source
├── fetched_at (ISO timestamp)
├── jobs_found, jobs_new, jobs_updated
```

---

## Feature Deep Dive

### Dual-Source Fetching
Company ATS systems (Workday, Greenhouse, Lever) are the source of truth—they have jobs that never make it to public boards. But you cannot check 14 ATS systems daily. Public job boards aggregate across companies but add latency (job posted → LinkedIn → Indeed = 2–3 days). ArgusJobs fetches both and deduplicates intelligently: if the same job appears on the company ATS and Indeed, it is tracked with a `source` field indicating both sources. This ensures you do not miss anything and do not re-fetch stale data.

### Intelligent Role Classification
Not all jobs in a company's careers page are relevant. A Product Manager role is; an Infrastructure Engineer role is not. ArgusJobs defines 5 role categories (Product, Strategy, AI, Operations, Business) with keyword patterns for each. Each pattern has a confidence score. The classifier matches against job title and description, accumulates confidence from multiple keyword hits, and includes only jobs with confidence > 0.5. This filters out 80–90% of irrelevant roles while catching the ones that matter.

The system excludes heavy engineering roles (Backend, Frontend, DevOps) but includes AI/ML roles focused on product (AI Product Manager, AI Strategy, data science roles for product teams). This distinction is important: you want to hear about AI roles that are strategic or product-focused, not roles where you would be implementing ML infrastructure.

### Deadline Parsing
Job descriptions use inconsistent date formats and deadline language. ArgusJobs uses 15+ regex patterns to extract:
- Explicit dates: "Deadline: March 15, 2026"
- Relative dates: "Apply within 30 days"
- Natural language: "Applications close on Friday"

For each extracted deadline, it calculates days until deadline and tags the job (OK: 7+ days, SOON: 3-6 days, URGENT: <3 days, MISSED: already passed). Rolling deadlines are tagged separately. The parser handles ambiguous or missing deadlines gracefully—no exception thrown, just a tag indicating "no deadline found."

### Deduplication
The same job often appears in multiple places: company ATS, Indeed, Glassdoor, LinkedIn. Naive storage would result in three copies. ArgusJobs generates a `job_id` from title + company + location + posted_date. It then uses `(job_id, source)` as the composite primary key—the same job on two platforms is two records, each with a different source. This lets you see "Spotify - Product Manager" appears on both the Spotify careers site (ats) and Indeed (job_boards), and both are tracked separately. True duplicates (same job ID, same source) are updated, not re-inserted.

### Application Tracking with Status
Every job you apply to gets a record in the `applications` table with timestamp, status, and optional notes. Status can be applied (just sent it), rejected, interviewing, offered, or withdrawn. You can query "show me all jobs I'm interviewing for" or "show me rejections from the past week" to understand your pipeline at a glance.

### Database Persistence
The first run fetches all jobs; subsequent runs check the database and only fetch jobs posted after the last fetch time for that company/source. This eliminates redundant API calls and network overhead. The database file (`jobs.db`) is a single file—easy to backup, transfer, or version control.

### CLI with Progressive Disclosure
The CLI is optimized for the most common queries: "Show me new product roles," "Show me jobs with deadline warnings," "Mark this job as applied." Complex queries (filtering by salary range + location + deadline + company) are possible but not primary—the interface emphasizes speed for the 80/20 use case.

---

## Installation & Setup

### Requirements
- Python 3.7+
- sqlite3 (included with Python)
- requests library

### Quick Start

```bash
git clone https://github.com/KingFaustus/ArgusJobs.git
cd ArgusJobs
pip install -r requirements.txt

# Step 1: Discover ATS board configurations
python discover.py

# Step 2: Fetch and store jobs
python main.py

# Step 3: Browse and manage
python view.py
```

### Configuration

Edit `config.py` to:
- Add/remove companies
- Adjust role keywords
- Configure which job boards to search
- Set Adzuna API credentials (optional, for custom portals)

```python
COMPANIES = {
    "spotify": {
        "name": "Spotify",
        "type": "tech",
        "region": "europe",
        "ats": "greenhouse",
        "greenhouse_token": "spotify",  # from careers page
        "fetcher": "greenhouse",
    }
}

ENABLED_JOB_BOARDS = ["indeed", "glassdoor", "ziprecruiter"]

INCLUDE_ROLE_CATEGORIES = {
    "product": {
        "keywords": ["product manager", "pm ", "product lead"],
        "exclude": ["product marketing"]
    },
    # ...
}
```

### Environment Variables (Optional)

For custom portal job board fallback:
```bash
export ADZUNA_APP_ID="your_id"
export ADZUNA_APP_KEY="your_key"
```

Get free credentials: https://developer.adzuna.com/

---

## CLI Commands

```
> stats              Show database stats (total jobs, by role, deadline warnings)
> new                Show jobs not yet applied to
> new product        Show new product manager roles only
> applied            Show jobs you've applied to
> deadlines          Show jobs with deadline warnings (urgent, missed)
> role strategy      Show all strategy roles
> detail <job_id>    Show full job details
> mark <job_id>      Mark job as applied
```

---

## Technical Decisions

**SQLite over PostgreSQL/MongoDB.** For 2,000–5,000 jobs, SQLite is sufficient, self-contained, and requires zero DevOps. If the system scales to millions of records or needs concurrent write access, PostgreSQL would be the natural migration. But for a single-user job tracking tool, SQLite is the right choice: fast, reliable, and portable.

**Adzuna for job boards instead of web scraping.** Scraping Indeed directly is fragile (HTML selectors break when the site redesigns) and risky (violates ToS). Adzuna aggregates Indeed, Glassdoor, and ZipRecruiter via a public API, handles pagination and normalization, and is maintained. We pay the cost of a slight latency increase (2–3 days) but gain reliability and ethical clarity.

**Keyword-based classification over ML/LLM.** A transformer model would be more accurate at role classification, but adds complexity (model loading, inference latency, dependency management). Regex keyword matching is fast, interpretable, and sufficient for this use case. When classification fails, it is obvious why ("strategy" in title but matched against "engineer" keywords), and the fix is a one-line config change. This beats a black-box ML model where tweaking weights is opaque.

**Interactive CLI over web dashboard.** A web dashboard (Flask, React) is aesthetically nicer but adds server overhead and deployment complexity. The CLI is fast, works offline, and invites iterative commands ("show me strategy roles," then "show me deadlines for roles I didn't apply to yet"). v2.0 will add a web dashboard; v1.0 is CLI-first to ship quickly.

**Regional priority: Europe first.** Most 2024 hiring for AI/Strategy roles is happening in Berlin (SAP, Zalando, early-stage tech) and Stockholm (Spotify, SoundCloud). Configuring European companies first reflects where the market is hottest. North American consultants (McKinsey, BCG, Bain) are included because they hire globally and have defined career ladders.

---

## Roadmap

**v1.0 (Current)**
- Dual-source fetching (ATS + job boards)
- Role classification and filtering
- Deadline parsing and warnings
- Application tracking
- SQLite persistence
- Interactive CLI

**v1.1 (Next)**
- Web dashboard (Flask/React)
- Email alerts for deadline warnings
- Email digest of new roles by category
- Salary range analysis and trends

**v2.0 (Future)**
- Media & entertainment companies (Netflix, Disney, Amazon Studios)
- Additional European tech (SoundCloud, Checkout.com, Wise)
- Selenium support for JavaScript-rendered boards
- Resume/profile matching
- Interview stage tracking with calendar integration

---

## Performance

- Initial fetch of 14 companies: 2–5 minutes (network-dependent)
- Subsequent fetches: 30–60 seconds (only new jobs)
- Database size: ~1MB per 1,000 jobs
- CLI queries: Sub-second response time

---

## License

MIT License — See LICENSE file for details

---

## Contributing

Contributions welcome! Open an issue or PR for:
- New company configurations
- Improved deadline parsing
- Web dashboard implementation
- Bug reports

---

**ArgusJobs is in active development. Built to solve a real problem: tracking competitive hiring signals and managing your own job search without the friction.**
