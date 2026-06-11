# AIIS Common Scraping Concept: Technical Documentation

## 🧬 The "Universal Agent" Approach
Unlike basic scrapers that target one website's HTML, the AIIS engine uses **Semantic Patterns** to handle 500+ diverse college websites.

### 1. Anchor-Based Extraction
The system identifies **Digital Anchors** (Emails, Phones, Pincodes) and searches the surrounding HTML context for human names. This makes it immune to changes in website design.

### 2. Designation Priority Algorithm
It ranks staff members based on academic hierarchy:
- HOD / Head: 100 pts
- Principal: 90 pts
- Professor: 70 pts
The system automatically sorts and returns the **Top 3** highest-ranking individuals found.

### 3. Smart District Identification
Using **Pincode Proximity Detection**, the system identifies the 6-digit Pincode (TN specific: 6xxxxxx) and extracts the district mentioned next to it. This eliminates the common "Chennai bias" where satellite office addresses are picked up incorrectly.

### 4. Hybrid Execution Mode
- **Fast Mode (Requests):** For 80% of static sites.
- **Advanced Mode (Playwright):** For JS-heavy sites or portals with pop-up ads.
