import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
import time
import logging

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# CONFIGURATION & KEYWORDS
# ─────────────────────────────────────────────────────────────

BLACKLIST_KEYWORDS = [
    "gallery",
    "event",
    "alumni",
    "exam",
    "admission",
    "library",
    "sports",
    "hostel",
    "canteen",
    "tender",
    "career",
    "job",
    "login",
    "portal",
    "circular",
    "holiday",
    "fee",
    "payment",
    "nirf",
    "naac",
    "iqac",
]

DEPT_KEYWORDS = [
    "department",
    "academics",
    "faculty",
    "teaching",
    "department-of",
    "programme",
]

RESEARCH_KEYWORDS = ["research", "publication", "scholar", "journal", "coordinator"]

PLACEMENT_KEYWORDS = [
    "placement",
    "career-cell",
    "training",
    "recruitment",
    "corporate",
    "industry-link",
]

DISTRICTS = [
    "Chennai",
    "Coimbatore",
    "Madurai",
    "Tiruchirappalli",
    "Salem",
    "Tirunelveli",
    "Vellore",
    "Erode",
    "Thoothukudi",
    "Thanjavur",
    "Dindigul",
    "Ranipet",
    "Virudhunagar",
    "Kanyakumari",
    "Kancheepuram",
    "Dharmapuri",
    "Nilgiris",
]

# ─────────────────────────────────────────────────────────────
# SPECIAL TARGETS (High-Fidelity Handlers)
# ─────────────────────────────────────────────────────────────

SPECIAL_TARGETS = {
    "svce.ac.in": {
        "dept_urls": [
            "https://www.svce.ac.in/departments/computer-science-and-engineering/"
        ],
        "faculty_urls": [
            "https://www.svce.ac.in/departments/computer-science-and-engineering/?page=people"
        ],
        "placement_urls": ["https://www.svce.ac.in/placement/?page=contact"],
        "category": "Engineering",
    },
    "srec.ac.in": {
        "dept_urls": ["https://srec.ac.in/department/cse/"],
        "faculty_urls": ["https://srec.ac.in/department/cse/faculty"],
        "placement_urls": ["https://srec.ac.in/placement/contact"],
        "category": "Engineering",
    },
    "americancollege.edu.in": {
        "dept_urls": ["https://americancollege.edu.in/departments-2/computer-science/"],
        "faculty_urls": [
            "https://americancollege.edu.in/departments-2/computer-science/b-sc-computer-science-2/faculty/"
        ],
        "placement_urls": ["https://americancollege.edu.in/campus-2/placement-centre/"],
        "category": "Arts_and_Science",
    },
    "sjctni.edu": {
        "dept_urls": ["https://sjctni.edu/Department/hishome.jsp?deptCode=CS&id=10"],
        "faculty_urls": [
            "https://sjctni.edu/Department/hishome.jsp?deptCode=CS&id=10"
        ],  # Faculty is nested or linked here
        "placement_urls": ["https://sjctni.edu/placement.jsp?p=Contacts"],
        "category": "Arts_and_Science",
    },
    "loyolacollege.edu": {
        "dept_urls": ["https://www.loyolacollege.edu/computer-science/"],
        "faculty_urls": ["https://www.loyolacollege.edu/computer-science/faculty"],
        "placement_urls": ["https://www.loyolacollege.edu/placement/contact"],
        "category": "Arts_and_Science",
    },
    "gacnandanam.com": {
        "dept_urls": ["https://gacnandanam.com/computer-science/"],
        "faculty_urls": ["https://gacnandanam.com/computer-science-faculty/"],
        "placement_urls": ["https://gacnandanam.com/contact-us/"],
        "category": "Arts_and_Science",
    },
}


# ─────────────────────────────────────────────────────────────
# CORE UTILITIES
# ─────────────────────────────────────────────────────────────


class ScrapeSession:
    """Tracks state for a single college scrape to prevent infinite loops."""

    def __init__(self):
        self.visited_urls = set()
        self.departments_harvested = False
        self.found_general_contacts = False

    def should_visit(self, url):
        if url in self.visited_urls:
            return False
        self.visited_urls.add(url)
        return True


def normalize_url(base_url, link):
    """Joins relative paths and removes fragments."""
    full_url = urljoin(base_url, link)
    return full_url.split("#")[0].rstrip("/")


def fetch_page_basics(url):
    """Robust page fetcher with headers and timeout."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=15, verify=False)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except Exception as e:
        logger.warning(f"Failed to fetch {url}: {e}")
        return None


# ─────────────────────────────────────────────────────────────
# MODULE 3: NAVIGATION MAPPING
# ─────────────────────────────────────────────────────────────


def build_nav_map(soup, base_url):
    """Categorizes all links on the page into functional lists."""
    nav_map = {
        "departments": [],
        "faculty": [],
        "placement": [],
        "research": [],
        "contact": [],
    }

    for a in soup.find_all("a", href=True):
        href = a["href"].lower()
        text = a.get_text().lower().strip()
        full_url = normalize_url(base_url, a["href"])

        # Skip external or non-http links
        if (
            not full_url.startswith("http")
            or urlparse(full_url).netloc != urlparse(base_url).netloc
        ):
            continue

        # Skip blacklisted noise
        if any(k in href or k in text for k in BLACKLIST_KEYWORDS):
            continue

        # Categorize
        if any(k in href or k in text for k in DEPT_KEYWORDS):
            nav_map["departments"].append(full_url)
        if any(k in href or k in text for k in PLACEMENT_KEYWORDS):
            nav_map["placement"].append(full_url)
        if any(k in href or k in text for k in RESEARCH_KEYWORDS):
            nav_map["research"].append(full_url)
        if "contact" in href or "contact" in text:
            nav_map["contact"].append(full_url)

    # De-duplicate
    for key in nav_map:
        nav_map[key] = list(set(nav_map[key]))

    return nav_map


# ─────────────────────────────────────────────────────────────
# MODULE 4: DEPARTMENT HARVESTING
# ─────────────────────────────────────────────────────────────


def harvest_departments(nav_map, category, session, base_url):
    """Identifies and returns a list of department details."""
    departments = []

    # Target keywords based on college type
    target_keywords = ["computer", "information", "it", "software", "technology"]
    if category == "Engineering":
        target_keywords += ["cse", "b.e", "b.tech", "ece", "ai", "ds"]
    else:
        target_keywords += ["bca", "mca", "b.sc", "m.sc", "science"]

    for url in nav_map["departments"]:
        url_lower = url.lower()
        if any(k in url_lower for k in target_keywords):
            # Try to get a clean name from the URL or text
            name = url.split("/")[-1].replace("-", " ").replace("_", " ").title()
            if not name or len(name) < 2:
                name = "Academic Department"
            departments.append({"name": name, "url": url})

    return departments


def get_special_config(base_url):
    """Checks if the college has specialized scraping rules."""
    domain = urlparse(base_url).netloc.replace("www.", "")
    return SPECIAL_TARGETS.get(domain)


# ─────────────────────────────────────────────────────────────
# MODULE 5: STAFF EXTRACTION (THE HEART OF THE ENGINE)
# ─────────────────────────────────────────────────────────────


def extract_staff_details(soup):
    """Deep extraction for staff data including hidden mailto links."""
    staff_list = []

    # --- AI/LLM EXTRACTION UPGRADE ---
    try:
        import google.generativeai as genai
        import json
        
        # Replace 'YOUR_GEMINI_API_KEY' with actual key to enable the AI pipeline
        genai.configure(api_key="AIzaSyDggScRByZxiNskInwBi9loQF4wb2oUMFo") 
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Limit token size to 15,000 characters to prevent API limits
        text_content = soup.get_text(separator=" ", strip=True)[:15000] 
        if len(text_content) > 50:
            prompt = f"""
            Read the following messy website text. Extract all professors or faculty members mentioned. 
            Return ONLY a valid JSON array of objects with exact keys: "name", "email", "phone", "designation", and "qualification". 
            If missing, put "N/A" or "Check site". Do not wrap in markdown tags. Start output with [ and end with ].
            Text:
            {text_content}
            """
            response = model.generate_content(prompt)
            text_resp = response.text.replace('```json','').replace('```','').strip()
            ai_staff = json.loads(text_resp)
            if isinstance(ai_staff, list) and len(ai_staff) > 0 and 'email' in ai_staff[0]:
                logger.info("Successfully used AI to extract clean staff data.")
                return ai_staff
    except Exception as e:
        logger.warning(f"AI Extraction skipped/failed (falling back to Regex): {e}")
    # --- END AI/LLM EXTRACTION UPGRADE ---

    # Regex Patterns
    email_regex = r"[a-zA-Z0-9.\-_]+@[a-zA-Z0-9.\-_]+\.[a-z]{2,}"
    phone_regex = r"(\+91[\-\s]?)?[6-9]\d{9}|\d{3}[\-\s]?\d{3}[\-\s]?\d{4}"

    # Strategy 1: Look for Mailto links first (High Accuracy)
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "mailto:" in href:
            email = href.replace("mailto:", "").split("?")[0].strip()
            # Look at parent/nearby text for name
            parent = a.find_parent(["tr", "div", "p", "li"])
            if parent:
                text = parent.get_text(separator=" ", strip=True)
                # Find Name logic
                potential_name = a.get_text().strip()
                if not potential_name or len(potential_name) < 3:
                    words = text.split()
                    potential_name = " ".join(words[:3])

                staff_list.append(
                    {
                        "name": potential_name,
                        "email": email,
                        "phone": "Check site",
                        "designation": "Faculty Member",
                        "qualification": "N/A",
                    }
                )

    # Strategy 2: Block-level parsing for Table rows and Profile divs
    containers = soup.find_all(["tr", "div", "article"])
    for block in containers:
        text = block.get_text(separator=" ", strip=True)
        if len(text) < 10:
            continue

        # Look for Email text
        emails = re.findall(email_regex, text)
        if not emails:
            continue

        # Find Designation
        designation = "Staff Member"
        roles = [
            "Principal",
            "Director",
            "HOD",
            "Head",
            "Professor",
            "Associate Professor",
            "Assistant Professor",
            "Lecturer",
            "Dean",
            "Registrar",
        ]
        for role in roles:
            if role.lower() in text.lower():
                designation = role
                break

        # Find Qualification
        qualification = "N/A"
        degs = [
            "Ph.D",
            "PhD",
            "M.E",
            "M.Tech",
            "M.Sc",
            "M.Phil",
            "MBA",
            "MCA",
            "B.E",
            "M.A",
            "Ph D",
        ]
        for deg in degs:
            if deg.lower() in text.replace(".", "").lower():
                qualification = deg
                break

        # Improved Name Identification
        words = [
            w for w in text.split() if w[0].isupper() or w[0] == "D" or w[0] == "P"
        ]
        name = "Unidentified"
        if len(words) >= 2:
            name_parts = []
            for w in words:
                if w.lower() in ["dr", "mr", "mrs", "ms", "prof", "head", "the", "of"]:
                    continue
                if "@" in w or "/" in w or ":" in w:
                    break
                if any(char.isdigit() for char in w):
                    break
                name_parts.append(w)
                if len(name_parts) >= 3:
                    break
            name = " ".join(name_parts) if name_parts else "Staff Member"

        phones = re.findall(phone_regex, text)

        staff_list.append(
            {
                "name": name,
                "email": emails[0],
                "phone": phones[0] if phones else "N/A",
                "designation": designation,
                "qualification": qualification,
            }
        )

    # Deduplicate and refine
    final_staff = {}
    for s in staff_list:
        if not s["email"] or len(s["email"]) < 5:
            continue
        # Prioritize entries with better names
        if s["email"] not in final_staff or (
            final_staff[s["email"]]["name"] == "Unidentified"
            and s["name"] != "Staff Member"
        ):
            final_staff[s["email"]] = s

    return list(final_staff.values())


# ─────────────────────────────────────────────────────────────
# MODULE 6: PLACEMENT & DISTRICT DETECTION
# ─────────────────────────────────────────────────────────────


def extract_placement_details(soup):
    """Specialized scraper for Placement Officer info."""
    text = soup.get_text(separator=" ")
    emails = re.findall(r"[a-zA-Z0-9.\-_]+@[a-zA-Z0-9.\-_]+\.[a-z]{2,}", text)

    # Filter for emails containing 'placement' or 'tnp'
    p_emails = [
        e
        for e in emails
        if any(k in e.lower() for k in ["placement", "tnp", "career", "recruit"])
    ]

    if p_emails:
        # Find name near the email if possible
        return {
            "name": "Placement Coordinator",
            "email": p_emails[0],
            "phone": "Check website",
            "qualification": "Industry Expert",
        }
    return None


def detect_district(text):
    """Identifies the district from the page text."""
    for d in DISTRICTS:
        if d.lower() in text.lower():
            return d
    return "Unknown"


def extract_contacts(text):
    """Generic contact extractor for fallbacks."""
    emails = re.findall(r"[a-zA-Z0-9.\-_]+@[a-zA-Z0-9.\-_]+\.[a-z]{2,}", text)
    phones = re.findall(r"(\+91[\-\s]?)?[6-9]\d{9}", text)
    return emails, phones


# ─────────────────────────────────────────────────────────────
# MODULE 8: AI SUMMARIZER
# ─────────────────────────────────────────────────────────────

def generate_ai_summary(inst):
    """Generates an automated 2-sentence professional summary for the institution using Gemini."""
    try:
        import google.generativeai as genai
        genai.configure(api_key="AIzaSyDggScRByZxiNskInwBi9loQF4wb2oUMFo")
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        dept_count = inst.departments.count()
        faculty_count = inst.faculty_contacts.count()
        
        prompt = f"Act as an educational analyst. Write a highly professional 2-sentence summary about '{inst.college_name}'. We just scanned their website and found {dept_count} departments and {faculty_count} faculty profiles. Briefly mention what this scale suggests about the institution."
        
        response = model.generate_content(prompt)
        if response.text:
            inst.ai_summary = response.text.replace('*', '').strip()
            inst.save(update_fields=['ai_summary'])
            return True
    except Exception as e:
        logger.warning(f"Failed to generate AI summary for {inst.college_name}: {e}")
    return False
