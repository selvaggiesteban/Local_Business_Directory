# 🚀 SKILL: Marketing Automation & Omnichannel Orchestration

This document defines the technical intelligence for omnichannel campaign execution and lead management within the **SADD** ecosystem.

## 🎯 Objective
Orchestrate massive outbound through various channels (Email, Facebook, LinkedIn, Messenger, etc.) with a focus on human-like behavior, high-quality data, and conversion.

## 🏗️ Software Inventory (Location: `scripts/`)

### 📧 Email Marketing Suite
*   **`e-mail.py`**: Unified Super-Script for the entire email suite. Handles validation, SMTP sending, IMAP synchronization, and form automation. (Location: `scripts/e-mail.py`)
*   **Modes:**
    *   `--mode validate`: DNS/MX validation for lead quality.
    *   `--mode run`: Core SMTP sending with human warm-up.
    *   `--mode sync`: IMAP auditing and history reconstruction.
    *   `--mode forms`: Web contact form automation.

### 📱 Social Media RPA
*   **`facebook.py`**: Automated group posting with detection bypass. (Location: `scripts/facebook.py`)
*   **`linkedin.py`**: Automated LinkedIn prospecting and message analysis. (Location: `scripts/linkedin.py`)
*   **`messenger.py`**: Automated Messenger chat management. (Location: `scripts/messenger.py`)
*   **`instagram.py`**: Automated Instagram prospecting. (Location: `scripts/instagram.py`)
*   **`whatsapp.py`**: Automated WhatsApp communication. (Location: `scripts/whatsapp.py`)

### 📊 Reporting & Analytics
*   **`crm_dashboard.py`**: Generates and deploys the interactive CRM dashboard. (Location: `scripts/crm_dashboard.py`)

## 🚀 Execution Protocol
1.  **Lead Validation:** `python scripts/e-mail.py --mode validate`.
2.  **Campaign Launch:** `python scripts/e-mail.py --mode run`.
3.  **Audit & Monitoring:** `python scripts/e-mail.py --mode sync`.
4.  **Reporting:** `python scripts/crm_dashboard.py`.

---
**Developed by:** Esteban Selvaggi | [selvaggiesteban.dev](https://selvaggiesteban.dev)
**Version:** 2026.05.20 | **Engineering Excellence**
