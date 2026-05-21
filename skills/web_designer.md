# 🎨 SKILL: Web Design & Conversion Layer

This document defines the technical intelligence for creating high-conversion digital assets and CRM dashboards within the **SADD** ecosystem.

## 🎯 Objective
Translate commercial goals into functional user interfaces, landing pages, and real-time analytical dashboards for tracking business performance.

## 🏗️ Software Inventory (Location: `scripts/`)

### 📊 CRM & Financial Reporting
*   **`crm_dashboard.py`**: Core engine for generating and deploying the unified prospections and financial dashboard. (Location: `scripts/crm_dashboard.py`)

### 📝 Conversion Assets
*   **`landing_page.py`**: Automated creation of optimized landing pages for paid traffic campaigns. (Location: `scripts/landing_page.py`)

## 🚀 Operation Guide

### For Prospections & Finance Tracking:
1.  Run the generator: `python scripts/crm_dashboard.py`.
2.  Deploy to production: `python scripts/crm_dashboard.py --deploy`.

### For Paid Traffic Campaigns:
1.  Define the offer in a CSV file within `data/inputs/`.
2.  Run: `python scripts/landing_page.py --csv <path_to_csv>`.

---
**Developed by:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Version:** 2026.05.20 | **Engineering Excellence**
