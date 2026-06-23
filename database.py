"""
SQLite database for job storage, deduplication, and application tracking.
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path


class JobDatabase:
    """Manage job storage, deduplication, and application tracking."""

    def __init__(self, db_path: str = "jobs.db"):
        self.db_path = db_path
        self.conn = None
        self.init_db()

    def init_db(self):
        """Initialize database schema."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        cursor = self.conn.cursor()

        # Jobs table (all fetched jobs)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                company TEXT NOT NULL,
                title TEXT NOT NULL,
                location TEXT,
                source TEXT,  -- 'ats' or job board name (indeed, glassdoor, ziprecruiter)
                job_board_source TEXT,  -- specific board (indeed, glassdoor, ziprecruiter)
                url TEXT,
                salary_min REAL,
                salary_max REAL,
                salary_currency TEXT,
                description TEXT,
                role_category TEXT,  -- product, strategy, ai, operations, business
                role_confidence REAL,
                posted_date TEXT,
                deadline TEXT,  -- application deadline (parsed from description)
                fetched_at TEXT,  -- when we fetched this job
                UNIQUE(job_id, source)
            )
        """)

        # Applications table (track which jobs user applied to)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT NOT NULL,
                source TEXT NOT NULL,
                applied_at TEXT NOT NULL,  -- when user applied (datetime)
                status TEXT DEFAULT 'applied',  -- applied, rejected, interviewing, offered, withdrawn
                notes TEXT,
                FOREIGN KEY (job_id, source) REFERENCES jobs(job_id, source),
                UNIQUE(job_id, source)
            )
        """)

        # Tags table (for deadline warnings, status, etc.)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT NOT NULL,
                source TEXT NOT NULL,
                tag TEXT NOT NULL,  -- 'deadline_soon', 'deadline_missed', 'new', 'applied', etc.
                value TEXT,  -- optional tag value (e.g., days until deadline)
                created_at TEXT,
                FOREIGN KEY (job_id, source) REFERENCES jobs(job_id, source)
            )
        """)

        # Fetch history (track when we last fetched, avoid unnecessary re-fetches)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fetch_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                source TEXT,  -- 'ats', 'indeed', 'glassdoor', 'ziprecruiter'
                fetched_at TEXT NOT NULL,
                jobs_found INTEGER,
                jobs_new INTEGER,
                jobs_updated INTEGER
            )
        """)

        self.conn.commit()

    def job_exists(self, job_id: str, source: str) -> bool:
        """Check if job already in database."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM jobs WHERE job_id = ? AND source = ?",
            (job_id, source)
        )
        return cursor.fetchone()[0] > 0

    def insert_or_update_job(self, job: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Insert or update a job in the database.

        Returns:
            (is_new: bool, job_id: str)
        """
        cursor = self.conn.cursor()

        job_id = job.get("job_id") or self._generate_job_id(job)
        source = job.get("source", "unknown")
        is_new = not self.job_exists(job_id, source)

        try:
            cursor.execute("""
                INSERT OR REPLACE INTO jobs (
                    job_id, company, title, location, source, job_board_source,
                    url, salary_min, salary_max, salary_currency, description,
                    role_category, role_confidence, posted_date, deadline, fetched_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job_id,
                job.get("company"),
                job.get("title"),
                job.get("location"),
                source,
                job.get("job_board_source"),
                job.get("url"),
                job.get("salary_min"),
                job.get("salary_max"),
                job.get("salary_currency"),
                job.get("description"),
                job.get("role_category"),
                job.get("role_confidence"),
                job.get("posted_date"),
                job.get("deadline"),
                datetime.now().isoformat(),
            ))

            self.conn.commit()

            # Auto-tag deadline warnings
            self._update_deadline_tags(job_id, source, job.get("deadline"))

            return is_new, job_id

        except Exception as e:
            print(f"Error inserting job: {e}")
            return False, job_id

    def _generate_job_id(self, job: Dict) -> str:
        """Generate unique job ID from title + company + location."""
        company = job.get("company", "unknown").lower().replace(" ", "-")
        title = job.get("title", "unknown").lower().replace(" ", "-")[:20]
        location = job.get("location", "unknown").lower().replace(" ", "-")[:10]
        posted = job.get("posted_date", "unknown")[:10] if job.get("posted_date") else "unknown"

        return f"{company}-{title}-{location}-{posted}"

    def _update_deadline_tags(self, job_id: str, source: str, deadline: Optional[str]):
        """Add deadline warning tags if applicable."""
        if not deadline:
            return

        try:
            deadline_date = self._parse_deadline(deadline)
            if not deadline_date:
                return

            days_until = (deadline_date - datetime.now()).days

            # Remove old deadline tags
            cursor = self.conn.cursor()
            cursor.execute(
                "DELETE FROM job_tags WHERE job_id = ? AND source = ? AND tag LIKE 'deadline_%'",
                (job_id, source)
            )

            if days_until < 0:
                # Deadline has passed
                tag = "deadline_missed"
                value = str(abs(days_until))
            elif days_until < 3:
                # Deadline in less than 3 days
                tag = "deadline_urgent"
                value = str(days_until)
            elif days_until < 7:
                # Deadline in less than 7 days
                tag = "deadline_soon"
                value = str(days_until)
            else:
                # Deadline is far away
                tag = "deadline_ok"
                value = str(days_until)

            cursor.execute("""
                INSERT INTO job_tags (job_id, source, tag, value, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (job_id, source, tag, value, datetime.now().isoformat()))

            self.conn.commit()

        except Exception as e:
            print(f"Error updating deadline tags: {e}")

    def _parse_deadline(self, deadline_str: str) -> Optional[datetime]:
        """Parse deadline string to datetime."""
        if not deadline_str:
            return None

        # Try common date formats
        formats = [
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%m/%d/%Y",
            "%m-%d-%Y",
            "%B %d, %Y",
            "%b %d, %Y",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(deadline_str, fmt)
            except ValueError:
                continue

        return None

    def mark_as_applied(self, job_id: str, source: str, notes: str = None) -> bool:
        """Mark a job as applied."""
        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO applications (job_id, source, applied_at, status, notes)
                VALUES (?, ?, ?, 'applied', ?)
            """, (job_id, source, datetime.now().isoformat(), notes))

            # Add 'applied' tag
            cursor.execute("""
                INSERT OR IGNORE INTO job_tags (job_id, source, tag, created_at)
                VALUES (?, ?, 'applied', ?)
            """, (job_id, source, datetime.now().isoformat()))

            self.conn.commit()
            return True

        except Exception as e:
            print(f"Error marking job as applied: {e}")
            return False

    def get_job(self, job_id: str, source: str) -> Optional[Dict[str, Any]]:
        """Retrieve a single job."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM jobs WHERE job_id = ? AND source = ?",
            (job_id, source)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_jobs_by_status(self, status: str = None) -> List[Dict[str, Any]]:
        """
        Get jobs filtered by status.

        Status: 'new' (not applied), 'applied', 'interviewed', 'offered', 'rejected'
        """
        cursor = self.conn.cursor()

        if status == "new":
            # Jobs not in applications table
            cursor.execute("""
                SELECT j.*,
                       (SELECT GROUP_CONCAT(tag) FROM job_tags WHERE job_id=j.job_id AND source=j.source) as tags
                FROM jobs j
                WHERE (j.job_id, j.source) NOT IN (SELECT job_id, source FROM applications)
                ORDER BY j.fetched_at DESC
            """)
        elif status:
            cursor.execute("""
                SELECT j.*, a.status, a.applied_at, a.notes,
                       (SELECT GROUP_CONCAT(tag) FROM job_tags WHERE job_id=j.job_id AND source=j.source) as tags
                FROM jobs j
                LEFT JOIN applications a ON j.job_id = a.job_id AND j.source = a.source
                WHERE a.status = ?
                ORDER BY a.applied_at DESC
            """, (status,))
        else:
            # All jobs with application status
            cursor.execute("""
                SELECT j.*, a.status, a.applied_at, a.notes,
                       (SELECT GROUP_CONCAT(tag) FROM job_tags WHERE job_id=j.job_id AND source=j.source) as tags
                FROM jobs j
                LEFT JOIN applications a ON j.job_id = a.job_id AND j.source = a.source
                ORDER BY j.fetched_at DESC
            """)

        return [dict(row) for row in cursor.fetchall()]

    def get_jobs_by_role(self, role: str) -> List[Dict[str, Any]]:
        """Get all jobs in a specific role category."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT j.*, a.status, a.applied_at,
                   (SELECT GROUP_CONCAT(tag) FROM job_tags WHERE job_id=j.job_id AND source=j.source) as tags
            FROM jobs j
            LEFT JOIN applications a ON j.job_id = a.job_id AND j.source = a.source
            WHERE j.role_category = ?
            ORDER BY j.fetched_at DESC
        """, (role,))

        return [dict(row) for row in cursor.fetchall()]

    def get_deadline_warnings(self) -> List[Dict[str, Any]]:
        """Get jobs with deadline warnings (urgent or missed)."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT j.*, gt.tag, gt.value,
                   (SELECT status FROM applications WHERE job_id=j.job_id AND source=j.source LIMIT 1) as app_status
            FROM jobs j
            JOIN job_tags gt ON j.job_id = gt.job_id AND j.source = gt.source
            WHERE gt.tag IN ('deadline_missed', 'deadline_urgent')
            ORDER BY gt.value ASC
        """)

        return [dict(row) for row in cursor.fetchall()]

    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        cursor = self.conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM jobs")
        total_jobs = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(DISTINCT company) FROM jobs")
        total_companies = cursor.fetchone()[0]

        cursor.execute("""
            SELECT role_category, COUNT(*) as count
            FROM jobs
            GROUP BY role_category
            ORDER BY count DESC
        """)
        by_role = {row[0]: row[1] for row in cursor.fetchall()}

        cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'applied'")
        applied_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*) FROM job_tags
            WHERE tag IN ('deadline_missed', 'deadline_urgent')
        """)
        deadline_warnings = cursor.fetchone()[0]

        return {
            "total_jobs": total_jobs,
            "total_companies": total_companies,
            "by_role": by_role,
            "applied": applied_count,
            "deadline_warnings": deadline_warnings,
        }

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
