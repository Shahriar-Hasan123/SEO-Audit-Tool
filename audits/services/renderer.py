from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def fetch_rendered_html(url, timeout_ms=30000, post_load_wait_ms=2000):
    """
    Launches a headless browser, loads the given URL, and returns the
    fully rendered HTML (including content injected by JavaScript).

    Wait strategy:
    - "load" is used instead of "networkidle" because many real sites
      (analytics, chat widgets, ad trackers) never go fully network-idle,
      which caused "load" to be the more reliable signal.
    - A short fixed wait after "load" gives JS-injected SEO tags
      (meta tags, structured data, etc.) time to finish rendering.

    Returns a tuple: (html_content, error_message)
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            try:
                page.goto(url, timeout=timeout_ms, wait_until="load")
            except PlaywrightTimeoutError:
                # Fallback: retry with a lighter wait condition instead
                # of failing outright on slow-loading pages.
                page.goto(url, timeout=timeout_ms, wait_until="domcontentloaded")

            page.wait_for_timeout(post_load_wait_ms)
            html = page.content()
            browser.close()
            return html, None
    except PlaywrightTimeoutError:
        return None, "The page took too long to load."
    except Exception as e:
        return None, f"Could not load the page: {str(e)}"