"""Greenhouse jobs fetcher."""

import requests
from datetime import datetime
from typing import List, Dict, Any


class GreenhouseFetcher:
    """Fetch jobs from Greenhouse job boards."""

    API_URL = "https://api.greenhouse.io/v1/boards/{board_token}/jobs"
    PUBLIC_URL = "https://{company}.greenhouse.io"

    def __init__(self, board_token: str, company_name: str):
        self.board_token = board_token
        self.company_name = company_name
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        })

    def fetch_jobs(self, department: str = None) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Greenhouse board.

        Args:
            department: Filter by department (optional)

        Returns:
            List of job postings with metadata
        """
        jobs = []
        try:
            url = self.API_URL.format(board_token=self.board_token)
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            jobs = self._parse_response(data, department)

            return jobs

        except Exception as e:
            print(f"Error fetching from Greenhouse ({self.company_name}): {e}")
            return []

    def _parse_response(self, data: Dict, department: str = None) -> List[Dict[str, Any]]:
        """Parse Greenhouse API response."""
        jobs = []

        for job in data.get("jobs", []):
            if department and job.get("department", {}).get("name") != department:
                continue

            job_data = {
                "company": self.company_name,
                "ats": "greenhouse",
                "job_id": job.get("id"),
                "title": job.get("title"),
                "location": self._format_location(job.get("location")),
                "url": job.get("absolute_url"),
                "posted_date": job.get("created_at"),
                "department": job.get("department", {}).get("name"),
            }
            jobs.append(job_data)

        return jobs

    def _format_location(self, location: Dict) -> str:
        """Format location from Greenhouse response."""
        if not location:
            return "Remote"

        parts = [location.get("name"), location.get("country_name")]
        return ", ".join(p for p in parts if p)

    def test_connection(self) -> bool:
        """Test if the Greenhouse board is accessible."""
        try:
            url = self.API_URL.format(board_token=self.board_token)
            response = self.session.head(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed for {self.company_name}: {e}")
            return False
