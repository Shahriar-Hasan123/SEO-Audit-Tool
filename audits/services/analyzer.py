from bs4 import BeautifulSoup
from .checks.meta_checks import (
    check_title,
    check_meta_description,
    check_canonical,
    check_robots_meta,
)


def run_seo_analysis(html_content):
    """
    Parses rendered HTML and runs all SEO checks, grouped into named
    sections. Returns a dict ready to store in Audit.seo_results (JSON)
    and to render directly in the results template.
    """
    soup = BeautifulSoup(html_content, "lxml")

    sections = {
        "Title & Meta Tags": [
            check_title(soup),
            check_meta_description(soup),
            check_canonical(soup),
            check_robots_meta(soup),
        ],
        # Social Media Tags, Headings & Images, Structured Data, Links
        # sections get added here in upcoming features.
    }

    return {
        section_name: {
            "checks": [c.to_dict() for c in checks],
            "summary": _summarize(checks),
        }
        for section_name, checks in sections.items()
    }


def _summarize(checks):
    summary = {"pass": 0, "warning": 0, "fail": 0}
    for c in checks:
        summary[c.status] += 1
    return summary