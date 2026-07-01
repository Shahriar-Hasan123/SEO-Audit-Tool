from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def fetch_rendered_html(url, timeout_ms=20000):
    """
    Launches a headless browser, loads the given URL, waits for the page
    to finish rendering (including JS-injected content), and returns the
    final HTML.

    Returns a tuple: (html_content, error_message)
    Exactly one of these will be None/empty depending on success or failure.
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(url, timeout=timeout_ms, wait_until="networkidle")
            html = page.content()
            browser.close()
            return html, None
    except PlaywrightTimeoutError:
        return None, "The page took too long to load."
    except Exception as e:
        # Catches DNS failures, invalid URLs, connection refused, etc.
        return None, f"Could not load the page: {str(e)}"