from .base import CheckResult, Status


def check_title(soup):
    tag = soup.find("title")
    title_text = tag.get_text(strip=True) if tag else ""

    if not title_text:
        return CheckResult(
            name="Page Title",
            status=Status.FAIL,
            description="No <title> tag was found on the page.",
            affected_element="<title></title> (missing)",
            recommendation="Add a descriptive <title> tag, ideally 30-60 characters, that summarizes the page and includes your target keyword.",
        )

    length = len(title_text)
    if length < 30:
        return CheckResult(
            name="Page Title",
            status=Status.WARNING,
            description=f"Title is present but short ({length} characters).",
            affected_element=f"<title>{title_text}</title>",
            recommendation="Expand the title toward 50-60 characters to make fuller use of search result space.",
        )
    if length > 60:
        return CheckResult(
            name="Page Title",
            status=Status.WARNING,
            description=f"Title is long ({length} characters) and may be truncated in search results.",
            affected_element=f"<title>{title_text}</title>",
            recommendation="Shorten the title to under 60 characters so it isn't cut off by Google.",
        )
    return CheckResult(
        name="Page Title",
        status=Status.PASS,
        description=f"Title is present and a good length ({length} characters).",
        affected_element=f"<title>{title_text}</title>",
    )


def check_meta_description(soup):
    tag = soup.find("meta", attrs={"name": "description"})
    content = tag.get("content", "").strip() if tag else ""

    if not content:
        return CheckResult(
            name="Meta Description",
            status=Status.FAIL,
            description="No meta description was found on the page.",
            affected_element='<meta name="description"> (missing)',
            recommendation="Add a meta description between 120-160 characters summarizing the page to improve click-through from search results.",
        )

    length = len(content)
    if length < 70:
        return CheckResult(
            name="Meta Description",
            status=Status.WARNING,
            description=f"Meta description is short ({length} characters).",
            affected_element=f'<meta name="description" content="{content}">',
            recommendation="Expand the description toward 120-160 characters to better use the available snippet space.",
        )
    if length > 160:
        return CheckResult(
            name="Meta Description",
            status=Status.WARNING,
            description=f"Meta description is long ({length} characters) and may be truncated.",
            affected_element=f'<meta name="description" content="{content}">',
            recommendation="Shorten the description to under 160 characters.",
        )
    return CheckResult(
        name="Meta Description",
        status=Status.PASS,
        description=f"Meta description is present and a good length ({length} characters).",
        affected_element=f'<meta name="description" content="{content}">',
    )


def check_canonical(soup):
    tag = soup.find("link", attrs={"rel": "canonical"})
    href = tag.get("href", "").strip() if tag else ""

    if not href:
        return CheckResult(
            name="Canonical Link",
            status=Status.WARNING,
            description="No canonical link tag was found on the page.",
            affected_element='<link rel="canonical"> (missing)',
            recommendation="Add a canonical link tag pointing to the preferred URL for this page to help prevent duplicate content issues.",
        )
    return CheckResult(
        name="Canonical Link",
        status=Status.PASS,
        description="Canonical link tag is present.",
        affected_element=f'<link rel="canonical" href="{href}">',
    )


def check_robots_meta(soup):
    tag = soup.find("meta", attrs={"name": "robots"})
    content = tag.get("content", "").strip().lower() if tag else ""

    if not content:
        return CheckResult(
            name="Robots Meta Tag",
            status=Status.PASS,
            description="No robots meta tag found. Search engines default to indexing and following links.",
            affected_element='<meta name="robots"> (not present)',
        )

    if "noindex" in content or "nofollow" in content:
        return CheckResult(
            name="Robots Meta Tag",
            status=Status.WARNING,
            description=f'Robots meta tag restricts search engines: content is "{content}".',
            affected_element=f'<meta name="robots" content="{content}">',
            recommendation="Confirm this is intentional. If this page should be indexed, remove 'noindex'/'nofollow' from the tag.",
        )

    return CheckResult(
        name="Robots Meta Tag",
        status=Status.PASS,
        description=f'Robots meta tag is present and allows indexing: "{content}".',
        affected_element=f'<meta name="robots" content="{content}">',
    )