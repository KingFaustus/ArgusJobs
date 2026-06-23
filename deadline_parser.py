"""
Parse application deadlines from job postings.
"""

import re
from datetime import datetime, timedelta
from typing import Optional


class DeadlineParser:
    """Extract and parse application deadlines from job descriptions."""

    DEADLINE_PATTERNS = [
        # Explicit deadline dates
        r"deadline[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        r"apply by[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        r"applications? close[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        r"closing date[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",

        # Month day, year formats
        r"deadline[:\s]+([a-z]+\s+\d{1,2},?\s+\d{4})",
        r"apply by[:\s]+([a-z]+\s+\d{1,2},?\s+\d{4})",
        r"applications? close[:\s]+([a-z]+\s+\d{1,2},?\s+\d{4})",

        # Days from now
        r"applications? close in (\d+) days?",
        r"deadline[:\s]+(\d+) days?",
        r"apply within (\d+) days?",

        # Rolling deadlines
        r"rolling basis",
        r"until positions? (?:filled|closed)",
        r"open until",
    ]

    @classmethod
    def extract_deadline(cls, title: str, description: str) -> Optional[str]:
        """
        Extract deadline from job title and description.

        Returns:
            Deadline as string (YYYY-MM-DD format) or None
        """
        if not description:
            return None

        text = f"{title} {description}".lower()

        # Look for explicit date patterns
        for pattern in cls.DEADLINE_PATTERNS[:4]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1)
                parsed = cls._parse_date_string(date_str)
                if parsed:
                    return parsed

        # Look for month-day-year formats
        for pattern in cls.DEADLINE_PATTERNS[4:6]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1)
                parsed = cls._parse_date_string(date_str)
                if parsed:
                    return parsed

        # Look for "X days from now"
        for pattern in cls.DEADLINE_PATTERNS[6:9]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                days = int(match.group(1))
                deadline = datetime.now() + timedelta(days=days)
                return deadline.strftime("%Y-%m-%d")

        # Check for rolling deadline indicators
        for pattern in cls.DEADLINE_PATTERNS[9:]:
            if re.search(pattern, text, re.IGNORECASE):
                # No fixed deadline, set to "rolling" or future date
                return "rolling"

        return None

    @staticmethod
    def _parse_date_string(date_str: str) -> Optional[str]:
        """Parse various date string formats to YYYY-MM-DD."""
        if not date_str:
            return None

        date_str = date_str.strip().lower()

        # Normalize slashes and dashes
        date_str = date_str.replace("/", "-")

        # Try common formats
        formats = [
            "%m-%d-%Y",
            "%m-%d-%y",
            "%d-%m-%Y",
            "%d-%m-%y",
            "%Y-%m-%d",
            "%B %d, %Y",
            "%B %d %Y",
            "%b %d, %Y",
            "%b %d %Y",
            "%B %d, %y",
            "%b %d, %y",
        ]

        for fmt in formats:
            try:
                parsed = datetime.strptime(date_str, fmt)
                # Assume 2-digit years in 2000s
                if parsed.year < 100:
                    parsed = parsed.replace(year=parsed.year + 2000)
                return parsed.strftime("%Y-%m-%d")
            except ValueError:
                continue

        return None

    @staticmethod
    def get_deadline_status(deadline: Optional[str]) -> dict:
        """
        Get deadline status information.

        Returns:
            {
                'status': 'upcoming', 'urgent', 'missed', or 'rolling',
                'days_until': int or None,
                'deadline_str': formatted string
            }
        """
        if not deadline or deadline == "rolling":
            return {
                "status": "rolling",
                "days_until": None,
                "deadline_str": "Rolling deadline",
            }

        try:
            deadline_date = datetime.strptime(deadline, "%Y-%m-%d")
            days_until = (deadline_date - datetime.now()).days

            if days_until < 0:
                status = "missed"
                days_str = f"{abs(days_until)} days ago"
            elif days_until == 0:
                status = "today"
                days_str = "Today!"
            elif days_until == 1:
                status = "urgent"
                days_str = "Tomorrow"
            elif days_until < 7:
                status = "urgent"
                days_str = f"{days_until} days"
            else:
                status = "upcoming"
                days_str = f"{days_until} days"

            return {
                "status": status,
                "days_until": days_until,
                "deadline_str": f"{deadline} ({days_str})",
            }

        except ValueError:
            return {
                "status": "unknown",
                "days_until": None,
                "deadline_str": deadline,
            }

    @staticmethod
    def format_deadline_tag(deadline: Optional[str]) -> str:
        """Format deadline as a readable tag."""
        if not deadline:
            return "🔷 No deadline"

        status_info = DeadlineParser.get_deadline_status(deadline)
        status = status_info["status"]

        if status == "missed":
            return f"❌ Deadline missed ({status_info['days_until']}d ago)"
        elif status == "urgent":
            return f"🔴 URGENT: {status_info['deadline_str']}"
        elif status == "today":
            return f"⚠️  Today!"
        elif status == "upcoming":
            return f"🟡 {status_info['deadline_str']}"
        elif status == "rolling":
            return f"🔷 Rolling deadline"
        else:
            return f"❓ {deadline}"
