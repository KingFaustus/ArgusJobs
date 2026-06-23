# ArgusJobs — Competitive Hiring Analysis

Track hiring signals from your competitors by monitoring their public job postings across multiple ATS platforms.

## Quick Start

### Setup
```bash
# Clone and install
git clone <repo>
cd ArgusJobs
pip install -r requirements.txt
```

### Phase 1: Discover & Fetch
```bash
# Step 1: Find correct ATS board slugs
python discover.py

# Update config.py with working slugs, then:

# Step 2: Fetch jobs
python main.py
```

Results saved to `output/jobs_*.json`.

---

## Supported Platforms

### Currently Configured (8 firms)

| Company | ATS | Status |
|---------|-----|--------|
| McKinsey | Custom portal | Discovery phase |
| BCG | Workday | Needs slug verification |
| Bain | Workday | Needs slug verification |
| Deloitte | Workday | Needs slug verification |
| Accenture | Custom/SAP | Discovery phase |
| EY-Parthenon | Custom portal | Adzuna fallback |
| A.T. Kearney | Workday | Needs slug verification |
| Oliver Wyman | Workday | Needs slug verification |

### Fetchers Available

- **Workday** — Most common for consulting firms
- **Greenhouse** — Public API, ready to integrate new companies
- **Lever** — Public API, ready to integrate new companies
- **Adzuna** — Aggregator fallback for custom portals

---

## Configuration

Edit `config.py` to:
1. Update Workday slugs after running `discover.py`
2. Add new companies
3. Configure custom ATS platforms

Example Workday URL structure:
```
https://bcg.wd1.myworkdayjobs.com/en-US/jobs
                 ^^^-- slug goes here
```

---

## Roadmap

- [ ] **Phase 1** ✓ Job discovery (current)
- [ ] **Phase 2** SQLite deduplication & parsing
- [ ] **Phase 3** Salary normalization & analysis
- [ ] **Phase 4** Hiring velocity trends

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
