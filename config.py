"""
Company configurations for job scraping.
Expanded to include European tech/consulting and role filtering.
"""

# ============================================================================
# COMPANIES - Organized by type and geography
# ============================================================================

COMPANIES = {
    # =========== EUROPEAN TECH & CONSULTING (Priority 1) ===========

    # German Tech Giants
    "sap": {
        "name": "SAP",
        "type": "tech",
        "region": "europe",
        "country": "Germany",
        "ats": "greenhouse",
        "greenhouse_token": "sap",  # TBD - discover via careers page
        "fetcher": "greenhouse",
    },

    "siemens": {
        "name": "Siemens",
        "type": "tech",
        "region": "europe",
        "country": "Germany",
        "ats": "custom",
        "url": "https://jobs.siemens.com/en",
        "has_grad_program": True,
        "fetcher": "adzuna",
    },

    # Scandinavian Tech
    "spotify": {
        "name": "Spotify",
        "type": "tech",
        "region": "europe",
        "country": "Sweden",
        "ats": "greenhouse",
        "greenhouse_token": "spotify",  # TBD
        "fetcher": "greenhouse",
    },

    "zalando": {
        "name": "Zalando",
        "type": "tech",
        "region": "europe",
        "country": "Germany",
        "ats": "custom",
        "url": "https://jobs.zalando.com",
        "fetcher": "adzuna",
    },

    # European Consulting
    "mckinsey_eu": {
        "name": "McKinsey & Company (Europe)",
        "type": "consulting",
        "region": "europe",
        "country": "Multiple",
        "ats": "custom",
        "url": "https://www.mckinsey.com/en/careers",
        "fetcher": "adzuna",
    },

    "bain_eu": {
        "name": "Bain & Company (Europe)",
        "type": "consulting",
        "region": "europe",
        "country": "Multiple",
        "ats": "workday",
        "workday_slug": "bain-europe",
        "fetcher": "workday",
    },

    # =========== NORTH AMERICAN CONSULTING (Original set) ===========

    "mckinsey": {
        "name": "McKinsey & Company (USA)",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "custom",
        "url": "https://www.mckinsey.com/careers",
        "fetcher": "adzuna",
    },

    "bcg": {
        "name": "Boston Consulting Group",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "workday",
        "workday_slug": "bcg",
        "fetcher": "workday",
    },

    "bain": {
        "name": "Bain & Company",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "workday",
        "workday_slug": "bain",
        "fetcher": "workday",
    },

    "deloitte": {
        "name": "Deloitte",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "workday",
        "workday_slug": "deloitte",
        "fetcher": "workday",
    },

    "accenture": {
        "name": "Accenture",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "custom",
        "url": "https://www.accenture.com/us-en/careers",
        "fetcher": "adzuna",
    },

    "ey": {
        "name": "EY (Ernst & Young)",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "custom",
        "url": "https://careers.ey.com",
        "fetcher": "adzuna",
    },

    "kearney": {
        "name": "A.T. Kearney",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "workday",
        "workday_slug": "atkearney",
        "fetcher": "workday",
    },

    "oliver_wyman": {
        "name": "Oliver Wyman",
        "type": "consulting",
        "region": "north_america",
        "country": "USA",
        "ats": "workday",
        "workday_slug": "oliver-wyman",
        "fetcher": "workday",
    },
}

# ============================================================================
# ROLE CLASSIFICATION & FILTERING
# ============================================================================

# Roles to include (fetch and analyze)
INCLUDE_ROLE_CATEGORIES = {
    "product": {
        "keywords": ["product manager", "pm ", " pm ", "product lead", "associate product manager", "apm"],
        "exclude": ["product marketing", "product operations"],
    },
    "strategy": {
        "keywords": ["strategy", "strategist", "consultant", "advisor", "associate consultant"],
        "exclude": ["strategy engineer"],  # Engineering-adjacent
    },
    "ai": {
        "keywords": ["ai ", "artificial intelligence", "ml ", "machine learning", "ai product", "ai strategy", "data science", "nlp", "llm"],
        "exclude": ["ai engineer", "ml engineer", "data engineer"],  # Engineering-focused
    },
    "operations": {
        "keywords": ["operations", "ops", "program manager", "project manager"],
        "exclude": ["devops", "operations engineer"],
    },
    "business": {
        "keywords": ["business analyst", "analyst", "business manager"],
        "exclude": ["security analyst", "systems analyst"],
    },
}

# Roles to EXCLUDE (heavy engineering)
EXCLUDE_ROLE_KEYWORDS = [
    "backend", "frontend", "full stack", "senior engineer", "engineer",
    "developer", "devops", "infrastructure", "sre", "architect",
    "software engineer", "systems engineer", "data engineer",
    "ml engineer", "ai engineer",
]

# ============================================================================
# GRADUATE & MBA PROGRAMS
# ============================================================================

# Dedicated graduate program tracking
GRAD_PROGRAM_SEARCH = {
    "names": [
        "graduate program", "grad program", "graduate scheme",
        "associate program", "management associate", "campus hiring",
        "early talent", "entry level", "mba program", "mba hire",
        "leadership program", "leadership development",
    ],
    "companies_with_known_programs": {
        "siemens": "Siemens Graduate Program",
        "sap": "SAP Young Professional Program",
        "deloitte": "Deloitte Discover Internship",
        "bcg": "BCG Early Careers",
        "bain": "Bain Experienced Associate",
        "mckinsey": "McKinsey Associate Program",
    },
}

# ============================================================================
# JOB BOARD SEARCH
# ============================================================================

# Which job boards to search (Indeed, Glassdoor, ZipRecruiter via Adzuna)
ENABLED_JOB_BOARDS = [
    "indeed",
    "glassdoor",
    "ziprecruiter",
]

# Role-specific search filters for job boards (optional)
JOB_BOARD_ROLE_FILTERS = {
    "product": "product manager",
    "strategy": "strategy consultant",
    "ai": "ai product machine learning",
    "operations": "operations program manager",
    "business": "business analyst",
}

# ============================================================================
# FETCHER CONFIGURATION
# ============================================================================

# Workday board slug variations to test
WORKDAY_SLUG_VARIANTS = [
    "{company}",
    "{company}-careers",
    "careers-{company}",
]

# API Keys (set via environment variables)
ADZUNA_APP_ID = None  # Set from env var
ADZUNA_APP_KEY = None  # Set from env var

# ============================================================================
# OUTPUT & STORAGE
# ============================================================================

OUTPUT_DIR = "output"
DB_PATH = "jobs.db"

# Priority order for displaying results
ROLE_PRIORITY = [
    "product",
    "strategy",
    "ai",
    "operations",
    "business",
    "other",
]
