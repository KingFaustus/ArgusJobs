"""
Discovery script to find correct ATS board slugs for each company.

Run this to test which Workday/Greenhouse/Lever slugs are valid,
then update config.py with the confirmed entries.
"""

import sys
from config import COMPANIES, WORKDAY_SLUG_VARIANTS
from fetchers import WorkdayFetcher, GreenhouseFetcher, LeverFetcher


def test_workday_slugs():
    """Test Workday slug variants for each company."""
    print("\n" + "=" * 80)
    print("TESTING WORKDAY BOARDS")
    print("=" * 80)

    workday_companies = {
        key: company for key, company in COMPANIES.items()
        if company.get("ats") == "workday"
    }

    for key, company in workday_companies.items():
        print(f"\n📍 {company['name']}")
        print("-" * 60)

        base_slug = company.get("workday_slug", key)
        tested_slugs = set()

        for variant_template in WORKDAY_SLUG_VARIANTS:
            slug = variant_template.format(company=base_slug)
            if slug in tested_slugs:
                continue
            tested_slugs.add(slug)

            fetcher = WorkdayFetcher(slug, company["name"])
            is_accessible = fetcher.test_connection()

            status = "✓ WORKING" if is_accessible else "✗ Not found"
            print(f"  {slug:30} {status}")

        # Also test hyphenated variants
        hyphenated = base_slug.replace("_", "-")
        for variant_template in WORKDAY_SLUG_VARIANTS:
            slug = variant_template.format(company=hyphenated)
            if slug in tested_slugs:
                continue
            tested_slugs.add(slug)

            fetcher = WorkdayFetcher(slug, company["name"])
            is_accessible = fetcher.test_connection()

            status = "✓ WORKING" if is_accessible else "✗ Not found"
            print(f"  {slug:30} {status}")


def test_greenhouse_boards():
    """Test Greenhouse boards (for reference, not currently used)."""
    print("\n" + "=" * 80)
    print("TESTING GREENHOUSE BOARDS (placeholder)")
    print("=" * 80)
    print("\nGreenhouse requires board tokens which are typically found in:")
    print("  - Company careers page HTML source")
    print("  - Page metadata or JavaScript")
    print("\nAdd tokens to config.py once discovered.")


def test_lever_boards():
    """Test Lever boards (for reference, not currently used)."""
    print("\n" + "=" * 80)
    print("TESTING LEVER BOARDS (placeholder)")
    print("=" * 80)
    print("\nLever requires company IDs which can be found in:")
    print("  - URL structure: https://[company].lever.co")
    print("  - API call from careers page")
    print("\nAdd company IDs to config.py once discovered.")


def main():
    print("\n🔍 ArgusJobs Discovery Tool")
    print("Testing ATS platforms for all configured companies...\n")

    try:
        test_workday_slugs()
        test_greenhouse_boards()
        test_lever_boards()

        print("\n" + "=" * 80)
        print("NEXT STEPS")
        print("=" * 80)
        print("""
1. Review results above and note which slugs returned "✓ WORKING"
2. Update config.py with confirmed workday_slug values
3. For companies still showing "✗ Not found", check:
   - The actual company careers URL
   - Try accessing the board directly in a browser
   - Look for alternative slug formats
4. Run `python main.py` to fetch jobs once slugs are confirmed
5. For Adzuna fallback, set environment variables:
   - export ADZUNA_APP_ID="your_id"
   - export ADZUNA_APP_KEY="your_key"
        """)

    except KeyboardInterrupt:
        print("\n\n⚠️  Discovery cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Discovery failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
