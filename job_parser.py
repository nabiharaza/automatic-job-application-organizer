import json
import re
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

SECTION_KEYWORDS = {
    "responsibilities": [
        "responsibilities",
        "what you will do",
        "what you'll do",
        "your role",
        "what you do",
        "about the role",
        "the role",
        "job duties",
        "key responsibilities",
    ],
    "required": [
        "requirements",
        "qualifications",
        "what you bring",
        "must have",
        "required skills",
        "minimum qualifications",
        "basic qualifications",
        "what we're looking for",
        "what you'll need",
        "who you are",
    ],
    "preferred": [
        "preferred",
        "nice to have",
        "bonus",
        "preferred qualifications",
        "nice-to-haves",
        "bonus points",
        "plus if you have",
    ],
}


def render_page(url: str) -> tuple[str, str | None]:
    """Render page and return (html, greenhouse_iframe_html)"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=60000)
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except:
            page.wait_for_load_state("domcontentloaded")

        html = page.content()
        greenhouse_html = None

        # Check for Greenhouse iframe embed
        for frame in page.frames:
            if "greenhouse.io" in frame.url and "embed" in frame.url:
                try:
                    greenhouse_html = frame.content()
                except:
                    pass
                break

        browser.close()
        return html, greenhouse_html


def extract_raw_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(separator="\n")


def parse_greenhouse_page(soup) -> dict | None:
    """Parse Greenhouse job board specific HTML structure"""
    result = {
        "company": None,
        "title": None,
        "responsibilities": [],
        "required": [],
        "preferred": [],
    }

    # Get title from h1 or specific Greenhouse classes
    title_el = soup.find("h1")
    if title_el:
        result["title"] = title_el.get_text(strip=True)

    # Try to get company from various sources
    # 1. Check og:title for pattern "Job Title at Company"
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title_text = og_title["content"]
        if " at " in title_text:
            result["company"] = title_text.split(" at ")[-1].strip()

    # 2. Check for company in URL or page content
    if not result["company"]:
        # Look for company name in the page header or specific divs
        company_el = soup.find(class_=lambda x: x and "company" in str(x).lower())
        if company_el:
            result["company"] = company_el.get_text(strip=True)

    # Get job description from Greenhouse-specific containers
    job_desc = soup.find("div", class_="job__description") or \
               soup.find("div", class_="description") or \
               soup.find("div", id="content") or \
               soup.find("main", class_="job-post")

    if job_desc:
        # Parse sections within the job description
        sections = parse_sections(job_desc)
        result.update(sections)

        # If no sections found, try to get all content as description
        if not any(result[k] for k in ["responsibilities", "required", "preferred"]):
            # Get all text content as responsibilities (general description)
            all_text = job_desc.get_text(separator="\n", strip=True)
            if all_text:
                result["responsibilities"] = [all_text]

    return result


def extract_company_from_url(url: str) -> str | None:
    """Extract company name from common job board URL patterns"""
    # Greenhouse: job-boards.greenhouse.io/COMPANY/jobs/...
    match = re.search(r"greenhouse\.io/([^/]+)", url)
    if match:
        company = match.group(1)
        # Clean up the company name
        company = company.replace("-", " ").replace("_", " ").title()
        return company

    # Generic: careers.COMPANY.com or COMPANY.com/careers
    match = re.search(r"(?:careers\.|jobs\.)?([^./]+)\.com", url)
    if match:
        company = match.group(1)
        if company.lower() not in ["greenhouse", "lever", "workday", "linkedin", "indeed"]:
            return company.replace("-", " ").replace("_", " ").title()

    return None


def parse_ld_json(soup):
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
        except Exception:
            continue

        if isinstance(data, dict) and data.get("@type") == "JobPosting":
            return {
                "company": data.get("hiringOrganization", {}).get("name"),
                "title": data.get("title"),
                "responsibilities": data.get("responsibilities") or [],
                "required": data.get("qualifications") or [],
                "preferred": [],
            }
    return None


def extract_section_content(header):
    content = []
    for sibling in header.find_next_siblings():
        if sibling.name in ["h1", "h2", "h3", "h4", "strong"]:
            break
        text = sibling.get_text(separator="\n").strip()
        if text:
            content.append(text)
    return content


def parse_sections(soup):
    result = {"responsibilities": [], "required": [], "preferred": []}
    headers = soup.find_all(["h1", "h2", "h3", "h4", "strong"])

    for header in headers:
        header_text = header.get_text().lower()
        for section, keywords in SECTION_KEYWORDS.items():
            if any(k in header_text for k in keywords):
                result[section].extend(extract_section_content(header))

    return result


def parse_job_from_url(url: str) -> dict:
    html, greenhouse_iframe_html = render_page(url)
    soup = BeautifulSoup(html, "html.parser")

    # Use greenhouse iframe content if available (embedded jobs)
    if greenhouse_iframe_html:
        job_soup = BeautifulSoup(greenhouse_iframe_html, "html.parser")
    else:
        job_soup = soup

    title_tag = job_soup.find("h1")
    company_meta = soup.find("meta", property="og:site_name")

    # Determine raw text from the best source
    raw_text = extract_raw_text(greenhouse_iframe_html if greenhouse_iframe_html else html)

    job = {
        "company": company_meta["content"] if company_meta else None,
        "title": title_tag.get_text(strip=True) if title_tag else None,
        "url": url,
        "raw_text": raw_text,
        "responsibilities": [],
        "required": [],
        "preferred": [],
    }

    # Try structured data first
    structured = parse_ld_json(job_soup)
    if structured:
        job.update(structured)

    # Check if this is a Greenhouse page (direct or iframe)
    is_greenhouse = "greenhouse.io" in url or greenhouse_iframe_html is not None

    if is_greenhouse:
        # Parse Greenhouse-specific format
        gh_data = parse_greenhouse_page(job_soup)
        if gh_data:
            # Only update fields that were successfully parsed
            if gh_data.get("title") and not job.get("title"):
                job["title"] = gh_data["title"]
            if gh_data.get("company") and not job.get("company"):
                job["company"] = gh_data["company"]
            if gh_data.get("responsibilities"):
                job["responsibilities"] = gh_data["responsibilities"]
            if gh_data.get("required"):
                job["required"] = gh_data["required"]
            if gh_data.get("preferred"):
                job["preferred"] = gh_data["preferred"]

    # If still no sections, try generic section parsing
    if not any(job[k] for k in ["responsibilities", "required", "preferred"]):
        job.update(parse_sections(job_soup))

    # Fallback: extract company from URL if still not found
    if not job.get("company"):
        job["company"] = extract_company_from_url(url)

    # Fallback: try to extract company from og:title "Job at Company" pattern
    if not job.get("company"):
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            title_text = og_title["content"]
            if " at " in title_text:
                job["company"] = title_text.split(" at ")[-1].strip()

    # Fallback: if still no job description, try to extract main content
    if not any(job[k] for k in ["responsibilities", "required", "preferred"]):
        # Try to find main content containers
        main_content = (
            job_soup.find("div", class_="job__description") or
            job_soup.find("div", class_="job-description") or
            job_soup.find("div", class_="description") or
            job_soup.find("main", class_="job-post") or
            job_soup.find("article") or
            job_soup.find("main")
        )
        if main_content:
            text = main_content.get_text(separator="\n", strip=True)
            if text and len(text) > 100:  # Ensure we have meaningful content
                job["responsibilities"] = [text]

    return job
