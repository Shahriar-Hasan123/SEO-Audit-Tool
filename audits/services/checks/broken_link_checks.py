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
        with requests.head(
            url, timeout=REQUEST_TIMEOUT, allow_redirects=True, headers=HEADERS
        ) as response:
            # Some servers reject HEAD outright or return a blocking status.
            # Retry with GET on any non-successful HEAD response before
            # concluding that the link is broken.
            if response.status_code >= 400:
                with requests.get(
                    url, timeout=REQUEST_TIMEOUT, allow_redirects=True,
                    stream=True, headers=HEADERS,
                ) as get_response:
                    return url, get_response.status_code, None
            return url, response.status_code, None
    except requests.exceptions.SSLError:
        # Some CDNs and SSL stacks fail for HEAD+SSL but respond fine to GET.
        try:
            with requests.get(
                url, timeout=REQUEST_TIMEOUT, allow_redirects=True,
                stream=True, headers=HEADERS,
            ) as response:
                return url, response.status_code, None
        except requests.exceptions.RequestException as e:
            return url, None, f"SSL error: {str(e)}"
    except requests.exceptions.Timeout:
        # One retry with a longer timeout avoids flagging slow-but-working
        # servers as broken.
        try:
            with requests.get(
                url, timeout=REQUEST_TIMEOUT * 2, allow_redirects=True,
                stream=True, headers=HEADERS,
            ) as response:
                return url, response.status_code, None
        except requests.exceptions.RequestException as e:
            return url, None, str(e)
    except requests.exceptions.RequestException as e:
        # Connection resets and similar transport errors often mean the
        # remote site is blocking automated checks, not that the URL is
        # definitively dead.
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

    # True breakage: confirmed dead pages such as 404/410.
    broken = [
        {"url": url, "status_code": code, "error": error}
        for url, code, error in results
        if error is None and code in (404, 410)
    ]

    blocked = [
        {"url": url, "status_code": code}
        for url, code, error in results
        if error is None and code == 403
    ]

    unverified = [
        {"url": url, "status_code": code, "error": error}
        for url, code, error in results
        if error is not None
        or code is None
        or (code >= 400 and code not in (404, 410, 403))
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
        unverified_note = (
            f" {len(unverified)} link(s) could not be fully verified due to transport or block-related errors."
            if unverified
            else ""
        )
        return (
            CheckResult(
                name="Broken Links",
                status=Status.FAIL,
                description=f"Found {len(broken)} broken link(s){sample_note}.{blocked_note}{unverified_note}",
                affected_element=snippet + more_note,
                recommendation="Fix or remove broken links. Broken links hurt user experience and waste search engine crawl budget.",
            ),
            broken,
        )

    if blocked or unverified:
        sample_urls = [b["url"] for b in blocked] + [u["url"] for u in unverified]
        sample = ", ".join(sample_urls[:3])
        status_parts = []
        if blocked:
            status_parts.append(f"{len(blocked)} link(s) returned 403")
        if unverified:
            status_parts.append(f"{len(unverified)} link(s) could not be fully verified")
        status_message = " and ".join(status_parts)
        return (
            CheckResult(
                name="Broken Links",
                status=Status.WARNING,
                description=(
                    f"No confirmed broken links{sample_note}, but {status_message} due to transport or blocking errors."
                ),
                affected_element=sample,
                recommendation="These links could not be fully verified automatically. Verify them manually in a browser if concerned.",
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
