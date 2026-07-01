import json
import os
import shutil
import subprocess
from playwright.sync_api import sync_playwright

LIGHTHOUSE_TIMEOUT_SECONDS = 90


def _get_chromium_executable_path():
    """
    Reuses the Chromium binary Playwright already installed (Feature 3),
    instead of requiring a separate Chrome install just for Lighthouse.
    """
    with sync_playwright() as p:
        return p.chromium.executable_path


def run_lighthouse_audit(url):
    """
    Runs Lighthouse via subprocess and parses its JSON output.

    Returns a tuple: (scores_dict_or_None, error_message_or_None)
    scores_dict keys: performance, accessibility, best_practices, seo
    (each an int 0-100).
    """
    lighthouse_path = shutil.which("lighthouse")
    if not lighthouse_path:
        return None, "Lighthouse CLI is not installed or not found in PATH."

    chrome_path = _get_chromium_executable_path()

    command = [
        lighthouse_path,
        url,
        "--output=json",
        "--output-path=stdout",
        "--chrome-flags=--headless --no-sandbox",
        "--only-categories=performance,accessibility,best-practices,seo",
        "--quiet",
    ]

    env = {**os.environ, "CHROME_PATH": chrome_path}

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=LIGHTHOUSE_TIMEOUT_SECONDS,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return None, "Lighthouse audit timed out."
    except Exception as e:
        return None, f"Failed to run Lighthouse: {str(e)}"

    if result.returncode != 0:
        return None, f"Lighthouse exited with an error: {result.stderr.strip()[:300]}"

    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None, "Could not parse Lighthouse output as JSON."

    categories = report.get("categories", {})
    try:
        scores = {
            "performance": round(categories["performance"]["score"] * 100),
            "accessibility": round(categories["accessibility"]["score"] * 100),
            "best_practices": round(categories["best-practices"]["score"] * 100),
            "seo": round(categories["seo"]["score"] * 100),
        }
    except (KeyError, TypeError):
        return None, "Lighthouse report was missing expected category scores."

    return scores, None
