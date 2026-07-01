from .base import CheckResult, Status


def check_image_alt_text(soup):
    images = soup.find_all("img")

    if not images:
        return CheckResult(
            name="Image Alt Text",
            status=Status.PASS,
            description="No images found on the page.",
        )

    missing_alt = [img for img in images if img.get("alt") is None]
    total = len(images)
    missing_count = len(missing_alt)

    if missing_count == 0:
        return CheckResult(
            name="Image Alt Text",
            status=Status.PASS,
            description=f"All {total} images have alt text.",
        )

    sample = missing_alt[:5]
    sample_snippets = "\n".join(
        str(img)[:150] for img in sample
    )
    more_note = f" (+{missing_count - 5} more)" if missing_count > 5 else ""

    # More than half of images missing alt text is treated as a hard fail,
    # since it significantly harms accessibility and image SEO.
    status = Status.FAIL if missing_count > total / 2 else Status.WARNING

    return CheckResult(
        name="Image Alt Text",
        status=status,
        description=f"{missing_count} of {total} images are missing alt text.",
        affected_element=sample_snippets + more_note,
        recommendation="Add descriptive alt text to every meaningful image. Use alt=\"\" only for purely decorative images.",
    )