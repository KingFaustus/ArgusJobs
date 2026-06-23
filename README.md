# ArgusJobs — Competitive Hiring Analysis

Monitor product, strategy, and AI hiring signals from competitors across Europe and North America. Track graduate programs and MBA hiring separately.

## Features

✅ **Dual-source job collection** — Company ATS systems + job boards (Indeed, Glassdoor, ZipRecruiter)  
✅ **Role-based classification** — Filter for Product/Strategy/AI roles (exclude heavy engineering)  
✅ **European tech focus** — SAP, Siemens, Spotify, Zalando, and European consultants  
✅ **Graduate program registry** — Track Siemens grad hiring, MBA programs, leadership development  
✅ **Multi-ATS support** — Workday, Greenhouse, Lever, Adzuna aggregator  
✅ **Organized by role & source** — Results: Product → Strategy → AI → Operations, split by ATS vs job boards  

## Quick Start

### Setup
```bash
cd ArgusJobs
pip install -r requirements.txt
```

### Run Phase 1: Fetch & Classify
```bash
# Step 1: Discover correct Workday board slugs
python discover.py

# Update config.py with confirmed slugs, then:

# Step 2: Fetch & classify all jobs, find grad programs
python main.py
```

Results:
- `output/jobs_*.json` — Jobs organized by role, split by source (ATS vs job boards)
- `output/grad_programs_*.json` — Graduate & MBA program registry
- `output/summary_*.json` — Fetch statistics (ATS jobs + board jobs counted separately)

**Output structure in jobs_*.json:**
```json
{
  "product": {
    "ats": [...company careers site jobs...],
    "job_boards": [...Indeed, Glassdoor, ZipRecruiter jobs...]
  },
  "strategy": {
    "ats": [...],
    "job_boards": [...]
  }
}
```

---

## Supported Companies

### European Tech & Consulting (Priority 1)

| Company | Country | ATS | Type |
|---------|---------|-----|------|
| SAP | Germany | Greenhouse | Tech |
| Siemens | Germany | Custom | Tech (has grad program) |
| Spotify | Sweden | Greenhouse | Tech |
| Zalando | Germany | Adzuna | Tech |
| McKinsey Europe | Multiple | Adzuna | Consulting |
| Bain Europe | Multiple | Workday | Consulting |

### North American Consulting (Original Set)

| Company | ATS | Type |
|---------|-----|------|
| McKinsey USA | Adzuna | Consulting |
| BCG | Workday | Consulting |
| Bain | Workday | Consulting |
| Deloitte | Workday | Consulting |
| Accenture | Adzuna | Consulting |
| EY | Adzuna | Consulting |
| A.T. Kearney | Workday | Consulting |
| Oliver Wyman | Workday | Consulting |

### Supported Data Sources

**Company ATS Systems:**
- **Workday** — Most common for consulting & large enterprises
- **Greenhouse** — Public API, used by tech companies (SAP, Spotify)
- **Lever** — Public API, ready to integrate
- **Adzuna** — Aggregator fallback for custom/unknown portals

**Job Boards (Aggregated):**
- **Indeed** — Largest job board, most postings
- **Glassdoor** — Company insights + job postings
- **ZipRecruiter** — Recruiter-sourced jobs

All job board data sourced via Adzuna API (requires free API key)

### Role Categories (Output Priority Order)

1. **Product** — Product Manager, PM, APM, Product Lead
2. **Strategy** — Strategist, Strategy Lead, Consultant, Advisor
3. **AI** — AI PM, AI Strategy, ML Product, Data Science (non-engineering)
4. **Operations** — Program Manager, Project Manager, Operations Lead
5. **Business** — Business Analyst, Analyst, Business Manager

Heavy engineering roles (Backend, Frontend, DevOps, ML Engineer, etc.) are excluded.

---

## Configuration

### In config.py:

1. **Update Workday slugs** — Run `discover.py`, find working URLs, update config
2. **Add Greenhouse/Lever tokens** — Found in company careers page HTML/JavaScript
3. **Role filtering** — Customize `INCLUDE_ROLE_CATEGORIES` for your needs
4. **Graduate programs** — Known programs registry auto-searches via Adzuna

Example Workday URL:
```
https://bcg.wd1.myworkdayjobs.com/en-US/jobs
                 ^^^-- slug here
```

### Environment Variables:

```bash
# For Adzuna fallback (custom portals)
export ADZUNA_APP_ID="your_id"
export ADZUNA_APP_KEY="your_key"
# Free at: https://developer.adzuna.com/
```

---

## Roadmap

- [x] **Phase 1** — Job discovery, role classification, grad programs (current)
- [ ] **Phase 2** — SQLite deduplication, skill extraction
- [ ] **Phase 3** — Salary normalization across regions/roles
- [ ] **Phase 4** — Hiring velocity trends (jobs/week), attrition signals
- [ ] **Phase 5** — Media companies & studios (Netflix, Disney, etc.)

---

## Adzuna Setup (Optional Fallback)

For custom portals, use Adzuna API as fallback:

```bash
export ADZUNA_APP_ID="your_id"
export ADZUNA_APP_KEY="your_key"
```

Get free API key at: https://developer.adzuna.com/

---

## Development

```bash
# Run discovery to test all configured boards
python discover.py

# Fetch all jobs
python main.py

# Check output
ls -la output/
cat output/jobs_*.json | head -50
```

---

## License

MIT
