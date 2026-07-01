from urllib.parse import urljoin, urlparse
from .base import CheckResult, Status

NON_NAVIGABLE_PREFIXES = ("mailto:", "tel:", "javascript:")


def extract_link_data(soup, page_url):
    """
    Walks all <a href> tags, resolves relative URLs, and classifies each
    as internal (same domain as the audited page) or external.

    Returns a dict used both for the check cards below and for later
    features (links chart, broken-link checker) so the page only needs
    to be parsed for links once.
    """
    base_domain = urlparse(page_url).netloc

    internal_total = 0
    external_total = 0
    internal_urls = set()
    external_urls = set()

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].strip()

        if not href or href == "#" or href.startswith(NON_NAVIGABLE_PREFIXES):
            continue

        resolved = urljoin(page_url, href)
        link_domain = urlparse(resolved).netloc

        if link_domain == base_domain:
            internal_total += 1
            internal_urls.add(resolved)
        else:
            external_total += 1
            external_urls.add(resolved)

    return {
        "internal_count": internal_total,
        "external_count": external_total,
        # Capped to keep JSON storage reasonable on link-heavy pages;
        # 200 unique URLs is far more than the broken-link checker
        # (Feature 9) will realistically need to sample.
        "internal_links": list(internal_urls)[:200],
        "external_links": list(external_urls)[:200],
    }


def check_internal_links(link_data):
    count = link_data["internal_count"]

    if count == 0:
        return CheckResult(
            name="Internal Links",
            status=Status.WARNING,
            description="No internal links were found on this page.",
            recommendation="Add links to other relevant pages on your site. Internal links help search engines discover and understand your site structure.",
        )

    return CheckResult(
        name="Internal Links",
        status=Status.PASS,
        description=f"Found {count} internal link(s) on the page.",
    )


def check_external_links(link_data):
    count = link_data["external_count"]
    return CheckResult(
        name="External Links",
        status=Status.PASS,
        description=f"Found {count} external link(s) on the page.",
    )