"""
Role classifier: Tag and filter jobs by role type.
Excludes heavy engineering roles, prioritizes product/strategy/AI.
"""

import re
from config import INCLUDE_ROLE_CATEGORIES, EXCLUDE_ROLE_KEYWORDS, ROLE_PRIORITY
from typing import Dict, List, Tuple, Optional


class RoleClassifier:
    """Classify jobs into role categories based on title and description."""

    def __init__(self):
        self.include_categories = INCLUDE_ROLE_CATEGORIES
        self.exclude_keywords = EXCLUDE_ROLE_KEYWORDS
        self.role_priority = ROLE_PRIORITY

    def classify_job(self, job: Dict) -> Tuple[Optional[str], float]:
        """
        Classify a job into a role category.

        Args:
            job: Job dict with 'title' and 'description' fields

        Returns:
            Tuple of (role_category, confidence_score) or (None, 0) if filtered
        """
        title = job.get("title", "").lower()
        description = job.get("description", "").lower()
        combined = f"{title} {description}"

        # Check if job should be excluded (heavy engineering)
        if self._is_excluded(combined):
            return None, 0.0

        # Try to classify into categories
        best_match = None
        best_score = 0.0

        for category, config in self.include_categories.items():
            score = self._score_match(combined, config)
            if score > best_score:
                best_score = score
                best_match = category

        if best_match and best_score > 0:
            return best_match, best_score

        return None, 0.0

    def _is_excluded(self, text: str) -> bool:
        """Check if job matches exclusion keywords."""
        for keyword in self.exclude_keywords:
            if re.search(rf"\b{keyword}\b", text):
                return True
        return False

    def _score_match(self, text: str, category_config: Dict) -> float:
        """Score how well text matches a role category."""
        include_keywords = category_config.get("keywords", [])
        exclude_keywords = category_config.get("exclude", [])

        # Count matching include keywords
        include_matches = 0
        for keyword in include_keywords:
            if re.search(rf"\b{keyword}\b", text):
                include_matches += 1

        if include_matches == 0:
            return 0.0

        # Penalize if exclude keywords match
        exclude_matches = 0
        for keyword in exclude_keywords:
            if re.search(rf"\b{keyword}\b", text):
                exclude_matches += 1

        score = include_matches - (exclude_matches * 0.5)
        return max(0.0, score)

    def should_include_job(self, job: Dict) -> bool:
        """Determine if a job should be included in output."""
        role, score = self.classify_job(job)
        return role is not None and score > 0

    def tag_job(self, job: Dict) -> Dict:
        """Add role classification tags to job."""
        role, score = self.classify_job(job)
        job["role_category"] = role
        job["role_confidence"] = round(score, 2)
        return job
