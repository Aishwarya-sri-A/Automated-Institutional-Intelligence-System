# AIIS: Implementation Plan & Project Roadmap (MCA Final Year Project)

## 📁 Project Overview
**Automated Institutional Intelligence System (AIIS)** is a deterministic reconnaissance platform designed to scan, classify, and analyze educational institutions in Tamil Nadu.

---

## 🛠️ Module-wise Implementation

### Module 1: Auth & RBAC
- Django-based secure login.
- `UserProfile` model for managing access levels.

### Module 2: Institution Input
- Single URL input.
- CSV Bulk Upload for district-wide scanning.

### Module 3: Guided Scraper (Common Engine)
- **Concept:** Anchor-based discovery (Email-First).
- **Technology:** Python `BeautifulSoup` + `Playwright` fallback.
- **Feature:** Deep-link navigation for hidden faculty menus.

### Module 4: Structured Extraction
- **Faculty:** Picks **Top 3** senior staff (HOD > Professor).
- **Placement:** Vertical profile extraction for TPOs.
- **Departments:** Specifically filters for Computer Science related courses.

### Module 5: Data Cleaning (Module 5)
- **Name Normalization:** Strips suffixes like Ph.D/M.E.
- **District Detection:** Uses **6-digit Pincode proximity** to avoid 'Chennai bias'.

### Module 6: MySQL Persistence
- Relational schema optimized for performance.
- Atomic updates (Refreshes data without duplication).

### Module 7: Rule-Based Intelligence
- **Category Detection:** Degree-based (B.E vs B.Sc) classification.
- **Maturity Score:** 0-100 logic using Placement, Faculty, and Freshness.
- **Explainability:** Stores score breakdown in JSON.

### Module 8: Admin Dashboard
- Visual representation of Digital Maturity.
- Drill-down views for each institution.
