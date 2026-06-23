"""
CLI interface to view, filter, and manage jobs in the database.
"""

import sys
from database import JobDatabase
from deadline_parser import DeadlineParser
from typing import Optional


class JobViewer:
    """Interactive CLI for browsing and managing jobs."""

    def __init__(self, db_path: str = "jobs.db"):
        self.db = JobDatabase(db_path)

    def show_stats(self):
        """Show database statistics."""
        stats = self.db.get_stats()

        print("\n" + "=" * 80)
        print("📊 JOB DATABASE STATS")
        print("=" * 80)
        print(f"Total jobs: {stats['total_jobs']}")
        print(f"Total companies: {stats['total_companies']}")
        print(f"Already applied: {stats['applied']}")
        print(f"Deadline warnings: {stats['deadline_warnings']}")

        print("\nJobs by role:")
        for role, count in stats["by_role"].items():
            print(f"  • {role:15} {count:3} jobs")

    def show_new_jobs(self, role: Optional[str] = None, limit: int = 20):
        """Show new jobs (not yet applied to)."""
        print("\n" + "=" * 80)
        print("🆕 NEW JOBS (Not yet applied)")
        print("=" * 80)

        if role:
            jobs = self.db.get_jobs_by_role(role)
            jobs = [j for j in jobs if j.get("status") is None][:limit]
            print(f"Role: {role.upper()} ({len(jobs)} jobs)")
        else:
            jobs = self.db.get_jobs_by_status("new")[:limit]

        self._print_job_list(jobs)

    def show_applied_jobs(self, limit: int = 20):
        """Show jobs you've already applied to."""
        print("\n" + "=" * 80)
        print("✅ APPLIED JOBS")
        print("=" * 80)

        jobs = self.db.get_jobs_by_status("applied")[:limit]
        self._print_job_list(jobs)

    def show_deadline_warnings(self):
        """Show jobs with approaching or missed deadlines."""
        print("\n" + "=" * 80)
        print("⏰ DEADLINE WARNINGS")
        print("=" * 80)

        jobs = self.db.get_deadline_warnings()

        if not jobs:
            print("No deadline warnings! All clear. 🎉")
            return

        for i, job in enumerate(jobs, 1):
            days = job.get("value")
            tag = job.get("tag")

            if tag == "deadline_missed":
                emoji = "❌"
                status = f"MISSED {days}d ago"
            else:
                emoji = "🔴"
                status = f"URGENT: {days}d left"

            print(f"\n{i}. {emoji} {job['company']} - {job['title']}")
            print(f"   Location: {job.get('location', 'Unknown')}")
            print(f"   Deadline: {status}")
            print(f"   URL: {job.get('url', 'N/A')}")

    def show_job_by_role(self, role: str, limit: int = 15):
        """Show all jobs in a specific role."""
        print("\n" + "=" * 80)
        print(f"🎯 {role.upper()} ROLES")
        print("=" * 80)

        jobs = self.db.get_jobs_by_role(role)
        print(f"Total {role} jobs: {len(jobs)}")

        # Group by application status
        not_applied = [j for j in jobs if not j.get("status")]
        applied = [j for j in jobs if j.get("status")]

        print(f"\n📝 Not applied ({len(not_applied)}):")
        self._print_job_list(not_applied[:limit])

        if applied:
            print(f"\n✅ Applied ({len(applied)}):")
            self._print_job_list(applied[:5])

    def show_job_detail(self, job_id: str, source: str):
        """Show detailed information about a job."""
        job = self.db.get_job(job_id, source)

        if not job:
            print(f"Job not found: {job_id}")
            return

        print("\n" + "=" * 80)
        print("📄 JOB DETAILS")
        print("=" * 80)
        print(f"Company: {job.get('company')}")
        print(f"Title: {job.get('title')}")
        print(f"Location: {job.get('location', 'Unknown')}")
        print(f"Role: {job.get('role_category')} (confidence: {job.get('role_confidence')})")
        print(f"Source: {job.get('source')} ({job.get('job_board_source', 'N/A')})")
        print(f"Posted: {job.get('posted_date')}")
        print(f"Fetched: {job.get('fetched_at')}")

        if job.get("salary_min"):
            salary = f"${job.get('salary_min'):,.0f}"
            if job.get("salary_max"):
                salary += f" - ${job.get('salary_max'):,.0f}"
            print(f"Salary: {salary} {job.get('salary_currency', 'USD')}")

        if job.get("deadline"):
            deadline_tag = DeadlineParser.format_deadline_tag(job.get("deadline"))
            print(f"Deadline: {deadline_tag}")

        print(f"\nURL: {job.get('url', 'N/A')}")

        if job.get("description"):
            print(f"\nDescription:\n{job.get('description')[:500]}...")

        if job.get("status"):
            print(f"\nApplication Status: {job.get('status')}")
            print(f"Applied: {job.get('applied_at')}")
            if job.get("notes"):
                print(f"Notes: {job.get('notes')}")

    def mark_applied(self, job_id: str, source: str, notes: str = None):
        """Mark a job as applied."""
        if self.db.mark_as_applied(job_id, source, notes):
            print(f"✅ Marked as applied: {job_id}")
        else:
            print(f"❌ Error marking as applied")

    def _print_job_list(self, jobs):
        """Print a formatted list of jobs."""
        if not jobs:
            print("No jobs found.")
            return

        for i, job in enumerate(jobs, 1):
            # Status indicator
            status_emoji = "📌"
            if job.get("status"):
                status_emoji = "✅"

            # Deadline warning
            deadline_tag = ""
            if job.get("deadline"):
                status_info = DeadlineParser.get_deadline_status(job.get("deadline"))
                if status_info["status"] == "missed":
                    deadline_tag = " ❌ MISSED"
                elif status_info["status"] == "urgent":
                    deadline_tag = " 🔴 URGENT"

            print(f"\n{i}. {status_emoji} {job['company']} - {job['title']}{deadline_tag}")
            print(f"   Location: {job.get('location', 'Unknown')}")
            print(f"   Role: {job.get('role_category')} | Source: {job.get('source')}")
            if job.get("deadline"):
                deadline_str = DeadlineParser.format_deadline_tag(job.get("deadline"))
                print(f"   {deadline_str}")


def main():
    """Interactive CLI."""
    viewer = JobViewer()

    print("\n" + "=" * 80)
    print("ArgusJobs - Job Management System")
    print("=" * 80)
    print("""
Commands:
  stats              - Show database statistics
  new [role]         - Show new jobs (optionally filter by role)
  applied            - Show jobs you've applied to
  deadlines          - Show deadline warnings
  role <name>        - Show all jobs in a role (product, strategy, ai, etc)
  detail <job_id>    - Show detailed job info
  mark <job_id> [notes] - Mark job as applied
  exit/quit          - Exit
    """)

    while True:
        try:
            cmd = input("\n> ").strip().lower()

            if not cmd:
                continue
            elif cmd == "exit" or cmd == "quit":
                break
            elif cmd == "stats":
                viewer.show_stats()
            elif cmd.startswith("new"):
                parts = cmd.split()
                role = parts[1] if len(parts) > 1 else None
                viewer.show_new_jobs(role=role)
            elif cmd == "applied":
                viewer.show_applied_jobs()
            elif cmd == "deadlines":
                viewer.show_deadline_warnings()
            elif cmd.startswith("role"):
                role = cmd.split(maxsplit=1)[1] if len(cmd.split()) > 1 else "product"
                viewer.show_job_by_role(role)
            elif cmd.startswith("detail"):
                parts = cmd.split()
                if len(parts) > 1:
                    job_id = parts[1]
                    source = parts[2] if len(parts) > 2 else "ats"
                    viewer.show_job_detail(job_id, source)
            elif cmd.startswith("mark"):
                parts = cmd.split(maxsplit=2)
                if len(parts) > 1:
                    job_id = parts[1]
                    notes = parts[2] if len(parts) > 2 else None
                    viewer.mark_applied(job_id, "ats", notes)
            else:
                print("Unknown command. Try: stats, new, applied, deadlines, role, detail, mark")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

    print("\nGoodbye!")
    viewer.db.close()


if __name__ == "__main__":
    main()
