"""
ArgusJobs - Competitive hiring analysis system

Phase 1: Fetch job postings from all configured companies across their ATS platforms.
Expanded: Role classification, graduate program registry, European tech focus.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from config import COMPANIES, ROLE_PRIORITY, ENABLED_JOB_BOARDS, JOB_BOARD_ROLE_FILTERS
from fetchers import WorkdayFetcher, AdzunaFetcher, GreenhouseFetcher, LeverFetcher, JobBoardAggregator
from role_classifier import RoleClassifier
from grad_program_finder import GradProgramFinder
from database import JobDatabase
from deadline_parser import DeadlineParser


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


def fetch_from_job_boards(company_name: str, classifier: RoleClassifier) -> tuple:
    """
    Search major job boards (Indeed, Glassdoor, ZipRecruiter) for company jobs.

    Returns:
        (classified_jobs, total_jobs_found)
    """
    aggregator = JobBoardAggregator()
    all_board_jobs = []

    for board in ENABLED_JOB_BOARDS:
        try:
            jobs = aggregator.fetch_from_board(company_name, board)
            all_board_jobs.extend(jobs)
        except Exception as e:
            pass  # Silently skip if board fetch fails

    # Classify jobs from boards
    classified_jobs = []
    for job in all_board_jobs:
        tagged_job = classifier.tag_job(job)
        if classifier.should_include_job(tagged_job):
            classified_jobs.append(tagged_job)

    return classified_jobs, len(all_board_jobs)


def fetch_all_jobs(db: JobDatabase = None):
    """Fetch jobs from all configured companies and classify by role."""
    all_jobs = []
    results_summary = {}
    classifier = RoleClassifier()

    if not db:
        db = JobDatabase()

    print("\n" + "=" * 80)
    print("FETCHING & CLASSIFYING JOBS FROM ALL COMPANIES")
    print("=" * 80)
    print(f"Database: {db.db_path}")
    print("-" * 80)

    # Organize by region (European first, then North American)
    by_region = {}
    for company_key, company_config in COMPANIES.items():
        region = company_config.get("region", "other")
        if region not in by_region:
            by_region[region] = []
        by_region[region].append((company_key, company_config))

    region_order = ["europe", "north_america", "other"]

    for region in region_order:
        if region not in by_region:
            continue

        print(f"\n🌍 {region.upper().replace('_', ' ')}")
        print("-" * 80)

        for company_key, company_config in by_region[region]:
            company_name = company_config["name"]
            ats_type = company_config.get("ats")

            print(f"  🔍 {company_name:40} ({ats_type})")

            fetcher = get_fetcher(company_key, company_config)
            if not fetcher:
                print(f"     ⚠️  No fetcher configured")
                results_summary[company_name] = {
                    "status": "skipped",
                    "count": 0,
                    "region": region,
                }
                continue

            try:
                # Fetch from company ATS
                ats_jobs = fetcher.fetch_jobs()
                classified_ats = []
                ats_new_count = 0

                for job in ats_jobs:
                    # Parse deadline from description
                    job["deadline"] = DeadlineParser.extract_deadline(
                        job.get("title", ""),
                        job.get("description", "")
                    )

                    tagged_job = classifier.tag_job(job)
                    if classifier.should_include_job(tagged_job):
                        classified_ats.append(tagged_job)

                        # Store in database
                        is_new, job_id = db.insert_or_update_job(tagged_job)
                        if is_new:
                            ats_new_count += 1

                # Fetch from job boards (Indeed, Glassdoor, ZipRecruiter)
                classified_boards, total_board_jobs = fetch_from_job_boards(company_name, classifier)
                board_new_count = 0

                for job in classified_boards:
                    # Parse deadline
                    job["deadline"] = DeadlineParser.extract_deadline(
                        job.get("title", ""),
                        job.get("description", "")
                    )

                    is_new, job_id = db.insert_or_update_job(job)
                    if is_new:
                        board_new_count += 1

                # Combine all jobs
                classified_jobs = classified_ats + classified_boards
                all_jobs.extend(classified_jobs)

                print(f"     ✓ ATS: {len(ats_jobs)} ({len(classified_ats)} roles, {ats_new_count} new)")
                print(f"     ✓ Boards: {total_board_jobs} ({len(classified_boards)} roles, {board_new_count} new)")
                results_summary[company_name] = {
                    "status": "success",
                    "ats_jobs": len(ats_jobs),
                    "ats_classified": len(classified_ats),
                    "ats_new": ats_new_count,
                    "board_jobs": total_board_jobs,
                    "board_classified": len(classified_boards),
                    "board_new": board_new_count,
                    "total_classified": len(classified_jobs),
                    "region": region,
                }

            except Exception as e:
                print(f"     ✗ Error: {e}")
                results_summary[company_name] = {"status": "error", "count": 0, "region": region}

    return all_jobs, results_summary


def save_results(jobs: list, results_summary: dict, grad_programs: list = None):
    """Save fetched jobs and graduate programs to output directory."""
    os.makedirs("output", exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Save classified jobs as JSON (organized by role, then by source)
    jobs_by_role = {}
    for job in jobs:
        role = job.get("role_category", "other")
        if role not in jobs_by_role:
            jobs_by_role[role] = {
                "ats": [],
                "job_boards": [],
            }

        # Separate by source
        if job.get("job_board_source"):
            jobs_by_role[role]["job_boards"].append(job)
        else:
            jobs_by_role[role]["ats"].append(job)

    jobs_file = f"output/jobs_{timestamp}.json"
    with open(jobs_file, "w") as f:
        json.dump(jobs_by_role, f, indent=2, default=str)
    print(f"\n✓ Classified jobs saved to {jobs_file}")
    print(f"   Structure: jobs_by_role[role_category][source (ats/job_boards)]")

    # Save graduate programs
    if grad_programs:
        grad_file = f"output/grad_programs_{timestamp}.json"
        with open(grad_file, "w") as f:
            json.dump(grad_programs, f, indent=2, default=str)
        print(f"✓ Graduate programs saved to {grad_file}")

    # Save fetch summary
    summary_file = f"output/summary_{timestamp}.json"
    with open(summary_file, "w") as f:
        json.dump(results_summary, f, indent=2)
    print(f"✓ Fetch summary saved to {summary_file}")

    return jobs_file


def print_summary(all_jobs: list, results_summary: dict):
    """Print human-readable summary organized by role and region."""
    print("\n" + "=" * 80)
    print("FETCH & CLASSIFICATION SUMMARY")
    print("=" * 80)

    # Summary by region (ATS + Job Boards)
    by_region = {}
    for company_name, result in results_summary.items():
        region = result.get("region", "other")
        if region not in by_region:
            by_region[region] = {"companies": 0, "ats_jobs": 0, "board_jobs": 0, "classified": 0}

        by_region[region]["companies"] += 1
        if result["status"] == "success":
            by_region[region]["ats_jobs"] += result.get("ats_jobs", 0)
            by_region[region]["board_jobs"] += result.get("board_jobs", 0)
            by_region[region]["classified"] += result.get("total_classified", 0)

    for region in ["europe", "north_america", "other"]:
        if region in by_region:
            data = by_region[region]
            print(f"\n{region.upper().replace('_', ' ')}: {data['companies']} companies")
            print(f"  ATS: {data['ats_jobs']} jobs | Job Boards: {data['board_jobs']} jobs | Qualified: {data['classified']} roles")

    # Breakdown by role (priority order)
    print("\n" + "=" * 80)
    print("📊 JOBS BY ROLE CATEGORY (Priority Order)")
    print("=" * 80)

    by_role = {}
    for job in all_jobs:
        role = job.get("role_category", "other")
        if role not in by_role:
            by_role[role] = []
        by_role[role].append(job)

    total_classified = 0
    for role in ROLE_PRIORITY:
        if role in by_role:
            count = len(by_role[role])
            total_classified += count
            print(f"  {role.upper():20} {count:3} jobs")

    print("-" * 80)
    print(f"  {'TOTAL':20} {total_classified:3} jobs")

    # Breakdown by company
    if total_classified > 0:
        print("\n📍 JOBS BY COMPANY (Top Contributors)")
        print("-" * 80)
        by_company = {}
        for job in all_jobs:
            company = job.get("company", "Unknown")
            by_company[company] = by_company.get(company, 0) + 1

        for company, count in sorted(by_company.items(), key=lambda x: x[1], reverse=True)[:15]:
            print(f"   {company:40} {count:3} jobs")


def main():
    print("\n🚀 ArgusJobs - Competitive Hiring Analysis")
    print("=" * 80)
    print("Phase 1: Fetch & Classify | Database Storage | Deadline Tracking")
    print("=" * 80)

    # Initialize database
    db = JobDatabase()

    # Check for required configuration
    workday_companies = [c for c in COMPANIES.values() if c.get("ats") == "workday"]
    unconfigured = [
        c for c in workday_companies
        if not c.get("workday_slug") or c["workday_slug"] == c.get("name", "").lower()
    ]

    if unconfigured:
        print("\n⚠️  WARNING: Some Workday companies not configured")
        print("\nRun: python discover.py")
        print("Then update config.py with correct workday_slug values.\n")

    # Fetch and classify jobs
    print("\n[1/3] FETCHING & CLASSIFYING JOBS (Storing in database)")
    all_jobs, results_summary = fetch_all_jobs(db)

    # Find graduate programs
    print("\n[2/3] SEARCHING FOR GRADUATE & MBA PROGRAMS")
    print("-" * 80)
    grad_finder = GradProgramFinder()
    grad_programs = grad_finder.find_programs()
    grad_registry = grad_finder.format_registry(grad_programs)

    # Print results
    print("\n[3/3] GENERATING SUMMARY")
    print_summary(all_jobs, results_summary)
    print(grad_registry)

    # Show deadline warnings
    deadline_warnings = db.get_deadline_warnings()
    if deadline_warnings:
        print("\n" + "=" * 80)
        print("⏰ DEADLINE WARNINGS")
        print("=" * 80)
        for warning in deadline_warnings[:5]:
            print(f"  • {warning['company']} - {warning['title']}")
            print(f"    {DeadlineParser.format_deadline_tag(warning.get('deadline'))}")

    # Save to files
    if all_jobs or grad_programs:
        save_results(all_jobs, results_summary, grad_programs)

    # Show database stats
    db_stats = db.get_stats()
    print("\n" + "=" * 80)
    print("💾 DATABASE")
    print("=" * 80)
    print(f"Total jobs in database: {db_stats['total_jobs']}")
    print(f"Jobs with deadlines: {db_stats['deadline_warnings']}")
    print(f"Already applied: {db_stats['applied']}")

    # Close database
    db.close()

    print("\n" + "=" * 80)
    print("NEXT STEPS")
    print("=" * 80)
    print(f"""
✅ Fetched & stored {db_stats['total_jobs']} jobs in database

View your jobs:
  python view.py

Features:
  • Track which jobs you've applied to (mark applied)
  • View deadline warnings (urgent, missed, upcoming)
  • Filter by role (product, strategy, ai, etc)
  • See application status for each job

Run:
  python view.py
  > stats              # Show summary stats
  > new                # Show new jobs (not applied)
  > deadlines          # Show deadline warnings
  > role product       # Show all product manager roles
  > applied            # Show jobs you've applied to
    """)

    if unconfigured:
        print("\n⚠️  Still need to configure Workday slugs:")
        print("  python discover.py")


if __name__ == "__main__":
    main()
