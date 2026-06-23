"""Workday jobs fetcher."""

import requests
from datetime import datetime
from typing import List, Dict, Any


class WorkdayFetcher:
    """Fetch jobs from Workday career boards."""

    BASE_URL = "https://{company}.wd1.myworkdayjobs.com/en-US/jobs"
    API_URL = "https://{company}.wd1.myworkdayjobs.com/wday/cxs/{company}/job"

    def __init__(self, company_slug: str, company_name: str):
        self.company_slug = company_slug
        self.company_name = company_name
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        })

    def fetch_jobs(self, location: str = None, keyword: str = None) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Workday board.

        Args:
            location: Filter by location (optional)
            keyword: Filter by keyword (optional)

        Returns:
            List of job postings with metadata
        """
        jobs = []
        try:
            url = self.BASE_URL.format(company=self.company_slug)
            params = {
                "locations": location,
                "keywords": keyword,
            }
            params = {k: v for k, v in params.items() if v}

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            # Parse HTML or JSON response (depends on Workday's response format)
            if "json" in response.headers.get("content-type", ""):
                data = response.json()
                jobs = self._parse_json_response(data)
            else:
                jobs = self._parse_html_response(response.text)

            return jobs

        except Exception as e:
            print(f"Error fetching from Workday ({self.company_name}): {e}")
            return []

    def _parse_json_response(self, data: Dict) -> List[Dict[str, Any]]:
        """Parse JSON response from Workday API."""
        jobs = []
        # Placeholder - Workday's actual API response structure varies
        # This will be populated once we discover the real structure
        return jobs

    def _parse_html_response(self, html: str) -> List[Dict[str, Any]]:
        """Parse HTML response from Workday board."""
        from bs4 import BeautifulSoup

        jobs = []
        soup = BeautifulSoup(html, "html.parser")

        # Placeholder - structure depends on Workday board design
        # This will be updated once we see actual HTML structure
        job_listings = soup.find_all("article", class_="base-card")

        for listing in job_listings:
            try:
                job = {
                    "company": self.company_name,
                    "ats": "workday",
                    "posted_date": datetime.now().isoformat(),
                }
                jobs.append(job)
            except Exception as e:
                print(f"Error parsing job listing: {e}")

        return jobs

    def test_connection(self) -> bool:
        """Test if the Workday board is accessible."""
        try:
            url = self.BASE_URL.format(company=self.company_slug)
            response = self.session.head(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed for {self.company_name}: {e}")
            return False
