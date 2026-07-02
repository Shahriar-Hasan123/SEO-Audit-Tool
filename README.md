# SEO Audit Tool

A full-stack web application that analyzes any public webpage for SEO health and presents the results in a visual, actionable dashboard. Built this project to demonstrate practical full-stack, browser automation, and third-party tool integration skills.

Users submit a URL, the tool renders and inspects the live page, runs a Google Lighthouse audit, and returns a structured report with pass/warning/fail indicators, affected elements, and concrete recommendations for every check.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Running the Application](#running-the-application)
- [SEO Checks Performed](#seo-checks-performed)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [License](#license)

---

## Features

- **URL submission with live rendering** — pages are loaded through a real headless browser (Playwright), so JavaScript-injected SEO tags are captured, not just static HTML.
- **Google Lighthouse integration** — SEO, Performance, Accessibility, and Best Practices scores, generated via subprocess and visualized as speedometer-style gauges.
- **12+ SEO checks** across title/meta tags, social sharing tags, headings, images, structured data, and links — each with a pass/warning/fail status, a description of what was found, the affected HTML element, and a specific recommendation.
- **Broken link detection** — a sample of internal and external links is checked concurrently for dead or blocked responses.
- **Collapsible, grouped results UI** — checks are organized into logical sections with per-section pass/warning/fail counts.
- **Audit history** — every audit is persisted and browsable in a paginated history table.
- **PDF report export** — a print-friendly report can be downloaded for any completed audit.
- **Fully responsive UI** — built with Bootstrap, tested across mobile, tablet, and desktop breakpoints.
- **Honest failure handling** — non-HTML responses, unreachable pages, and failed Lighthouse runs are reported explicitly; no check result is ever fabricated or silently hidden.

---

## Tech Stack

| Layer               | Technology                                      |
|----------------------|--------------------------------------------------|
| Backend framework    | Django 6                                         |
| Page rendering       | Playwright (Python, sync API)                    |
| Performance/SEO scoring | Google Lighthouse CLI (invoked via subprocess) |
| HTML parsing         | BeautifulSoup4 + lxml                            |
| PDF generation       | WeasyPrint                                       |
| Frontend             | Django Templates, Bootstrap 5, Bootstrap Icons   |
| Data visualization   | Chart.js (gauge charts, links bar chart)         |
| Database             | SQLite                                           |
| Broken link checking | `requests` (concurrent via `ThreadPoolExecutor`) |

---

## Architecture Overview

The application follows a **thin views, fat services** pattern rather than putting business logic directly in Django views:

```
Request → View → Service Layer → Response
                    │
                    ├── renderer.py        (Playwright: fetch rendered HTML)
                    ├── analyzer.py        (orchestrates all SEO checks)
                    ├── checks/*.py        (one file per check category)
                    ├── lighthouse.py      (subprocess: run Lighthouse CLI)
                    └── pdf_generator.py   (WeasyPrint: render PDF report)
```

Every individual check returns a shared `CheckResult` object (`name`, `status`, `description`, `affected_element`, `recommendation`), so the results template only needs to understand one data shape regardless of which of the 12+ checks produced it. This made it possible to add new check categories over time without touching the rendering layer.

Audit results (rendered HTML, parsed SEO findings, link data, Lighthouse scores) are computed once at submission time and persisted as JSON on the `Audit` model — nothing is recomputed on each page view.

---

## Project Structure

```
seo-audit-tool/
├── manage.py
├── requirements.txt
├── .env.example
├── config/                      # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── templates/                   # Project-level templates
│   ├── 404.html
│   ├── 500.html
│   └── audits/
│       ├── base.html
│       ├── home.html
│       ├── results.html
│       ├── history.html
│       └── pdf_report.html
├── static/
│   └── audits/
│       └── js/
│           └── gauges.js
└── audits/                      # Main application
    ├── models.py
    ├── forms.py
    ├── views.py
    ├── urls.py
    └── services/
        ├── renderer.py           # Playwright page fetching
        ├── analyzer.py           # Check orchestration
        ├── lighthouse.py         # Lighthouse subprocess integration
        ├── pdf_generator.py      # PDF report generation
        └── checks/
            ├── base.py                    # CheckResult, Status
            ├── meta_checks.py             # Title, meta description, canonical, robots
            ├── heading_checks.py          # H1, heading hierarchy
            ├── image_checks.py            # Image alt text
            ├── social_checks.py           # Open Graph, Twitter Card
            ├── structured_data_checks.py  # Schema.org / JSON-LD
            ├── link_checks.py             # Internal/external link extraction
            └── broken_link_checks.py      # Broken link detection
```

---

## Prerequisites

- Python 3.10+
- Node.js 18+ and npm (required for the Lighthouse CLI)
- No system administrator (sudo) access required — all dependencies install into user-level locations (Python virtual environment, Playwright's cache directory, npm's global prefix).

---

## Installation

**1. Clone the repository and create a virtual environment**

```bash
git clone https://github.com/Shahriar-Hasan123/SEO-Audit-Tool.git
cd SEO-Audit-Tool
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

**2. Install Python dependencies**

```bash
pip install -r requirements.txt
```

**3. Install Playwright's browser binary**

```bash
playwright install chromium
```

**4. Install the Lighthouse CLI**

```bash
npm install -g lighthouse
```

Verify installation:

```bash
lighthouse --version
```

**5. Configure environment variables**

```bash
cp .env.example .env
```

**6. Apply database migrations**

```bash
python manage.py migrate
```

---

## Environment Variables

| Variable      | Description                              | Example                  |
|---------------|-------------------------------------------|---------------------------|
| `DEBUG`       | Enables Django debug mode                 | `True`                    |
| `SECRET_KEY`  | Django cryptographic signing key          | `change-me-in-production` |

---

## Running the Application

```bash
python manage.py runserver
```

Visit `http://localhost:8000` in your browser.

> **Note:** A single audit runs a headless browser fetch, up to 12+ HTML-based checks, a concurrent broken-link scan, and a full Lighthouse audit in sequence. Expect roughly 20–45 seconds per submission, depending on the target page's size and responsiveness.

---

## SEO Checks Performed

| Section              | Checks                                                                 |
|------------------------|-------------------------------------------------------------------------|
| Title & Meta Tags     | Page title, meta description, canonical link, robots meta tag          |
| Social Media Tags     | Open Graph tags, Twitter Card tags (with OG fallback awareness)        |
| Headings & Images     | H1 presence/uniqueness, heading hierarchy, image alt text coverage     |
| Structured Data       | Schema.org JSON-LD presence and validity                               |
| Links                 | Internal link count, external link count, broken link detection       |
| Lighthouse Scores     | SEO, Performance, Accessibility, Best Practices (0–100)                |

Each individual check reports:
- A **pass / warning / fail** status
- A **description** of what was actually found on the page
- The **affected element** (exact tag, attribute, or code snippet where applicable)
- A **specific, actionable recommendation** for how to fix the issue

No check result is hardcoded or simulated — every result is derived from live analysis of the submitted URL.

---

## Known Limitations

- **Structured data parsing is scoped to JSON-LD.** Microdata and RDFa formats are not parsed, in line with Google's own recommended format.
- **Broken link checking uses a capped sample** (20 internal + 20 external links per audit) rather than testing every link on the page, to keep audit time reasonable. This is disclosed explicitly in the check's result text.
- **Sites with aggressive bot/TLS fingerprint protection** (e.g., some social platforms and CDN-protected domains) may block automated link checks even with browser-realistic headers. These are reported as a distinct "blocked/unverified" state rather than being falsely marked as broken.
- **Lighthouse audits add meaningful time** to each submission (15–30 seconds). The current implementation runs synchronously within the request/response cycle.
- **PDF reports display Lighthouse scores as styled numbers, not gauge charts**, since Chart.js canvases cannot render inside a headless HTML-to-PDF conversion.

