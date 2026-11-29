from __future__ import annotations

from pathlib import Path
from urllib.request import Request, urlopen

OUT_DIR = Path("data/pdfs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

PDF_URLS = {
    "student_handbook.pdf": "https://docushare.everett.k12.wa.us/docushare/dsweb/Get/Document-23084/",
    "school_calendar.pdf": "https://docushare.everett.k12.wa.us/docushare/dsweb/Get/Document-147280/2026-27%20At-A-Glance%20Student%20Calendar%20Pending%20Approval%20ENGLISH%20(3).pdf",
    "meal_application.pdf": "https://docushare.everett.k12.wa.us/docushare/dsweb/Get/Document-147180/2026-27CEP%20CNEEB%20application%20english.pdf",
    "EPS-HS Course Catalog Book Document 2026-27.pdf": "https://docushare.everett.k12.wa.us/docushare/dsweb/Get/Document-122713/EPS-HS%20Course%20Catalog%20Book%20Document%202026-27.pdf",
}

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
def fetch_bytes(url: str) -> bytes:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=30) as response:
        return response.read()


def download_pdf(target_name: str, source_url: str) -> None:
    output_path = OUT_DIR / target_name
    data = fetch_bytes(source_url)
    if not data.startswith(b"%PDF-"):
        raise ValueError(f"The URL did not return a PDF: {source_url}")
    output_path.write_bytes(data)
    print(f"Saved {output_path} ({len(data):,} bytes)")


def main() -> None:
    for filename, pdf_url in PDF_URLS.items():
        print(f"\nProcessing {filename}")
        print(f"PDF URL: {pdf_url}")
        download_pdf(filename, pdf_url)

    print("\nDone. PDFs are in data/pdfs")


if __name__ == "__main__":
    main()
