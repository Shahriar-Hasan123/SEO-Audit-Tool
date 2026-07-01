from bs4 import BeautifulSoup
from .checks.meta_checks import (
    check_title,
    check_meta_description,
    check_canonical,
    check_robots_meta,
)
from .checks.heading_checks import check_h1_tag, check_heading_hierarchy
from .checks.image_checks import check_image_alt_text
from .checks.social_checks import check_open_graph_tags, check_twitter_card_tags
from .checks.structured_data_checks import check_structured_data


def run_seo_analysis(html_content):
    soup = BeautifulSoup(html_content, "lxml")

    sections = {
        "Title & Meta Tags": [
            check_title(soup),
            check_meta_description(soup),
            check_canonical(soup),
            check_robots_meta(soup),
        ],
        "Social Media Tags": [
            check_open_graph_tags(soup),
            check_twitter_card_tags(soup),
        ],
        "Headings & Images": [
            check_h1_tag(soup),
            check_heading_hierarchy(soup),
            check_image_alt_text(soup),
        ],
        "Structured Data": [
            check_structured_data(soup),
        ],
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