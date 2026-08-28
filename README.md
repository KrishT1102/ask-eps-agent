# ask-eps-agent
AI Agent that answers any question about Everett Public Schools - built with Python, RAG and Claude AI

## Problem
Parents and students click through dozens of pages on everettsd.org
to find basic information.

## Solution
Ask any question, get an instant answer with a citation to the source page.

## How it Works
Uses an AI Agent to run through the various pages throughout everett public schools website and extracts the information and stores it into a library which is then used to answer questions from the user 

Flow diagram:
Question -> ChromaDB -> Claude -> Answer

## Knowledge Base
- Web page chunks: 175
- PDF chunks: 137
- Total chunks: 312

## Accuracy
Improved from 82% to 90% by upgrading to semantic search.

## Tech Stack
- Python
- ChromaDB
- Claude AI
- RAG
