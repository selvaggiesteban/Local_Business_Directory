# 📈 SKILL: SEO Manager & Content Factory

This document defines the technical operational intelligence for search engine optimization and large-scale strategic content generation within the **SADD** ecosystem.

## 🎯 Objective
Transform business briefs into high-performance digital assets through technical auditing, competitor research, and AI-driven content factory automation.

## 🏗️ Software Inventory (Location: `scripts/`)

### 🛠️ SEO Master Engine
*   **`seo.py`**: Unified Super-Script for technical SEO. Integrates auditing, content generation, and strategy planning. (Location: `scripts/seo.py`)
*   **Modes:**
    *   `--mode audit`: Full technical audit of a site (Headers, Metas, Images).
    *   `--mode generate`: IA-driven content creation based on keywords.
    *   `--mode new-site`: Strategic planning for new domains from a business brief.

## 🚀 Execution Protocol

### For New Sites:
1.  Prepare the business brief in the `data/inputs/` directory.
2.  Run: `python scripts/seo.py --mode new-site --brief <path_to_brief>`.

### For Existing Site Optimization:
1.  **Technical Audit:** `python scripts/seo.py --mode audit --url <URL>`.
2.  **Competitor Research:** Automated within the generate mode.
3.  **Content Production:** `python scripts/seo.py --mode generate --excel <path_to_analysis>`.

---
**Developed by:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Version:** 2026.05.20 | **Engineering Excellence**
