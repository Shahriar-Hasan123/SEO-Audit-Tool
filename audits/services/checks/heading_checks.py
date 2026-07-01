from .base import CheckResult, Status


def check_h1_tag(soup):
    h1_tags = soup.find_all("h1")
    count = len(h1_tags)

    if count == 0:
        return CheckResult(
            name="H1 Tag",
            status=Status.FAIL,
            description="No H1 tag was found on the page.",
            affected_element="<h1></h1> (missing)",
            recommendation="Add exactly one H1 tag that clearly describes the main topic of the page.",
        )

    if count > 1:
        samples = ", ".join(f'"{h.get_text(strip=True)}"' for h in h1_tags[:5])
        return CheckResult(
            name="H1 Tag",
            status=Status.WARNING,
            description=f"Found {count} H1 tags on the page. A page should have exactly one.",
            affected_element=samples,
            recommendation="Keep only one H1 tag for the main page heading, and use H2/H3 for subsections.",
        )

    return CheckResult(
        name="H1 Tag",
        status=Status.PASS,
        description="Exactly one H1 tag found.",
        affected_element=f'<h1>{h1_tags[0].get_text(strip=True)}</h1>',
    )


def check_heading_hierarchy(soup):
    headings = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])

    if not headings:
        return CheckResult(
            name="Heading Hierarchy",
            status=Status.FAIL,
            description="No headings (H1-H6) were found on the page.",
            recommendation="Add a proper heading structure starting with one H1, followed by H2s and H3s as needed.",
        )

    levels = [int(h.name[1]) for h in headings]
    skipped_at = None
    for i in range(1, len(levels)):
        if levels[i] - levels[i - 1] > 1:
            skipped_at = (headings[i - 1], headings[i])
            break

    if skipped_at:
        prev_tag, curr_tag = skipped_at
        return CheckResult(
            name="Heading Hierarchy",
            status=Status.WARNING,
            description=f"Heading levels skip from H{prev_tag.name[1]} to H{curr_tag.name[1]} without using the levels in between.",
            affected_element=f'<{prev_tag.name}>{prev_tag.get_text(strip=True)}</{prev_tag.name}> → <{curr_tag.name}>{curr_tag.get_text(strip=True)}</{curr_tag.name}>',
            recommendation="Use heading levels in order (H1, then H2, then H3, etc.) without skipping levels, to keep the document outline clear for screen readers and search engines.",
        )

    return CheckResult(
        name="Heading Hierarchy",
        status=Status.PASS,
        description=f"Heading levels are used in a logical order ({len(headings)} headings found).",
    )