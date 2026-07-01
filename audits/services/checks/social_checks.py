from .base import CheckResult, Status


def check_open_graph_tags(soup):
    required_tags = {
        "og:title": "Title shown when the page is shared",
        "og:description": "Description shown when the page is shared",
        "og:image": "Preview image shown when the page is shared",
    }
    recommended_tags = {"og:url": "Canonical URL for the shared link"}

    found = {}
    for prop in list(required_tags.keys()) + list(recommended_tags.keys()):
        tag = soup.find("meta", attrs={"property": prop})
        if tag and tag.get("content", "").strip():
            found[prop] = tag.get("content").strip()

    missing_required = [t for t in required_tags if t not in found]
    missing_recommended = [t for t in recommended_tags if t not in found]

    if missing_required:
        return CheckResult(
            name="Open Graph Tags",
            status=Status.FAIL,
            description=f"Missing required Open Graph tag(s): {', '.join(missing_required)}.",
            affected_element=", ".join(f'<meta property="{t}"> (missing)' for t in missing_required),
            recommendation="Add the missing Open Graph tags so the page displays a proper title, description, and image when shared on Facebook/LinkedIn.",
        )

    if missing_recommended:
        return CheckResult(
            name="Open Graph Tags",
            status=Status.WARNING,
            description=f"All required Open Graph tags present, but missing recommended tag(s): {', '.join(missing_recommended)}.",
            affected_element=", ".join(f'<meta property="{t}"> (missing)' for t in missing_recommended),
            recommendation="Add og:url to explicitly declare the canonical URL for shared links.",
        )

    snippet = ", ".join(f'{k}="{v[:40]}"' for k, v in found.items())
    return CheckResult(
        name="Open Graph Tags",
        status=Status.PASS,
        description="All key Open Graph tags are present.",
        affected_element=snippet,
    )


def check_twitter_card_tags(soup):
    card_tag = soup.find("meta", attrs={"name": "twitter:card"})
    card_value = card_tag.get("content", "").strip() if card_tag else ""

    if not card_value:
        return CheckResult(
            name="Twitter Card Tags",
            status=Status.FAIL,
            description="No twitter:card tag found. Twitter/X will not render a rich card for this page, even if Open Graph tags exist.",
            affected_element='<meta name="twitter:card"> (missing)',
            recommendation='Add <meta name="twitter:card" content="summary_large_image"> (or "summary") to enable rich preview cards on Twitter/X.',
        )

    # twitter:title/description/image can fall back to Open Graph equivalents,
    # so we only warn (not fail) if they're absent but OG tags cover them.
    optional_tags = {
        "twitter:title": "og:title",
        "twitter:description": "og:description",
        "twitter:image": "og:image",
    }
    missing_without_fallback = []
    for twitter_prop, og_fallback in optional_tags.items():
        has_twitter = soup.find("meta", attrs={"name": twitter_prop})
        has_og_fallback = soup.find("meta", attrs={"property": og_fallback})
        if not has_twitter and not has_og_fallback:
            missing_without_fallback.append(twitter_prop)

    if missing_without_fallback:
        return CheckResult(
            name="Twitter Card Tags",
            status=Status.WARNING,
            description=f"twitter:card is present ({card_value}), but {', '.join(missing_without_fallback)} has no Open Graph fallback either.",
            affected_element=", ".join(f'<meta name="{t}"> (missing)' for t in missing_without_fallback),
            recommendation="Add the missing Twitter tags directly, or add the equivalent Open Graph tags which Twitter will use as a fallback.",
        )

    return CheckResult(
        name="Twitter Card Tags",
        status=Status.PASS,
        description=f'twitter:card is present ("{card_value}") and title/description/image are covered directly or via Open Graph fallback.',
        affected_element=f'<meta name="twitter:card" content="{card_value}">',
    )