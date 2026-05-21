# 🕵️ SKILL: Industrial Web Scraper & Market Intelligence

This document defines the technical intelligence for molecular data extraction and competitive market research within the **SADD** ecosystem.

## 🎯 Objective
Transform the open web into a structured source of leads and competitive insights through automated extraction and content analysis.

## 🏗️ Software Inventory (Location: `scripts/`)

### 🛠️ Extraction Engines
*   **`kompass.py`**: Industrial-grade scraper for B2B company data from Kompass. (Location: `scripts/kompass.py`)
*   **`yellow_pages.py`**: Automated extraction from Yellow Pages. (Location: `scripts/yellow_pages.py`)
*   **`ecommerce.py`**: Automated competitive research for online stores. (Location: `scripts/ecommerce.py`)
*   **`research.py`**: Unified AI-driven tool for deep topic research and competitor analysis. (Location: `scripts/research.py`)
*   **`keywords.py`**: Unified engine for keyword generation, concatenation, and SERP suggestion analysis. (Location: `scripts/keywords.py`)

## 🚀 Operation Guide

### For Mass Lead Prospecting:
1.  Choose the target site scraper (Kompass or Yellow Pages).
2.  Run the script (e.g., `python scripts/kompass.py`).
3.  Process results via the standard input/output directories.

### For Strategic Research:
1.  Run the assistant: `python scripts/research.py --query <TOPIC>`.
2.  Review the generated reports in `data/outputs/research/`.

### For Keyword Analysis:
1.  Run the engine: `python scripts/keywords.py --mode generate --v1 "group1" --v2 "group2"`.
2.  Use `--mode scrape` for SERP suggestions.

---
**Developed by:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Version:** 2026.05.20 | **Engineering Excellence**
