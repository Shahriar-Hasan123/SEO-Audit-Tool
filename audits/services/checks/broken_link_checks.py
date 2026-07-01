import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from .base import CheckResult, Status

MAX_LINKS_PER_TYPE = 20
REQUEST_TIMEOUT = 5

# A realistic browser User-Agent avoids false positives from sites that
# block requests carrying the default "python-requests/X.X" identifier.
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}


def _check_single_link(url):
    """Returns (url, status_code_or_None, error_message_or_None)."""
    try:
        response = requests.head(
            url, timeout=REQUEST_TIMEOUT, allow_redirects=True, headers=HEADERS
        )
        if response.status_code == 405:
            response = requests.get(
                url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True,
                stream=True,
                headers=HEADERS,
            )
        return url, response.status_code, None
    except requests.exceptions.RequestException as e:
        return url, None, str(e)


def _check_links_concurrently(urls):
    results = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(_check_single_link, url) for url in urls]
        for future in as_completed(futures):
            results.append(future.result())
    return results


def check_broken_links(link_data):
    sample_internal = link_data["internal_links"][:MAX_LINKS_PER_TYPE]
    sample_external = link_data["external_links"][:MAX_LINKS_PER_TYPE]
    all_sampled = sample_internal + sample_external
    total_available = len(link_data["internal_links"]) + len(
        link_data["external_links"]
    )

    if not all_sampled:
        return (
            CheckResult(
                name="Broken Links",
                status=Status.PASS,
                description="No links available to check.",
            ),
            [],
        )

    results = _check_links_concurrently(all_sampled)

    # True breakage: real 4xx (excluding 403)/5xx or connection failure.
    broken = [
        {"url": url, "status_code": code, "error": error}
        for url, code, error in results
        if (error is not None) or (code is not None and code >= 400 and code != 403)
    ]

    # 403s are reported separately: the request was blocked, which does
    # NOT necessarily mean the link is dead. Common with Facebook/LinkedIn/
    # Cloudflare-protected sites blocking non-browser traffic.
    blocked = [
        {"url": url, "status_code": code}
        for url, code, error in results
        if error is None and code == 403
    ]

    sample_note = ""
    if total_available > len(all_sampled):
        sample_note = f" (checked a sample of {len(all_sampled)} of {total_available} total unique links)"

    if broken:
        sample = broken[:5]
        snippet = "\n".join(
            f'{b["url"]} → {b["status_code"] or "unreachable"}' for b in sample
        )
        more_note = f" (+{len(broken) - 5} more)" if len(broken) > 5 else ""
        blocked_note = (
            f" {len(blocked)} additional link(s) returned 403 (blocked, not necessarily broken)."
            if blocked
            else ""
        )
        return (
            CheckResult(
                name="Broken Links",
                status=Status.FAIL,
                description=f"Found {len(broken)} broken link(s){sample_note}.{blocked_note}",
                affected_element=snippet + more_note,
                recommendation="Fix or remove broken links. Broken links hurt user experience and waste search engine crawl budget.",
            ),
            broken,
        )

    if blocked:
        sample = ", ".join(b["url"] for b in blocked[:3])
        return (
            CheckResult(
                name="Broken Links",
                status=Status.WARNING,
                description=f"No confirmed broken links{sample_note}, but {len(blocked)} link(s) blocked automated checking (HTTP 403) and couldn't be fully verified.",
                affected_element=sample,
                recommendation="These links returned 403 Forbidden, which often means the site blocks automated requests rather than the page being dead. Verify manually in a browser if concerned.",
            ),
            broken,
        )

    return (
        CheckResult(
            name="Broken Links",
            status=Status.PASS,
            description=f"No broken links found{sample_note}.",
        ),
        broken,
    )
