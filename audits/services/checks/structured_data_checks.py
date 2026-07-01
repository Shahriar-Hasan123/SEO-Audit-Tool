import json
from .base import CheckResult, Status


def check_structured_data(soup):
    """
    Parses JSON-LD structured data blocks (<script type="application/ld+json">).
    Microdata and RDFa formats are not checked, since JSON-LD is Google's
    recommended and the most widely used format.
    """
    scripts = soup.find_all("script", attrs={"type": "application/ld+json"})

    if not scripts:
        return CheckResult(
            name="Structured Data (Schema.org)",
            status=Status.FAIL,
            description="No structured data (JSON-LD) was found on the page.",
            affected_element='<script type="application/ld+json"> (missing)',
            recommendation="Add JSON-LD structured data relevant to your content (e.g., Article, Product, Organization) to become eligible for rich results in search.",
        )

    valid_types = []
    invalid_blocks = []
    incomplete_blocks = []

    for script in scripts:
        raw = script.string or ""
        try:
            data = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            invalid_blocks.append(raw.strip()[:150])
            continue

        # A block can contain a single object or a list of objects (@graph)
        entries = data if isinstance(data, list) else data.get("@graph", [data])

        for entry in entries:
            if not isinstance(entry, dict):
                continue
            has_context = "@context" in entry
            has_type = "@type" in entry
            if has_context and has_type:
                valid_types.append(entry["@type"])
            else:
                incomplete_blocks.append(json.dumps(entry)[:150])

    if invalid_blocks:
        sample = invalid_blocks[0]
        return CheckResult(
            name="Structured Data (Schema.org)",
            status=Status.FAIL,
            description=f"Found {len(invalid_blocks)} JSON-LD block(s) with invalid JSON syntax.",
            affected_element=sample,
            recommendation="Fix the JSON syntax error (check for trailing commas, unescaped quotes, or unclosed brackets). Validate with Google's Rich Results Test.",
        )

    if not valid_types and incomplete_blocks:
        return CheckResult(
            name="Structured Data (Schema.org)",
            status=Status.WARNING,
            description="JSON-LD found, but missing @context or @type, so it can't be recognized as valid Schema.org data.",
            affected_element=incomplete_blocks[0],
            recommendation='Ensure each JSON-LD block includes both "@context": "https://schema.org" and a valid "@type".',
        )

    types_found = ", ".join(sorted(set(valid_types)))
    return CheckResult(
        name="Structured Data (Schema.org)",
        status=Status.PASS,
        description=f"Valid structured data found: {types_found}.",
        affected_element=f"@type values: {types_found}",
    )