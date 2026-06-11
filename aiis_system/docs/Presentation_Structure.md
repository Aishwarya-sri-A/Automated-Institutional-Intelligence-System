# AIIS: Project Presentation (PPT) Structure

This outline is designed for your MCA Final Year Project Presentation.

## Slide 1: Project Title
- **Project Name:** Automated Institutional Intelligence System (AIIS)
- **Domain:** Web Intelligence & Reconnaissance
- **Candidate:** [Your Name]
- **Internal/External Guide:** [Names]

## Slide 2: Problem Statement
- Large number of educational institutions (500+ in TN).
- Manual data entry is slow, error-prone, and unsustainable.
- Difficulty in classifying digital maturity for strategic outreach.

## Slide 3: Proposed Solution
- A **Deterministic Reconnaissance Engine** that crawls college websites.
- **Common Scraping Concept:** One engine that works for all sites.
- **Rule-Based Intelligence:** Automated classification into Engineering/Arts.

## Slide 4: System Architecture
- **Backend:** Django 6.0, Python 3.12
- **Frontend:** Vanilla CSS (Modern Dark Theme), Chart.js
- **Database:** MySQL
- **Scraping Engine:** BeautifulSoup4 + Playwright fallback.

## Slide 5: Modules 3 & 4 (Scraping & Discovery)
- **Deep-Link Discovery:** Navigates menus (Schools/Academics).
- **Email-First Anchor:** Finds contacts first, then looks for names.
- **Designation Ranking:** Prioritizes HODs and Principals.

## Slide 6: Modules 5 & 7 (Cleaning & Intelligence)
- **Pincode Proximity:** Accurate district detection.
- **Maturity Score:** Rules for Placement visibility, Freshness, and Transparency.
- **Category Detection:** Degree-based (B.E vs B.Sc) logic.

## Slide 7: MySQL Database Structure
- Relationship between Institutions, Departments, and Faculty.
- Use of JSONField for explainable score breakdowns.

## Slide 8: Admin Dashboard Highlights
- Real-time progress tracking.
- Digital Maturity Breakdown visualization.
- Explainable scoring (Trustworthiness).

## Slide 9: Future Scope
- Automated Email outreach to HODs.
- Real-time event detection on college homepages.

## Slide 10: Thank You & Q&A
