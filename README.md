# FYP-ScrapingModule

Scraping component of **Career Connects**, our Bachelor’s final-year project at FAST–NUCES (BSCS). **Career Connects was a group project (three students).** This repository contains the job-data collection pipeline I developed; other services (frontend, user module, etc.) live in separate private repositories owned by the team.

Full system design, methodology, and evaluation are in the project report:  
**[Career Connects – project report (PDF)](https://drive.google.com/file/d/1lyYOvJPhEEHjgJ3zj5fq09hOZNp9y8Kq/view?usp=sharing)**

## Overview

This module collects job postings from multiple company career pages on a recurring schedule. It extracts structured fields (title, location, description, links, etc.), appends results with collection timestamps, and stores **historical snapshots in CSV** for downstream analytics and machine-learning (trend classification and job recommendations) on the main platform.

## Scope

- Targeted scraping from **~10 company career sites**
- **Per-site extractors** (site-specific HTML structure and selectors)
- **Scheduled weekly runs** to capture new and updated postings
- **Historical storage** for time-series analysis of hiring and technology trends

## Tech stack

| Tool | Role |
|------|------|
| [Scrapy](https://scrapy.org/) | Crawling and spider framework |
| [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) | HTML parsing where needed |
| [Playwright](https://playwright.dev/python/) | Dynamic pages and browser automation |
| Python | Orchestration and site-specific scripts |

## Repository layout (typical)

```
├── spiders/              # Scrapy spiders (per employer where applicable)
├── scripts/              # Standalone site-specific scrapers
├── data/                 # CSV outputs (historical runs; may be gitignored)
├── requirements.txt
└── README.md
```

Adjust paths to match your actual tree.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Playwright browsers (if used)
playwright install
```

Configure any required environment variables or paths (see `settings.py` / local docs in the repo).

## Usage

Run the scheduler or individual jobs as documented in your project (examples):

```bash
# Example: run a specific site script
python scripts/scrape_<company>.py

# Example: Scrapy spider
scrapy crawl <spider_name>
```

Outputs are written to CSV with metadata such as **company**, **collection date**, and **source URL** for use by the Career Connects backend and analytics jobs.

## My role in the group project

- Designed and implemented this scraping pipeline
- Built ML-based job trend classification and a RAG job recommender (other repos / platform)
- Authored the full project report (link above)

## License & attribution

Academic final-year project. Please do not reuse commercially without permission. When citing, refer to **Career Connects** and the linked report.
