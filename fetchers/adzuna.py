"""Adzuna jobs fetcher (aggregator)."""

import requests
import os
from datetime import datetime
from typing import List, Dict, Any


class AdzunaFetcher:
    """Fetch jobs from Adzuna job aggregator API."""

    BASE_URL = "https://api.adzuna.com/v1/api/jobs"
    SUPPORTED_COUNTRIES = ["us", "gb", "ca", "au", "de", "fr"]

    def __init__(self, company_name: str, country: str = "us"):
        self.company_name = company_name
        self.country = country
        self.app_id = os.getenv("ADZUNA_APP_ID", "")
        self.app_key = os.getenv("ADZUNA_APP_KEY", "")
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        })

    def fetch_jobs(self, max_results: int = 100) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Adzuna.

        Args:
            max_results: Maximum number of results to return

        Returns:
            List of job postings with metadata
        """
        if not self.app_id or not self.app_key:
            print("⚠️  Adzuna API credentials not set. Set ADZUNA_APP_ID and ADZUNA_APP_KEY.")
            return []

        jobs = []
        try:
            url = f"{self.BASE_URL}/{self.country}/search/1"
            params = {
                "app_id": self.app_id,
                "app_key": self.app_key,
                "keywords": self.company_name,
                "results_per_page": min(max_results, 50),
                "full_time": 1,
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            jobs = self._parse_response(data)

            return jobs

        except Exception as e:
            print(f"Error fetching from Adzuna ({self.company_name}): {e}")
            return []

    def _parse_response(self, data: Dict) -> List[Dict[str, Any]]:
        """Parse Adzuna API response."""
        jobs = []

        for job in data.get("results", []):
            job_data = {
                "company": self.company_name,
                "ats": "adzuna",
                "job_id": job.get("id"),
                "title": job.get("title"),
                "location": job.get("location", {}).get("display_name", "Unknown"),
                "url": job.get("redirect_url"),
                "posted_date": job.get("created"),
                "salary_min": job.get("salary_min"),
                "salary_max": job.get("salary_max"),
                "salary_currency": job.get("salary_currency"),
                "description": job.get("description"),
            }
            jobs.append(job_data)

        return jobs
