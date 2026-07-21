# ArgusJobs

## Competitive Hiring Intelligence & Job Application Tracking System

ArgusJobs is a comprehensive Python application that monitors job postings across multiple sources and platforms, aggregates hiring data from competitor organizations, and provides intelligent job discovery and application tracking capabilities for strategic roles (Product, Strategy, AI) across European tech companies and global consulting firms.

---

## Problem Statement

Job searching, especially for specialized roles like Product Manager, Strategy, and AI positions, typically involves:
- Manually checking individual company career pages
- Monitoring multiple job boards (Indeed, Glassdoor, LinkedIn)
- Losing track of application deadlines across numerous postings
- Inability to identify hiring trends or competitive signals
- Redundant re-fetching of static job board data

ArgusJobs solves these problems by:
1. Automating job discovery across company ATS systems and public job boards
2. Intelligently filtering for relevant roles (excluding irrelevant engineering positions)
3. Storing jobs in a persistent local database to eliminate re-fetching
4. Automatically parsing and tracking application deadlines
5. Providing competitive hiring signals (who's hiring, where, for what roles)
6. Enabling historical tracking of your application progress

---

## Key Features

### Data Collection
- **Dual-Source Fetching**: Scrapes both company ATS systems (Workday, Greenhouse, Lever) and public job boards (Indeed, Glassdoor, ZipRecruiter)
- **Multi-ATS Support**: Native integrations with Workday, Greenhouse, Lever, and Adzuna aggregator for custom portals
- **Geographic Focus**: Priority coverage of European tech companies (SAP, Siemens, Spotify, Zalando) and North American consulting firms (McKinsey, BCG, Bain, Deloitte, etc.)
- **14 Companies Configured**: Ready-to-use configuration for major employers across multiple regions

### Intelligent Classification
- **Role-Based Filtering**: Automatically classifies jobs into 5 categories:
  - Product (Product Manager, Associate Product Manager, Product Lead)
  - Strategy (Strategist, Management Consultant, Business Advisor)
  - AI/ML (AI Product Manager, AI Strategy, Machine Learning roles)
  - Operations (Program Manager, Operations Lead)
  - Business Analysis

- **Exclusion Logic**: Filters out heavy engineering roles (Backend, Frontend, DevOps, Infrastructure) while maintaining product-focused AI/ML roles

### Database & Persistence
- **SQLite Storage**: Local database eliminates redundant fetches; only new jobs are fetched on subsequent runs
- **Deduplication**: Intelligent duplicate detection by job_id + source combination
- **Fetch History Tracking**: Maintains history of fetch operations per company/source

### Application Tracking
- **Status Management**: Track application status for each job (applied, rejected, interviewing, offered, withdrawn)
- **Application Metadata**: Record application date, custom notes, and decision timeline
- **Historical Insights**: Review your application history and outcomes over time

### Deadline Management
- **Automatic Parsing**: Extracts application deadlines from job descriptions using regex pattern matching
- **Multiple Format Support**: Handles dates in formats like "March 15, 2026", "3/15/2026", "Apply by 30 days"
- **Deadline Warnings**: Auto-tags jobs with deadline status:
  - OK: 7+ days remaining
  - SOON: 3-6 days remaining
  - URGENT: Less than 3 days remaining
  - MISSED: Deadline has passed

### Interactive CLI
- Browse jobs by status (new, applied, archived)
- Filter by role category (Product, Strategy, AI, etc.)
- View deadline warnings and missed deadlines
- Search job details and full descriptions
- Mark jobs as applied with notes

### Graduate Program Tracking
- Dedicated registry for graduate programs, MBA programs, and leadership development initiatives
- Known programs hardcoded (Siemens Graduate Program, SAP Young Professional, BCG Early Careers)
- Auto-discovery via Adzuna search for "graduate program", "MBA", "internship" terms

---

## Architecture

### System Design

```
ArgusJobs Pipeline
[Company ATS Systems] ──┐
                        ├─→ [Fetchers] ──→ [Role Classifier] ──→ [Database] ──→ [CLI Interface]
[Job Boards]            │
  (Indeed, Glassdoor)   └→ [Deadline Parser] ──→ [Tags & Warnings]
```

### Components

#### Data Layer
- **database.py**: SQLite schema and operations
  - Jobs table (all fetched postings with metadata)
  - Applications table (application history and status)
  - Job_tags table (deadline warnings, custom tags)
  - Fetch_history table (tracking fetch operations)

#### Fetchers (fetchers/)
- **workday.py**: Workday ATS scraper (supports multiple Workday instances)
- **greenhouse.py**: Greenhouse public API client
- **lever.py**: Lever public API client
- **adzuna.py**: Adzuna aggregator for custom portals
- **job_boards.py**: Indeed, Glassdoor, ZipRecruiter fetchers

#### Processing
- **role_classifier.py**: ML-like keyword matching for job classification with confidence scoring
- **deadline_parser.py**: NLP-based deadline extraction with multiple format support
- **grad_program_finder.py**: Specialized search for graduate programs and MBA initiatives

#### User Interface
- **view.py**: Interactive CLI for browsing, filtering, and managing jobs
- **main.py**: Orchestration and data pipeline management

---

## Installation

### Requirements
- Python 3.7+
- sqlite3 (included with Python)
- requests library

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/ArgusjJobs.git
cd ArgusJobs
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment (optional, for job board access):
```bash
export ADZUNA_APP_ID="your_adzuna_app_id"
export ADZUNA_APP_KEY="your_adzuna_app_key"
```

Get free Adzuna credentials: https://developer.adzuna.com/

---

## Usage

### Step 1: Discover ATS Board Slugs

Some ATS systems (Workday, Greenhouse) require board slugs or tokens. Discover these automatically:

```bash
python discover.py
```

This tests multiple slug variations and prints which ones are accessible. Update `config.py` with the confirmed working slugs.

### Step 2: Fetch and Store Jobs

Fetch jobs from all configured companies and sources:

```bash
python main.py
```

This operation:
- Queries company ATS systems (Workday, Greenhouse, Lever)
- Queries job boards (Indeed, Glassdoor, ZipRecruiter)
- Classifies jobs by role
- Parses application deadlines
- Stores jobs in local SQLite database
- Only fetches NEW jobs on subsequent runs

Example output:
```
FETCHING & CLASSIFYING JOBS FROM ALL COMPANIES
========================================
Database: jobs.db

EUROPE
--------
  SAP                                      (greenhouse)
    ATS: 45 (12 roles, 8 new)
    Boards: 156 (28 roles, 15 new)
  Spotify                                  (greenhouse)
    ATS: 32 (8 roles, 3 new)
    Boards: 89 (14 roles, 7 new)
```

### Step 3: Browse and Manage Jobs

Launch the interactive CLI:

```bash
python view.py
```

Available commands:

```
stats              Show database statistics (total jobs, by role, deadline warnings)
new [role]         Show new jobs (not yet applied)
applied            Show jobs you've applied to
deadlines          Show deadline warnings (urgent, missed)
role <name>        Show all jobs in a specific role (product, strategy, ai, etc.)
detail <job_id>    Show full job details and description
mark <job_id>      Mark job as applied with optional notes
exit               Exit the CLI
```

Example session:
```
> stats
JOB DATABASE STATS
====================================
Total jobs: 2,847
Total companies: 14
Already applied: 23
Deadline warnings: 12

Jobs by role:
  product:      892 jobs
  strategy:     754 jobs
  ai:           647 jobs
  operations:   412 jobs
  business:     142 jobs

> deadlines
DEADLINE WARNINGS
====================================
1. BCG - Product Manager (San Francisco)
   Deadline: MISSED 2 days ago

2. Spotify - AI Strategy Lead (Stockholm)
   Deadline: URGENT: 1 day left

3. SAP - Product Manager (Berlin)
   Deadline: URGENT: 2 days left

> role product
PRODUCT ROLES
====================================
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

Applied (45):
[shows your applied product roles]
```

---

## Database Schema

### Jobs Table
```sql
job_id TEXT PRIMARY KEY
company TEXT
title TEXT
location TEXT
source TEXT ('ats' or 'indeed', 'glassdoor', 'ziprecruiter')
job_board_source TEXT
url TEXT
salary_min REAL
salary_max REAL
salary_currency TEXT
description TEXT
role_category TEXT ('product', 'strategy', 'ai', 'operations', 'business')
role_confidence REAL (0.0-1.0)
posted_date TEXT
deadline TEXT (YYYY-MM-DD or 'rolling')
fetched_at TEXT (ISO timestamp)
```

### Applications Table
```sql
id INTEGER PRIMARY KEY
job_id TEXT (foreign key)
source TEXT (foreign key)
applied_at TEXT (ISO timestamp)
status TEXT ('applied', 'rejected', 'interviewing', 'offered', 'withdrawn')
notes TEXT
```

### Job_Tags Table
```sql
id INTEGER PRIMARY KEY
job_id TEXT (foreign key)
source TEXT (foreign key)
tag TEXT ('deadline_urgent', 'deadline_missed', 'deadline_soon', 'applied', etc.)
value TEXT (days until deadline)
created_at TEXT (ISO timestamp)
```

---

## Configuration

### config.py

Configure companies, role categories, and job board search:

```python
# Add new companies
COMPANIES = {
    "company_key": {
        "name": "Company Name",
        "type": "tech" or "consulting",
        "region": "europe" or "north_america",
        "ats": "workday" or "greenhouse" or "lever" or "custom",
        "workday_slug": "company-slug",  # for Workday
        "greenhouse_token": "token",      # for Greenhouse
        "fetcher": "workday" or "adzuna"
    }
}

# Define role categories and keywords
INCLUDE_ROLE_CATEGORIES = {
    "product": {
        "keywords": ["product manager", "pm ", "product lead"],
        "exclude": ["product marketing"]
    },
    # ... other roles
}

# Configure job boards to search
ENABLED_JOB_BOARDS = ["indeed", "glassdoor", "ziprecruiter"]
```

---

## Project Structure

```
ArgusJobs/
├── main.py                    # Main orchestration script
├── discover.py               # ATS board slug discovery
├── config.py                 # Company and configuration definitions
├── database.py               # SQLite operations
├── role_classifier.py        # Job role classification
├── deadline_parser.py        # Deadline extraction and parsing
├── grad_program_finder.py    # Graduate program discovery
├── view.py                   # Interactive CLI interface
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── CLAUDE.md                 # Technical documentation
├── jobs.db                   # SQLite database (auto-created)
├── output/                   # JSON export directory
│   ├── jobs_*.json          # Timestamped job exports
│   ├── grad_programs_*.json # Graduate program registry
│   └── summary_*.json       # Fetch statistics
└── fetchers/                # Data fetching modules
    ├── __init__.py
    ├── workday.py
    ├── greenhouse.py
    ├── lever.py
    ├── adzuna.py
    └── job_boards.py
```

---

## Technical Highlights

### Intelligent Duplicate Detection
Jobs are deduplicated by combining `job_id` (generated from title+company+location+date) and `source` (ats/indeed/glassdoor), ensuring:
- Same job posted on multiple boards is tracked separately per source
- Same job posted on company ATS and job boards are both captured
- True duplicates within same source are updated, not re-stored

### Efficient Database Operations
- Only new jobs fetched on subsequent runs (tracks fetch history per company/source)
- Lazy evaluation of job classification (only classify if role matches)
- Indexed queries on frequently searched fields (role_category, source, posted_date)

### Role Classification Algorithm
- Keyword-based matching with confidence scoring
- Multiple keyword detection increases confidence
- Exclusion terms lower confidence (e.g., "engineer" in title lowers AI/ML score)
- Threshold-based inclusion (only include if confidence > 0.5)

### Deadline Parsing
- Regex patterns for 15+ date formats
- Falls back to simpler patterns if specific formats fail
- Handles relative dates ("Apply within 14 days")
- Gracefully handles ambiguous or missing deadlines

---

## Performance Characteristics

- Initial fetch of 14 companies: ~2-5 minutes (depends on network and board availability)
- Subsequent fetches: ~30-60 seconds (only new jobs)
- Database size: ~1MB per 1,000 jobs
- CLI queries: Sub-second response time

---

## Current Capabilities & Roadmap

### Currently Supported (14 companies)
- European Tech: SAP, Siemens, Spotify, Zalando
- European Consulting: McKinsey & Company (Europe), Bain & Company (Europe)
- North American Consulting: McKinsey & Company (USA), BCG, Bain, Deloitte, Accenture, EY, A.T. Kearney, Oliver Wyman

### Immediate Roadmap (v1.1)
- [ ] Web dashboard (Flask/React) as alternative to CLI
- [ ] Email alerts for deadline warnings
- [ ] Email digest of new jobs in subscribed roles
- [ ] Salary trend analysis across regions

### Future Roadmap (v2.0)
- [ ] Media & Entertainment companies (Netflix, Disney, Amazon Studios, Apple TV+)
- [ ] Additional European tech (SoundCloud, Checkout.com, N26, Wise)
- [ ] JavaScript-rendered board support (Selenium integration)
- [ ] Resume/profile matching (identify best-fit roles)
- [ ] Interview tracking integration (calendar sync)
- [ ] Salary negotiation guidance based on collected data

---

## Technical Decisions

### Why SQLite?
- Self-contained, no separate database server required
- Excellent for small-to-medium datasets (10k-100k jobs)
- Native Python support (sqlite3 standard library)
- Easy to backup/transfer (single file)
- Sufficient query performance for this use case

### Why Adzuna?
- Free API access (with rate limits)
- Aggregates Indeed, Glassdoor, ZipRecruiter, and others
- Handles pagination and data normalization
- No web scraping needed (avoid target site detection/blocking)

### Why Regex-based Role Classification?
- Fast (no model loading/inference)
- Interpretable (easy to debug classification decisions)
- Works offline (no API calls)
- Easily customizable per domain

### Why Interactive CLI over Web UI?
- Phase 1 focus: Get data collection & storage right
- Low overhead, no server dependencies
- Fast iteration and testing
- Web dashboard planned for v1.1

---

## Contributing

Contributions welcome! Areas for enhancement:
- Additional company configurations
- Improved deadline parsing (ML-based extraction)
- Web dashboard implementation
- Mobile app
- Integration with other tools (Slack, calendar, resume)

---

## Privacy & Ethics

- This tool scrapes publicly available job postings
- No password/authentication information is stored
- No user data is transmitted to external services (except Adzuna API calls)
- Use responsibly and in accordance with each site's Terms of Service
- Intended for personal use; not for commercial job board scraping

---

## License

MIT License - See LICENSE file for details

---

## Author

Alex Stephens
- Email: alexstephens27@gmail.com
- GitHub: [Your GitHub Profile]

---

## Acknowledgments

- Adzuna for job aggregation API
- Workday, Greenhouse, Lever for public API support
- Python community for excellent libraries (requests, sqlite3, etc.)

---

**Note**: This tool is under active development. Database schema and CLI commands may change. Contributions and feedback welcome!
