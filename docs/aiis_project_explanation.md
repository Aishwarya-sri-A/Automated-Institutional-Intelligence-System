# Automated Institutional Intelligence System (AIIS) — Detailed Technical Explanation

The **Automated Institutional Intelligence System (AIIS)** is a full-stack, AI-powered web platform designed to automate the collection, extraction, analysis, and visualization of structured intelligence from educational institutions. The platform specifically targets colleges in Tamil Nadu, extracting academic departments, faculty directories, and placement contacts, and evaluating their digital footprint using a hybrid classification system.

---

## 🌟 Project Purpose & Core Value ("What is its Use?")

Educational and placement outreach is traditionally a manual, time-consuming process. AIIS serves as a **strategic intelligence bridge** by transforming messy, unstructured institutional websites into a clean, searchable, and structured database of verified contact points and digital transparency insights.

### Primary Use Cases:
1. **Targeted Recruitment & Outreach**: Instantly fetch direct emails, designations, and contact numbers of computer-science and engineering faculty members and placement officers for academic or industry collaborations.
2. **Digital Transparency Benchmarking**: Benchmark educational institutions based on how transparently and comprehensively they publish their academic data.
3. **Engagement Prioritization**: Determine which institutions have high digital maturity and active infrastructure, allowing coordinators to prioritize outreach targets (High, Medium, Low priority) effectively.
4. **Data Normalization & Audit Trail**: Provide a central repository that cleans and tracks scraping attempts, ensuring records are kept fresh and deduplicated.

---

## 🏗️ 3-Layer System Architecture

AIIS is structured as a pipeline organized into three logical tiers:

```mermaid
graph TD
    subgraph Layer 1: Acquisition
        A[User Input] -->|Manual URL / CSV Upload| B[Institution Onboarding]
        B -->|Manifest Routing| C[Crawler Dispatch]
    end

    subgraph Layer 2: Processing
        C --> D[Controlled Crawler & Noise Filter]
        D -->|Extraction Pipeline| E[Dual-Strategy Extractor: BS4 / Gemini AI]
        E -->|Memory & DB Deduplication| F[Data Cleaning & Normalization]
    end

    subgraph Layer 3: Utilization
        F -->|ORM Persistence| G[MySQL 8.x Relational Storage]
        G --> H[Hybrid Intelligence Scoring Engine]
        H -->|Rule-Based / Random Forest Classifier| I[Maturity & Priority Classification]
        I --> J[Analytics Dashboard & Scrape Monitor]
    end
    
    style A fill:#eef6f0,stroke:#1a4d3a,stroke-width:2px
    style E fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px
    style H fill:#ede9fe,stroke:#6d28d9,stroke-width:2px
    style J fill:#fef9c3,stroke:#92400e,stroke-width:2px
```

### 1. Acquisition Layer
Handles the onboarding of target colleges. Administrators specify the college URL and basic name, which is queued for processing.
- **Manifest Routing**: Inspects the target domain. If the domain is recognized as a complex, highly nested, or single-page application (SPA) site, it routes the target to specialized high-fidelity scraping rules. Otherwise, it delegates it to the generic heuristic crawler.

### 2. Processing Layer
Handles website navigation and content extraction.
- **Controlled Crawler**: Navigates the target site while avoiding resource-heavy page elements (galleries, tenders, login forms, etc.) using key-based filters.
- **Dual-Strategy Extraction**: Attempts to parse the DOM tree directly to extract department listings and faculty tables. For complex or unformatted text blocks, it employs a **Generative AI (Gemini)** fallback module to structure names, designations, and emails.
- **Data Normalization**: Clean parsed emails and phone numbers, standardizes naming structures, and removes duplicate records before database commit.

### 3. Utilization Layer
Persists data and derives business value from it.
- **Relational MySQL Database**: Retains clear relationships between Institutions, Departments, Faculty, and Scrape history.
- **Hybrid Intelligence & Classification**: Automatically runs evaluations to generate numeric transparency scores (0–100) and predicts digital maturity levels.
- **Visual Analytics Dashboard**: A premium sidebar-driven admin interface that allows administrators to query, filter, search, and monitor ongoing background operations.

---

## 🎯 Target Domain
The current implementation is optimized for the **Tamil Nadu educational landscape**, covering 17+ districts and specializing in Engineering and Arts & Science colleges.

---

## 🧩 Detailed Module-by-Module Breakdown

The platform is built on 8 functional modules:

### **Module 1 — Authentication & Access Control**
The system implements a secure **2-Tier Role-Based Access Control (RBAC)** built on top of Django's authentication framework:
*   **Main Admin**: Has complete read/write access. Main Admins can add and remove institutions, trigger scrapes, manage user accounts, and configure system settings.
*   **Viewer**: Has read-only access. Viewers can navigate the dashboard, view individual institution details, and browse harvested faculty directories, but cannot initiate actions or alter data.

### **Module 2 — Institution Input Management**
Allows onboarding institutions through two distinct routes:
1.  **Manual Entry**: Inputting a single college name and URL. The URL is verified and checked against the database to prevent duplicates.
2.  **CSV Import**: Batch importing institutions using a CSV file containing columns for `college_name` and `college_url`. The system processes rows dynamically and presents a result summary highlighting records added and skipped.

### **Module 3 — Controlled Web Crawling**
A keyword-guided crawler designed to map site navigation.
*   **Background Execution**: To keep the interface responsive, scraping runs on a background daemon thread (`threading.Thread(daemon=True)`) triggered via non-blocking AJAX.
*   **Noise Filtering**: Prevents crawling of irrelevant pages by matching URLs against a keyword blacklist (e.g., `gallery`, `exam`, `admission`, `tender`, `sports`, `hostel`, `canteen`).
*   **Navigation Mapping**: Scans the homepage and matches links against targeted keywords (e.g., `academics`, `faculty`, `placement`, `contact`) to build a roadmap of pages to crawl.

### **Module 4 — Structured Data Extraction**
Parses the targeted web pages to harvest contacts and structural information.
*   **Mailto Link Mining**: Locates email hyperlinks (`href="mailto:..."`) and extracts nearby labels to resolve name mappings.
*   **Gemini AI Parsing**: If the page layout is non-standard, raw text content is routed to the Gemini AI API, which returns a structured JSON payload of faculty names, designations, qualifications, and emails.
*   **District Detection**: Analyzes the page content to detect references to 17 primary districts in Tamil Nadu (e.g., Chennai, Coimbatore, Madurai).

### **Module 5 — Data Cleaning & Normalization**
Prepares harvested data for persistence:
*   **Deduplication**: Filters faculty contacts by email address.
*   **String Formatting**: Strips common honorific prefixes (Dr., Mr., Ms., Prof.) and cleans designations and qualifications into standard text formats.
*   **Indian Phone Formatting**: Sanitizes and normalizes phone numbers against standard Indian 10-digit formats.

### **Module 6 — Database Management**
Manages database operations natively via the Django ORM. The relational schema consists of six key tables:
*   `UserProfile` (extends `auth_user` with roles and system configurations)
*   `Institution` (the master table tracking domain details, scores, priority, and metadata)
*   `Department` (stores departments mapped to their parent institutions)
*   `FacultyContact` (persists individual faculty profiles, qualifications, and contact details)
*   `PlacementOfficer` (stores placement coordinators mapped to institutions)
*   `ScrapeJob` (retains a persistent audit log of every background scraper run)

### **Module 7 — Rule-Based Intelligence & Priority Classification**
Automatically runs analysis on newly gathered data using a dual-mode engine:
1.  **Category Detection**: Votes on department names using keyword indicators (e.g., `cse`, `b.tech` for Engineering vs. `bca`, `m.sc` for Arts & Science) to auto-classify the college type.
2.  **Weighted Scoring (0–100 Points)**: Scores are computed dynamically based on:
    *   *Faculty Transparency*: Up to 30 points (based on faculty count thresholds).
    *   *Department Structure*: Up to 20 points (based on department count thresholds).
    *   *Placement/Industry Visibility*: Up to 30 points (checks if a placement officer is present).
    *   *Data Freshness*: Up to 20 points (tracks the recency of the last update).
3.  **Classification Engine**:
    *   **Fixed-Threshold Rules (Rule-Based)**: Directly maps scores (>=71 = High, >=41 = Medium, <=40 = Low) to maturity and priority.
    *   **Random Forest Classifier (ML-Model)**: Uses a trained Random Forest model (`trained_maturity_model.joblib`) to predict the maturity level from `dept_count` and `faculty_count` inputs.

### **Module 8 — Admin Dashboard & Visualization**
Presents the collected intelligence via a premium, responsive UI:
*   **Interactive Cards**: Visualizes institutions with maturity badges, priorities, and scores.
*   **Live Scraping Monitor**: Employs JavaScript polling to fetch real-time logs from the background thread, showing active crawler progress directly on the dashboard.
*   **Explainable Analytics**: Pulls the `score_breakdown` JSON field to show users a detailed breakdown of how each institution's transparency score was calculated.

---

## 🛠️ Complete Technical Stack

| Category | Technology / Package | Role in Project |
| :--- | :--- | :--- |
| **Runtime & Framework** | Python 3.13.2 · Django 5.1.6 | Core platform server and environment |
| **Database & ORM** | MySQL 8.x · `mysqlclient` · Django ORM | Relational storage, C-extension connection |
| **Scraping & Crawling** | `requests` · `beautifulsoup4` · `lxml` | HTTP request management, DOM node parsing |
| **Generative AI** | `google-generativeai` (Gemini API) | Fallback AI-based text-to-JSON extraction |
| **Machine Learning** | `scikit-learn` (Random Forest) · `pandas` | Dynamics training and maturity prediction |
| **Visualization** | `matplotlib` · `seaborn` | Generates ML confusion matrix accuracy charts |
| **Security** | Django CSRF · Middleware Stack | CSRF tokens, session control, clickjacking defenses |
| **Frontend** | Vanilla HTML5 · Vanilla CSS · Vanilla JS (ES6) | Responsive dashboard interface, AJAX forms, JS filtering |
