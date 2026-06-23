"""Lever jobs fetcher."""

import requests
from datetime import datetime
from typing import List, Dict, Any


class LeverFetcher:
    """Fetch jobs from Lever job boards."""

    API_URL = "https://api.lever.co/v0/postings/companies/{company_id}"
    PUBLIC_URL = "https://{company}.lever.co"

    def __init__(self, company_id: str, company_name: str):
        self.company_id = company_id
        self.company_name = company_name
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        })

    def fetch_jobs(self, department: str = None) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Lever board.

        Args:
            department: Filter by department (optional)

        Returns:
            List of job postings with metadata
        """
        jobs = []
        try:
            url = self.API_URL.format(company_id=self.company_id)
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            jobs = self._parse_response(data, department)

            return jobs

        except Exception as e:
            print(f"Error fetching from Lever ({self.company_name}): {e}")
            return []

    def _parse_response(self, data: Dict, department: str = None) -> List[Dict[str, Any]]:
        """Parse Lever API response."""
        jobs = []

        for job in data:
            if department and job.get("department") != department:
                continue

            # Lever includes multiple postings per role
            for posting in job.get("postings", []):
                job_data = {
                    "company": self.company_name,
                    "ats": "lever",
                    "job_id": job.get("id"),
                    "posting_id": posting.get("id"),
                    "title": job.get("text"),
                    "location": posting.get("location", "Remote"),
                    "url": posting.get("url"),
                    "posted_date": posting.get("createdAt"),
                    "department": job.get("department"),
                }
                jobs.append(job_data)

        return jobs

    def test_connection(self) -> bool:
        """Test if the Lever board is accessible."""
        try:
            url = self.API_URL.format(company_id=self.company_id)
            response = self.session.head(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed for {self.company_name}: {e}")
            return False
