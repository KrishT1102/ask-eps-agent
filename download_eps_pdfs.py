from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen

OUT_DIR = Path("data/pdfs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Paste the webpage URL for each document here.
DOC_PAGES = {
    "student_handbook.pdf": "https://www.everettsd.org/students/student-handbook",
    "athletics_or_eligibility.pdf": "https://www.everettsd.org/athletics",
    "school_calendar.pdf": "https://www.everettsd.org/district-calendar",
    "free_reduced_meal_application.pdf": "https://www.everettsd.org/food-nutrition-services/child-nutrition-eligibility-and-education-benefit-application",
    "school_board_policy.pdf": "https://www.everettsd.org/about-us/school-board",
    "EPS-HS Course Catalog Book Document 2026-27.pdf": "https://docushare.everett.k12.wa.us/docushare/dsweb/Get/Document-122713/EPS-HS%20Course%20Catalog%20Book%20Document%202026-27.pdf",
}

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
PDF_HREF_RE = re.compile(r'href=["\']([^"\']+\.pdf(?:\?[^"\']*)?)["\']', re.IGNORECASE)


def fetch_bytes(url: str) -> bytes:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=30) as response:
        return response.read()


def find_pdf_url(page_url: str, html_bytes: bytes) -> str:
    text = html_bytes.decode("utf-8", errors="ignore")
    matches = PDF_HREF_RE.findall(text)
    if not matches:
        raise ValueError(f"No PDF links found on page: {page_url}")

    # Pick the first discovered PDF link and resolve relative URLs.
    return urljoin(page_url, matches[0])


def download_pdf(target_name: str, source_url: str) -> None:
    output_path = OUT_DIR / target_name
    data = fetch_bytes(source_url)
    output_path.write_bytes(data)
    print(f"Saved {output_path} ({len(data):,} bytes)")


def main() -> None:
    missing = [name for name, url in DOC_PAGES.items() if not url.strip()]
    if missing:
        print("Add webpage URLs in DOC_PAGES before running.")
        print("Missing:")
        for name in missing:
            print(f"  - {name}")
        return

    for filename, page_url in DOC_PAGES.items():
        page_url = page_url.strip()
        print(f"\nProcessing {filename}")

        if page_url.lower().endswith(".pdf"):
            pdf_url = page_url
        else:
            html = fetch_bytes(page_url)
            pdf_url = find_pdf_url(page_url, html)

        print(f"PDF URL: {pdf_url}")
        download_pdf(filename, pdf_url)

    print("\nDone. PDFs are in data/pdfs")


if __name__ == "__main__":
    main()
