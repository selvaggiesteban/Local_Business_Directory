# SADD: Subagent-Driven Development Framework

SADD is a modular, model-agnostic operating system for AI agents. It enforces a strict separation between Agent Definitions (Skills) and Execution Logic (Scripts).

## 🟢 Core Architecture

- **`core/`**: The fundamental engine providing centralized configuration, security, and the BaseBot class for all autonomous operations.
- **`data/`**: A secured repository for memory, including lead databases, raw input files, and generated business outputs.
- **`logs/`**: A centralized auditing layer that captures every execution trace and campaign event without cluttering the source code.
- **`skills/`**: High-level agent personality and capability definitions written in English for seamless Large Language Model integration.
- **`scripts/`**: A flattened suite of high-performance Python tools that handle the heavy lifting of RPA, SEO, and data analysis.

## 🔵 Agent Skills (Definitions)

- **`rpa_suite.md`**: Orchestrates omnichannel outbound campaigns across Email, Facebook, and LinkedIn with human-like behavior and conversion focus.
- **`seo_manager.md`**: Technical SEO operational intelligence for auditing websites and generating large-scale strategic content from business briefs.
- **`web_designer.md`**: Professional guidance for creating high-conversion digital assets, interactive CRM dashboards, and financial performance reports.
- **`web_scraper.md`**: Expert intelligence for molecular data extraction from industrial directories and AI-driven competitive market research analysis.

## 🟣 Master Scripts (Execution)

- **`crm_dashboard.py`**: Unified intelligence engine that generates real-time dashboards for prospections and financial data from bank and ARCA reports.
- **`e-mail.py`**: The ultimate email suite for DNS validation, staggered SMTP sending, deep IMAP synchronization, and automated web form submissions.
- **`facebook.py`**: Advanced RPA tool for automated group posting with session persistence and multi-layer bot detection bypass mechanisms.
- **`seo.py`**: Master SEO engine integrating deep technical auditing, competitor research, and Large Language Model content generation factory.
- **`ecommerce.py`**: Specialized scraper for competitive intelligence in online stores, analyzing pricing, product structures, and market positioning.
- **`kompass.py`**: Industrial-grade B2B data extraction tool designed to harvest high-quality corporate information from the Kompass global directory.
- **`yellow_pages.py`**: Automated local business directory scraper optimized for extracting leads and contact information from Yellow Pages platforms.
- **`research.py`**: AI-powered research assistant that crawls the web to generate comprehensive narrative reports and executive summaries on any niche.
- **`keywords.py`**: Intelligent keyword laboratory for generating search combinations, analyzing competition, and harvesting SERP search suggestions.
- **`landing_page.py`**: Automated factory for creating optimized, high-performance landing pages designed specifically for paid traffic and lead capture.
- **`linkedin.py`**: Autonomous prospecting bot for LinkedIn that analyzes messaging threads and identifies high-value commercial interests using AI.
- **`messenger.py`**: Automated Facebook Messenger manager that handles real-time chat interactions and extracts commercial lead data from conversations.
- **`instagram.py`**: Social selling bot for Instagram Direct that identifies real names and interest levels from chat history to feed the CRM.
- **`telegram.py`**: Strategic prospecting tool for Telegram that audits chat content to identify technical needs and commercial opportunities for conversion.
- **`trello.py`**: Workspace intelligence tool that extracts project data and ideas from Trello exports to synchronize them with the core database.
- **`whatsapp.py`**: RPA monitor for WhatsApp Web that identifies prospects from incoming messages and updates the system with verified contact identities.
- **`google_calendar.py`**: Orchestration engine for managing commercial appointments and scheduling events within the Google Calendar ecosystem safely.
- **`backup_manager.py`**: Critical utility for performing timestamped backups of the core lead database before performing mass write or update operations.
- **`check_db_state.py`**: Developer diagnostic tool that provides an instant snapshot of lead counts, processing status, and overall database health.

---
**Engineering Excellence Standard** | Developed by Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
