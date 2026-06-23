"""
Graduate & MBA Program Finder
Searches for and tracks graduate programs across all companies.
"""

import re
from config import COMPANIES, GRAD_PROGRAM_SEARCH
from fetchers import AdzunaFetcher
from typing import List, Dict, Any


class GradProgramFinder:
    """Find and track graduate and MBA programs."""

    def __init__(self):
        self.search_terms = GRAD_PROGRAM_SEARCH["names"]
        self.known_programs = GRAD_PROGRAM_SEARCH["companies_with_known_programs"]

    def find_programs(self) -> List[Dict[str, Any]]:
        """
        Search for graduate programs across all companies.

        Returns:
            List of program postings with metadata
        """
        programs = []

        # Search each company
        for company_key, company_config in COMPANIES.items():
            company_name = company_config["name"]
            print(f"  🎓 Searching {company_name} for grad programs...")

            # Add known programs first
            if company_key in self.known_programs:
                program_name = self.known_programs[company_key]
                programs.append({
                    "company": company_name,
                    "program_name": program_name,
                    "program_type": "known",
                    "source": "manual_registry",
                })

            # Search via Adzuna for program postings
            program_jobs = self._search_company_for_programs(company_name)
            programs.extend(program_jobs)

        return programs

    def _search_company_for_programs(self, company_name: str) -> List[Dict[str, Any]]:
        """Search for program postings via Adzuna."""
        programs = []

        try:
            for search_term in self.search_terms:
                fetcher = AdzunaFetcher(f"{company_name} {search_term}")
                jobs = fetcher.fetch_jobs(max_results=10)

                for job in jobs:
                    if self._is_program_posting(job):
                        program = {
                            "company": company_name,
                            "program_name": job.get("title"),
                            "program_type": self._classify_program(job.get("title", "").lower()),
                            "source": "adzuna",
                            "url": job.get("url"),
                            "posted_date": job.get("posted_date"),
                            "location": job.get("location"),
                        }
                        programs.append(program)

        except Exception as e:
            print(f"    Error searching {company_name}: {e}")

        return programs

    def _is_program_posting(self, job: Dict) -> bool:
        """Check if a job posting is actually a program."""
        title = job.get("title", "").lower()
        description = job.get("description", "").lower()

        for term in self.search_terms:
            if term in title or term in description:
                return True

        return False

    def _classify_program(self, title: str) -> str:
        """Classify program type from title."""
        if "mba" in title:
            return "mba"
        elif "graduate" in title or "grad" in title:
            return "graduate"
        elif "associate" in title:
            return "associate"
        elif "internship" in title:
            return "internship"
        elif "leadership" in title or "development" in title:
            return "leadership"
        else:
            return "other"

    def format_registry(self, programs: List[Dict[str, Any]]) -> str:
        """Format programs as human-readable registry."""
        output = []
        output.append("\n" + "=" * 80)
        output.append("🎓 GRADUATE & MBA PROGRAM REGISTRY")
        output.append("=" * 80)

        # Group by company
        by_company = {}
        for prog in programs:
            company = prog.get("company")
            if company not in by_company:
                by_company[company] = []
            by_company[company].append(prog)

        # Group by program type
        program_types = {
            "mba": "MBA Programs",
            "graduate": "Graduate Programs",
            "associate": "Associate Programs",
            "leadership": "Leadership Development",
            "internship": "Internships",
            "known": "Known Programs",
        }

        for program_type, type_name in program_types.items():
            matching_programs = [p for p in programs if p.get("program_type") == program_type]

            if matching_programs:
                output.append(f"\n📌 {type_name}")
                output.append("-" * 80)

                for prog in matching_programs:
                    output.append(f"  • {prog['company']}: {prog['program_name']}")
                    if prog.get("url"):
                        output.append(f"    {prog['url']}")

        return "\n".join(output)
