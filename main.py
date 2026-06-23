"""
ArgusJobs - Competitive hiring analysis system

Phase 1: Fetch job postings from all configured companies across their ATS platforms.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from config import COMPANIES
from fetchers import WorkdayFetcher, AdzunaFetcher, GreenhouseFetcher, LeverFetcher


def get_fetcher(company_key: str, company_config: dict):
    """Get appropriate fetcher for company based on ATS type."""
    ats_type = company_config.get("ats")

    if ats_type == "workday":
        slug = company_config.get("workday_slug")
        if not slug:
            print(f"⚠️  No workday_slug for {company_config['name']}. Update config.py.")
            return None
        return WorkdayFetcher(slug, company_config["name"])

    elif ats_type == "greenhouse":
        token = company_config.get("greenhouse_token")
        if not token:
            return None
        return GreenhouseFetcher(token, company_config["name"])

    elif ats_type == "lever":
        company_id = company_config.get("lever_company_id")
        if not company_id:
            return None
        return LeverFetcher(company_id, company_config["name"])

    elif ats_type == "custom":
        return AdzunaFetcher(company_config["name"])

    return None


def fetch_all_jobs():
    """Fetch jobs from all configured companies."""
    all_jobs = []
    results_summary = {}

    print("\n" + "=" * 80)
    print("FETCHING JOBS FROM ALL CONFIGURED COMPANIES")
    print("=" * 80)

    for company_key, company_config in COMPANIES.items():
        company_name = company_config["name"]
        ats_type = company_config.get("ats")

        print(f"\n🔍 {company_name} ({ats_type})")
        print("-" * 60)

        fetcher = get_fetcher(company_key, company_config)
        if not fetcher:
            print(f"⚠️  No fetcher configured for {company_name}")
            results_summary[company_name] = {"status": "skipped", "count": 0}
            continue

        try:
            jobs = fetcher.fetch_jobs()
            all_jobs.extend(jobs)
            print(f"✓ Fetched {len(jobs)} jobs")
            results_summary[company_name] = {"status": "success", "count": len(jobs)}

        except Exception as e:
            print(f"✗ Error: {e}")
            results_summary[company_name] = {"status": "error", "count": 0}

    return all_jobs, results_summary


def save_results(jobs: list, results_summary: dict):
    """Save fetched jobs to output directory."""
    os.makedirs("output", exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Save raw jobs as JSON
    jobs_file = f"output/jobs_{timestamp}.json"
    with open(jobs_file, "w") as f:
        json.dump(jobs, f, indent=2, default=str)
    print(f"\n✓ Jobs saved to {jobs_file}")

    # Save summary report
    summary_file = f"output/summary_{timestamp}.json"
    with open(summary_file, "w") as f:
        json.dump(results_summary, f, indent=2)
    print(f"✓ Summary saved to {summary_file}")

    return jobs_file


def print_summary(all_jobs: list, results_summary: dict):
    """Print human-readable summary."""
    print("\n" + "=" * 80)
    print("FETCH SUMMARY")
    print("=" * 80)

    for company_name, result in results_summary.items():
        status = result["status"]
        count = result["count"]
        symbol = "✓" if status == "success" else "⚠️ " if status == "skipped" else "✗"
        print(f"{symbol} {company_name:30} {count:3} jobs ({status})")

    print("-" * 80)
    total_jobs = sum(r["count"] for r in results_summary.values())
    print(f"{'TOTAL':30} {total_jobs:3} jobs")

    if total_jobs > 0:
        print(f"\n📊 Job breakdown by company:")
        by_company = {}
        for job in all_jobs:
            company = job.get("company", "Unknown")
            by_company[company] = by_company.get(company, 0) + 1

        for company, count in sorted(by_company.items(), key=lambda x: x[1], reverse=True):
            print(f"   {company:30} {count:3} jobs")


def main():
    print("\n🚀 ArgusJobs - Phase 1: Job Discovery")
    print("=" * 80)

    # Check for required configuration
    workday_companies = [c for c in COMPANIES.values() if c.get("ats") == "workday"]
    unconfigured = [
        c for c in workday_companies
        if not c.get("workday_slug") or c["workday_slug"] == c.get("name", "").lower()
    ]

    if unconfigured:
        print("\n⚠️  WARNING: Some Workday companies are not yet configured")
        print("\nRun: python discover.py")
        print("\nThen update config.py with the correct workday_slug values.\n")

    # Fetch jobs
    all_jobs, results_summary = fetch_all_jobs()

    # Print results
    print_summary(all_jobs, results_summary)

    # Save to files
    if all_jobs:
        save_results(all_jobs, results_summary)

    print("\n" + "=" * 80)
    print("NEXT STEPS")
    print("=" * 80)
    print("""
Phase 2 (coming soon):
  ✓ SQLite database for job deduplication
  ✓ Parse job descriptions for key requirements
  ✓ Salary range extraction and normalization
  ✓ Hiring velocity analysis (jobs posted per week)

To continue:
  1. Verify all companies are configured in config.py
  2. Run `python main.py` to fetch and save jobs
  3. Review output/jobs_*.json for raw data
    """)


if __name__ == "__main__":
    main()
