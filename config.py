"""
Company configurations for job scraping.
Updated with actual ATS platforms discovered.
"""

COMPANIES = {
    # McKinsey & Company - Custom portal
    "mckinsey": {
        "name": "McKinsey & Company",
        "ats": "custom",
        "url": "https://www.mckinsey.com/careers",
        "fetcher": "custom",
    },

    # Workday-based platforms
    "bcg": {
        "name": "Boston Consulting Group",
        "ats": "workday",
        "workday_slug": "bcg",  # TBD - test with discover.py
        "fetcher": "workday",
    },

    "bain": {
        "name": "Bain & Company",
        "ats": "workday",
        "workday_slug": "bain",  # TBD - test with discover.py
        "fetcher": "workday",
    },

    "deloitte": {
        "name": "Deloitte",
        "ats": "workday",
        "workday_slug": "deloitte",  # TBD - test with discover.py
        "fetcher": "workday",
    },

    "accenture": {
        "name": "Accenture",
        "ats": "custom",  # Custom/SAP-based
        "url": "https://www.accenture.com/us-en/careers",
        "fetcher": "custom",
    },

    "ey": {
        "name": "EY (Ernst & Young)",
        "ats": "custom",
        "url": "https://careers.ey.com",
        "fetcher": "adzuna",  # Use Adzuna as fallback
    },

    "kearney": {
        "name": "A.T. Kearney",
        "ats": "workday",
        "workday_slug": "atkearney",  # TBD - test with discover.py
        "fetcher": "workday",
    },

    "oliver_wyman": {
        "name": "Oliver Wyman",
        "ats": "workday",
        "workday_slug": "oliver-wyman",  # Parent is MMC, uses Workday
        "fetcher": "workday",
    },
}

# Workday board slug variations to test
WORKDAY_SLUG_VARIANTS = [
    "{company}",
    "{company}-careers",
    "careers-{company}",
]

# API Keys (set via environment variables)
ADZUNA_APP_ID = None  # Set from env var
ADZUNA_APP_KEY = None  # Set from env var

# Output settings
OUTPUT_DIR = "output"
DB_PATH = "jobs.db"
