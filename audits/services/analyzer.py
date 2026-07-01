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
from .checks.link_checks import (
    extract_link_data,
    check_internal_links,
    check_external_links,
)
from .checks.broken_link_checks import check_broken_links


def run_seo_analysis(html_content, page_url):
    """
    Returns a tuple: (sections_dict, link_data_dict)
    - sections_dict: check results grouped by section, for the accordion UI
    - link_data_dict: raw internal/external link data, reused by the
      links chart (Feature 13) and broken-link checker (Feature 9)
    """
    soup = BeautifulSoup(html_content, "lxml")
    link_data = extract_link_data(soup, page_url)
    
    broken_links_check, broken_links_list = check_broken_links(link_data)
    link_data["broken_links"] = broken_links_list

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
        "Links": [
            check_internal_links(link_data),
            check_external_links(link_data),
            broken_links_check,
        ],

    }

    result_sections = {
        section_name: {
            "checks": [c.to_dict() for c in checks],
            "summary": _summarize(checks),
        }
        for section_name, checks in sections.items()
    }

    return result_sections, link_data


def _summarize(checks):
    summary = {"pass": 0, "warning": 0, "fail": 0}
    for c in checks:
        summary[c.status] += 1
    return summary
