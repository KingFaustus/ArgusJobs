"""Job fetchers for various ATS platforms and job boards."""

from .workday import WorkdayFetcher
from .greenhouse import GreenhouseFetcher
from .lever import LeverFetcher
from .adzuna import AdzunaFetcher
from .job_boards import IndeedFetcher, GlassdoorFetcher, ZipRecruiterFetcher, JobBoardAggregator

__all__ = [
    "WorkdayFetcher",
    "GreenhouseFetcher",
    "LeverFetcher",
    "AdzunaFetcher",
    "IndeedFetcher",
    "GlassdoorFetcher",
    "ZipRecruiterFetcher",
    "JobBoardAggregator",
]
