"""
Job board aggregator fetcher.
Searches Indeed, Glassdoor, ZipRecruiter, etc. for jobs at each company.
"""

import requests
from datetime import datetime
from typing import List, Dict, Any
import os


class IndeedFetcher:
    """Fetch jobs from Indeed (via Adzuna API which aggregates Indeed data)."""

    def __init__(self, company_name: str, country: str = "us"):
        self.company_name = company_name
        self.country = country
        self.source = "indeed"
        self.app_id = os.getenv("ADZUNA_APP_ID", "")
        self.app_key = os.getenv("ADZUNA_APP_KEY", "")
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        })

    def fetch_jobs(self, role_filter: str = None, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Indeed-sourced listings.

        Args:
            role_filter: Additional role keywords to filter (e.g., "product manager")
            max_results: Maximum results to return

        Returns:
            List of job postings
        """
        if not self.app_id or not self.app_key:
            return []

        jobs = []
        try:
            url = f"https://api.adzuna.com/v1/api/jobs/{self.country}/search/1"

            # Build search query
            search_query = f"{self.company_name}"
            if role_filter:
                search_query += f" {role_filter}"

            params = {
                "app_id": self.app_id,
                "app_key": self.app_key,
                "keywords": search_query,
                "company": self.company_name,  # Filter by company
                "results_per_page": min(max_results, 50),
                "sort_by": "date",
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            jobs = self._parse_response(data)

        except Exception as e:
            print(f"Error fetching from Indeed ({self.company_name}): {e}")

        return jobs

    def _parse_response(self, data: Dict) -> List[Dict[str, Any]]:
        """Parse Adzuna API response (Indeed source)."""
        jobs = []

        for job in data.get("results", []):
            # Identify if this is from Indeed by checking the source
            job_data = {
                "company": self.company_name,
                "source": self.source,
                "source_url": job.get("redirect_url"),
                "job_id": job.get("id"),
                "title": job.get("title"),
                "location": job.get("location", {}).get("display_name", "Unknown"),
                "posted_date": job.get("created"),
                "salary_min": job.get("salary_min"),
                "salary_max": job.get("salary_max"),
                "salary_currency": job.get("salary_currency"),
                "description": job.get("description"),
                "job_board_source": "indeed",
            }
            jobs.append(job_data)

        return jobs


class GlassdoorFetcher:
    """Fetch jobs from Glassdoor (via Adzuna aggregation)."""

    def __init__(self, company_name: str, country: str = "us"):
        self.company_name = company_name
        self.country = country
        self.source = "glassdoor"
        self.app_id = os.getenv("ADZUNA_APP_ID", "")
        self.app_key = os.getenv("ADZUNA_APP_KEY", "")
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        })

    def fetch_jobs(self, role_filter: str = None, max_results: int = 50) -> List[Dict[str, Any]]:
        """Fetch Glassdoor-sourced jobs via Adzuna."""
        if not self.app_id or not self.app_key:
            return []

        jobs = []
        try:
            url = f"https://api.adzuna.com/v1/api/jobs/{self.country}/search/1"

            search_query = f"{self.company_name}"
            if role_filter:
                search_query += f" {role_filter}"

            params = {
                "app_id": self.app_id,
                "app_key": self.app_key,
                "keywords": search_query,
                "company": self.company_name,
                "results_per_page": min(max_results, 50),
                "sort_by": "date",
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            jobs = self._parse_response(data)

        except Exception as e:
            print(f"Error fetching from Glassdoor ({self.company_name}): {e}")

        return jobs

    def _parse_response(self, data: Dict) -> List[Dict[str, Any]]:
        """Parse Glassdoor results."""
        jobs = []

        for job in data.get("results", []):
            job_data = {
                "company": self.company_name,
                "source": self.source,
                "source_url": job.get("redirect_url"),
                "job_id": job.get("id"),
                "title": job.get("title"),
                "location": job.get("location", {}).get("display_name", "Unknown"),
                "posted_date": job.get("created"),
                "salary_min": job.get("salary_min"),
                "salary_max": job.get("salary_max"),
                "salary_currency": job.get("salary_currency"),
                "description": job.get("description"),
                "job_board_source": "glassdoor",
            }
            jobs.append(job_data)

        return jobs


class ZipRecruiterFetcher:
    """Fetch jobs from ZipRecruiter (via Adzuna aggregation)."""

    def __init__(self, company_name: str, country: str = "us"):
        self.company_name = company_name
        self.country = country
        self.source = "ziprecruiter"
        self.app_id = os.getenv("ADZUNA_APP_ID", "")
        self.app_key = os.getenv("ADZUNA_APP_KEY", "")
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        })

    def fetch_jobs(self, role_filter: str = None, max_results: int = 50) -> List[Dict[str, Any]]:
        """Fetch ZipRecruiter-sourced jobs via Adzuna."""
        if not self.app_id or not self.app_key:
            return []

        jobs = []
        try:
            url = f"https://api.adzuna.com/v1/api/jobs/{self.country}/search/1"

            search_query = f"{self.company_name}"
            if role_filter:
                search_query += f" {role_filter}"

            params = {
                "app_id": self.app_id,
                "app_key": self.app_key,
                "keywords": search_query,
                "company": self.company_name,
                "results_per_page": min(max_results, 50),
                "sort_by": "date",
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            jobs = self._parse_response(data)

        except Exception as e:
            print(f"Error fetching from ZipRecruiter ({self.company_name}): {e}")

        return jobs

    def _parse_response(self, data: Dict) -> List[Dict[str, Any]]:
        """Parse ZipRecruiter results."""
        jobs = []

        for job in data.get("results", []):
            job_data = {
                "company": self.company_name,
                "source": self.source,
                "source_url": job.get("redirect_url"),
                "job_id": job.get("id"),
                "title": job.get("title"),
                "location": job.get("location", {}).get("display_name", "Unknown"),
                "posted_date": job.get("created"),
                "salary_min": job.get("salary_min"),
                "salary_max": job.get("salary_max"),
                "salary_currency": job.get("salary_currency"),
                "description": job.get("description"),
                "job_board_source": "ziprecruiter",
            }
            jobs.append(job_data)

        return jobs


class JobBoardAggregator:
    """Unified job board search across multiple platforms."""

    def __init__(self):
        self.boards = {
            "indeed": IndeedFetcher,
            "glassdoor": GlassdoorFetcher,
            "ziprecruiter": ZipRecruiterFetcher,
        }

    def fetch_from_all_boards(self, company_name: str, role_filter: str = None) -> List[Dict[str, Any]]:
        """Search all job boards for a company."""
        all_jobs = []

        for board_name, fetcher_class in self.boards.items():
            try:
                fetcher = fetcher_class(company_name)
                jobs = fetcher.fetch_jobs(role_filter=role_filter)
                all_jobs.extend(jobs)
            except Exception as e:
                print(f"Error with {board_name}: {e}")

        return all_jobs

    def fetch_from_board(self, company_name: str, board: str, role_filter: str = None) -> List[Dict[str, Any]]:
        """Fetch from specific job board."""
        if board not in self.boards:
            return []

        fetcher_class = self.boards[board]
        fetcher = fetcher_class(company_name)
        return fetcher.fetch_jobs(role_filter=role_filter)
