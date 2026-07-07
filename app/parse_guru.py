import argparse
import time
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

from db import *
from common import job_exist

from sqlalchemy.orm import sessionmaker

parser = argparse.ArgumentParser()
parser.add_argument('-q', '--quiet', action='store_true', help='Suppress output')
args = parser.parse_args()

Session = sessionmaker(bind=engine)
session = Session()

GURU_BASE = "https://www.guru.com"

# webdev and webdis are not mapped: guru.com has no dedicated subcategory URLs.
# programming-development jobs are routed to 'dev'; design-art jobs to 'design'.
# writing-translation covers both writing and translation — use 'writing' only;
# translation subscribers should also subscribe to 'writing' for guru.com coverage.
GURU_CATEGORY_URLS = {
    "dev":     ["https://www.guru.com/d/jobs/c/programming-development/"],
    "design":  ["https://www.guru.com/d/jobs/c/design-art/"],
    "writing": ["https://www.guru.com/d/jobs/c/writing-translation/"],
    "admin":   ["https://www.guru.com/d/jobs/c/administrative-secretarial/"],
}


def parse_guru_category(url, category):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, wait_until="networkidle", timeout=30000)

            html = page.content()
            browser.close()

        soup = BeautifulSoup(html, 'html.parser')
        job_cards = soup.find_all('div', class_='jobRecord')

        if not job_cards:
            if not args.quiet:
                print(f"[guru/{category}] No jobs found: {url}")
            return

        if not args.quiet:
            print(f"[guru/{category}] Found {len(job_cards)} jobs on page")

        for job in job_cards:
            title_tag = job.find('h2', class_='jobRecord__title')
            if not title_tag:
                continue
            a = title_tag.find('a')
            if not a:
                continue

            title = a.get_text(strip=True)
            raw_href = a.get('href', '')
            clean_href = urlparse(raw_href).path
            link = GURU_BASE + clean_href

            if job_exist(link):
                continue

            budget_div = job.find('div', class_='jobRecord__budget')
            price = budget_div.get_text(strip=True) if budget_div else None

            desc_p = job.find('p', class_='jobRecord__desc')
            description = desc_p.get_text(strip=True) if desc_p else ''

            job_row = Job(
                title=title,
                date=datetime.now(),
                price=price,
                url=link,
                category=category,
                parse_date=datetime.now(),
                description=description,
            )
            session.add(job_row)
            session.commit()

            if not args.quiet:
                print(f"  + {title} | {price} | {link}")

    except TimeoutError as e:
        if not args.quiet:
            print(f"[guru/{category}] Timeout: {e}")
    except Exception as e:
        if not args.quiet:
            print(f"[guru/{category}] Error: {e}")
        session.rollback()


if __name__ == "__main__":
    for category, urls in GURU_CATEGORY_URLS.items():
        for url in urls:
            parse_guru_category(url, category)
            time.sleep(1)
