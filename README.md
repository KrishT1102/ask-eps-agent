# Ask EPS Agent

### AI-Powered Question Answering for Everett Public Schools

**[Try the live app here](https://askepsagent.streamlit.app/)**

Built by Krish Thammineni | Rising 11th Grade | Everett Public Schools | Summer 2026

---

## The Problem

Everett Public Schools serves 20,000+ students across 27 schools. Finding basic information - school hours, lunch menus, enrollment steps, and holiday dates - requires clicking through dozens of web pages and PDF documents.

Parents and students waste time. Simple questions go unanswered.

## My Solution

An AI agent that crawls the EPS website and PDF documents, stores the content in a vector database, and answers questions instantly with source links to the relevant official page.


## How It Works

1. **Scraper**: Fetches 20+ pages from everettsd.org automatically.
2. **PDF Extractor**: Reads school handbooks and policy documents.
3. **Cleaner**: Removes navigation noise from raw content.
4. **Chunker**: Splits content into searchable pieces.
5. **ChromaDB**: Stores chunks as vectors for semantic search.
6. **RAG Pipeline**: Finds relevant chunks, then asks Claude to answer.
7. **Streamlit UI**: Provides a chat interface with citations and source links.

## Refreshing the Knowledge Base

The deployed app does not automatically crawl EPS. To refresh its source data, run these from the project folder in an activated Python environment:

1. `python scraper.py` — fetches the configured EPS web pages.
2. `python download_eps_pdfs.py` — downloads the configured PDF files. Check that the calendar PDF is the current official version.
3. `python pdf_extractor.py` — extracts text from downloaded PDFs.
4. `python clean_data.py` and `python chunker.py` — rebuild the cleaned content and `data/chunks/all_chunks.json`.
5. Review the refreshed calendar/course content, then commit and push `data/chunks/all_chunks.json` to GitHub. Streamlit Cloud rebuilds ChromaDB from that file when the app restarts.

Run the scraper and PDF download steps periodically and whenever EPS publishes new calendars or policy documents. Check their output for failed downloads; failed sources may otherwise remain stale.

## Results

- Accuracy: 90% on the project evaluation suite.
- Knowledge base: 394 chunks from web pages and PDFs.
- Real users: [number] EPS families have used the app.
- Pitched to: Everett Public Schools district leadership.

## Tech Stack

| Tool | Purpose |
| --- | --- |
| Python | Core language |
| ChromaDB | Vector database for semantic search |
| Anthropic Claude API | AI answers with RAG |
| Streamlit | Web application interface |
| pypdf | PDF text extraction |
| BeautifulSoup | Web page scraping |
| Git/GitHub | Version control |

## What I Learned

- How RAG (Retrieval Augmented Generation) works in practice.
- The difference between keyword search and semantic search.
- How to clean and structure real-world messy data.
- Prompt engineering to improve AI accuracy.
- Deploying a live web application.
- How careful retrieval and source selection affect the reliability of an AI answer.
- How to turn feedback from real users into focused improvements.
- How to build and evaluate an AI project for a real community need.

## About the Builder

I am a rising 11th grader at Henry M. Jackson Highschool who plays basketball and loves building things. I built this because my own family struggled to find information on the EPS website. I wanted to solve a real problem in my community using the same AI techniques used by professionals at Google, Microsoft, and Anthropic.
