from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def fetch_rendered_html(url, timeout_ms=30000, post_load_wait_ms=2000):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            try:
                response = page.goto(url, timeout=timeout_ms, wait_until="load")
            except PlaywrightTimeoutError:
                response = page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")

            # Reject non-HTML responses (PDFs, images, raw JSON, etc.) —
            # running SEO checks against these would produce misleading
            # or nonsensical results rather than an honest failure.
            content_type = response.headers.get("content-type", "") if response else ""
            if response and "text/html" not in content_type:
                browser.close()
                return None, f"This URL did not return an HTML page (content type: {content_type or 'unknown'})."

            page.wait_for_timeout(post_load_wait_ms)
            html = page.content()
            browser.close()
            return html, None
    except PlaywrightTimeoutError:
        return None, "The page took too long to load."
    except Exception as e:
        return None, f"Could not load the page: {str(e)}"