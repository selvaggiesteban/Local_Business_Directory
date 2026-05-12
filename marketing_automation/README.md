# 🛡️ Sovereign Marketing Automation

![Engineering Excellence](https://img.shields.io/badge/Engineering-Excellence-gold?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Sovereign-green?style=for-the-badge)

A high-performance software architecture designed for the massive and sovereign orchestration of Email Marketing (SMTP) and Web Prospecting (Forms) campaigns, featuring real-time data persistence and exhaustive reporting.

**Author:** Esteban Selvaggi ([https://selvaggiesteban.dev](https://selvaggiesteban.dev))

## 🏛️ System Architecture

The project operates under a **Modular Orchestration Architecture**, where the original engines are maintained as "Pure DNA" pieces from GitHub, integrated through a higher abstraction layer.

```text
marketing_automation/
├── orchestrator.py        <-- The Single Brain (Command Center)
├── .env                   <-- Master Configuration (Secrets and Lists)
├── data/                  <-- Market Intelligence (DB Persistence)
└── src/
    ├── gmail_campaigns/   <-- SMTP Engine (Original DNA)
    ├── form_tester/       <-- Web Form Engine (Original DNA)
    └── utils/             <-- Tool Workshop (DB, IMAP, Reports)
```

## 🚀 Core Components

### 🧠 Orchestrator.py
The sovereign entry point that manages dual synchronized execution.
- **Synchronization:** Runs parallel threads for SMTP and Web.
- **Concatenation:** Listens for success/failure events and updates the 170 MB database in real-time.
- **Resilience:** Handles UTF-8 encoding errors and database locks.

### 📧 SMTP Engine (gmail_campaigns)
A robust engine for staggered mailings.
- **Delay Cycle:** Dynamic human rhythm (1-10-2 min) for maximum reputation.
- **IMAP Audit:** Molecular scanning of inboxes for bounce detection and alerts.

### 🕷️ Web Form Engine (form_tester)
A next-generation hybrid crawler.
- **Technology:** Playwright + BeautifulSoup4.
- **Functionality:** Deep navigation, identification of dynamic forms, and automated submission.

## 📊 Reporting System
Consolidation of metrics in a single email at the end of the day (17:00).
- **Individual Detail:** Shipments broken down by each active Gmail account.
- **Traceability:** Unified Log attachments and a Professional PDF Report.

## 🛠️ Excellence Installation

1. **Atomic Cloning:**
   ```bash
   git clone https://github.com/selvaggiesteban/marketing_automation.git
   ```
2. **Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   playwright install chromium
   ```
3. **Sovereign Configuration:**
   Configure the `.env` file with your credentials and contact lists.

## 📅 Operational Cycle (Cronjobs)
- **00:00:** Maintenance and Backup.
- **02:00:** Pre-flight: Intelligent contact selection and connection validation.
- **07:00:** Take-off: Start of the 10-hour dual campaign.

---
**Version:** 2026.04.29 | **Engineering Excellence** | **Data Sovereignty**
