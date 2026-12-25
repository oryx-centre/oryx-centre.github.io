#!/usr/bin/env python3
"""Lightweight checks for the oryxai.in static site."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = [
    "pre-revenue",
    "Oryx LLM",
    "unregistered",
    "proprietorship",
    "proprietor",
    ".html.html",
    "NOT a registered",
    "not-yet-formally",
    "PythonAnywhere",
    "pythonanywhere",
    "seller kit",
]
TEXT_SUFFIXES = {".html", ".xml", ".txt", ".js", ".css", ".md"}
SKIP_FILES = {"googlec307c27c23dcd4f4.html"}
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class Report:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0
        self.failures: list[str] = []

    def check(self, ok: bool, label: str) -> None:
        if ok:
            self.passed += 1
        else:
            self.failed += 1
            self.failures.append(label)
            print(f"FAIL  {label}")


def iter_text_files() -> list[Path]:
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix.lower() in TEXT_SUFFIXES:
            files.append(path)
    return files


def local_path_for_url(url: str) -> Path | None:
    parsed = urlparse(url)
    if parsed.netloc not in {"oryxai.in", "www.oryxai.in"}:
        return None
    path = parsed.path or "/"
    if path == "/":
        return ROOT / "index.html"
    if path.endswith("/"):
        return ROOT / path.lstrip("/") / "index.html"
    return ROOT / path.lstrip("/")


def expected_canonical(path: Path) -> str | None:
    rel = path.relative_to(ROOT).as_posix()
    if rel in SKIP_FILES or rel == "404.html":
        return None
    if rel == "index.html":
        return "https://oryxai.in/"
    if rel.endswith("/index.html"):
        return "https://oryxai.in/" + rel[: -len("index.html")]
    return "https://oryxai.in/" + rel


def cites_194_study(text: str) -> bool:
    return bool(
        re.search(r"194[- ]citation", text, re.I)
        or re.search(r"194 citations", text, re.I)
        or "10.5281/zenodo.23731235" in text
    )


def main() -> int:
    report = Report()
    files = iter_text_files()

    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        for needle in FORBIDDEN:
            report.check(needle not in text, f"{rel}: forbidden string {needle!r}")

    report.check(not (ROOT / "pilot-tracker.html").exists(), "pilot-tracker.html unpublished")
    report.check(not (ROOT / "sales-floor.html").exists(), "sales-floor.html unpublished")
    report.check(
        not (ROOT / "oryx-ai-beta-report-llm-healthcare-31oct.pdf").exists(),
        "31 Oct report PDF withdrawn",
    )
    report.check(
        not (ROOT / "oryx-ai-beta-audit-certificate-31oct.pdf").exists(),
        "31 Oct certificate PDF withdrawn",
    )

    sitemap_path = ROOT / "sitemap.xml"
    report.check(sitemap_path.exists(), "sitemap.xml exists")
    urls: list[str] = []
    try:
        tree = ET.parse(sitemap_path)
        urls = [el.text.strip() for el in tree.findall("sm:url/sm:loc", NS) if el.text]
        report.check(True, "sitemap.xml parses")
    except ET.ParseError as exc:
        report.check(False, f"sitemap.xml parse error: {exc}")

    report.check(len(urls) > 0, "sitemap.xml has URLs")
    report.check(len(urls) == len(set(urls)), "sitemap.xml URLs are unique")
    report.check(
        "https://oryxai.in/pilot-tracker.html" not in urls,
        "sitemap omits pilot-tracker.html",
    )
    report.check(
        "https://oryxai.in/sales-floor.html" not in urls,
        "sitemap omits sales-floor.html",
    )

    for url in urls:
        local = local_path_for_url(url)
        report.check(local is not None and local.exists(), f"sitemap URL exists locally: {url}")
        report.check(".html.html" not in url, f"sitemap URL has no .html.html: {url}")

    html_pages = [
        p
        for p in ROOT.rglob("*.html")
        if ".git" not in p.parts and p.name not in SKIP_FILES
    ]
    for path in html_pages:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT).as_posix()
        expected = expected_canonical(path)
        cans = re.findall(r'rel="canonical"\s+href="([^"]+)"', text)
        ogs = re.findall(r'property="og:url"\s+content="([^"]+)"', text)
        if expected:
            report.check(len(cans) == 1, f"{rel}: exactly one canonical")
            if cans:
                report.check(cans[0] == expected, f"{rel}: canonical is {expected}")
                report.check(".html.html" not in cans[0], f"{rel}: canonical has no .html.html")
            if ogs:
                report.check(ogs[0] == (cans[0] if cans else expected), f"{rel}: og:url matches canonical")
        if cites_194_study(text) and rel != "llms.txt":
            # The 194-citation tally must keep 17 as title mismatch and 31 as unverifiable.
            report.check("50" in text and "95" in text, f"{rel}: cites 50 verified and 95 broken")
            transposed = bool(
                re.search(r"17\s+unverifiable", text, re.I)
                or re.search(r"31\s+title", text, re.I)
                or re.search(r"31\s+mismatch", text, re.I)
            )
            report.check(not transposed, f"{rel}: 17/31 figures are not transposed")
            if re.search(r"50 verified|Verified 50|50 citations verified", text, re.I):
                report.check("95" in text, f"{rel}: 95 broken accompanies 50 verified")
                report.check(re.search(r"\b17\b", text) is not None, f"{rel}: 17 present with 194 tally")
                report.check(re.search(r"\b31\b", text) is not None, f"{rel}: 31 present with 194 tally")

    index = (ROOT / "index.html").read_text(encoding="utf-8")
    report.check('href="free-check.html"' in index, "homepage links to free-check.html")
    report.check("Free 5-citation check" in index, "homepage names the free 5-citation check")
    report.check(
        "50 verified / 95 broken / 17 title mismatch / 31 unverifiable / 1 no URL" in index,
        "homepage proof strip uses exact 50/95/17/31/1 figures",
    )
    report.check("https://doi.org/10.5281/zenodo.23731235" in index, "homepage proof strip links the DOI")
    report.check("₹7,500" not in index and "$150" not in index, "homepage omits geo-split pilot prices")
    report.check("sole reviewer" not in index and "Pilot pricing is geo-split" not in index, "homepage omits removed gate/pricing lines (25 Dec)")
    report.check("oryx-ai-sample-report.html" in index, "homepage links the sample report")
    report.check("audit-194-citations.html" in index, "homepage links the 194-citation audit")

    india = (ROOT / "evidence-audit-india.html").read_text(encoding="utf-8")
    abroad = (ROOT / "evidence-audit-abroad.html").read_text(encoding="utf-8")
    report.check("₹7,500" in india, "India geo-split page shows ₹7,500")
    report.check("$150" in abroad, "Outside India geo-split page shows $150")
    report.check(
        "payable on acceptance" in india.lower(),
        "India geo-split page states payable on acceptance",
    )
    report.check(
        "payable on acceptance" in abroad.lower(),
        "Outside India geo-split page states payable on acceptance",
    )

    press = (ROOT / "press.html").read_text(encoding="utf-8")
    report.check(re.search(r"<h1[\s>]", press) is not None, "press.html has a clean h1")

    seo_pages = [
        "evidence-audit-india.html",
        "evidence-audit-abroad.html",
        "oryx-ai-beta-report-llm-healthcare-31oct.html",
        "oryx-ai-beta-audit-certificate-31oct.html",
    ]
    for rel in seo_pages:
        text = (ROOT / rel).read_text(encoding="utf-8")
        report.check(
            re.search(r'<meta\s+name="description"\s+content="[^"]+"', text) is not None,
            f"{rel}: has meta description",
        )
        blocks = re.findall(
            r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
            text,
            re.S,
        )
        report.check(len(blocks) >= 1, f"{rel}: has JSON-LD")
        valid_ld = False
        for block in blocks:
            try:
                data = json.loads(block)
            except ValueError:
                continue
            if isinstance(data, dict) and data.get("@context") and data.get("@type"):
                valid_ld = True
                break
        report.check(valid_ld, f"{rel}: JSON-LD is valid structured data")

    oryx_ai = (ROOT / "oryx-ai.html").read_text(encoding="utf-8")
    hero = re.search(r'<div class="hero-cta">(.*?)</div>', oryx_ai, re.S)
    hero_html = hero.group(1) if hero else ""
    report.check(
        'href="free-check.html"' in hero_html and "Free 5-citation check" in hero_html,
        "oryx-ai.html hero features the free 5-citation check",
    )
    report.check(
        "Request a draft audit" in hero_html,
        "oryx-ai.html hero keeps the audit request CTA",
    )

    enhance_js = (ROOT / "assets" / "site-enhance.js").read_text(encoding="utf-8")
    enhance_css = (ROOT / "assets" / "site-enhance.css").read_text(encoding="utf-8")
    report.check("Escape" in enhance_js, "mobile menu closes on Escape")
    report.check("btn.focus()" in enhance_js, "mobile menu returns focus to the toggle")
    report.check("nav-open" in enhance_js and "nav-open" in enhance_css, "mobile menu locks background scroll")
    report.check(
        "closest('a')" in enhance_js or 'closest("a")' in enhance_js,
        "mobile menu closes when a navigation link is clicked",
    )
    # QA fix 25 Dec 2026: header clipping / 375px CTA / breadcrumb space
    report.check(
        'body:has(> nav[aria-label="Breadcrumb"]) main .hero { padding-top: 44px; }' in enhance_css,
        "breadcrumb pages do not duplicate the hero header offset",
    )
    report.check(
        "header.site .brand small { font-size: 8px; letter-spacing: .16em; }" in enhance_css,
        "375px header brand shrinks instead of clipping the CTA",
    )
    report.check(
        ".hero-cta .btn, .hero-cta .textlink" in enhance_css
        and "width: 100%; margin: 0 !important;" in enhance_css,
        "mobile hero CTAs are full-width with no side margin overflow",
    )
    # QA copy: free-check button opens a draft, it does not send
    free_check = (ROOT / "free-check.html").read_text(encoding="utf-8")
    report.check("Open draft in my email app" in free_check, "free-check button opens a draft")
    report.check("Send via my email app" not in free_check, "free-check button does not imply sending")
    report.check(
        "Nothing is sent until you review that draft" in free_check,
        "free-check states nothing sends until the user sends the draft",
    )
    # QA copy: beta-access has no sign-in form on the page
    beta = (ROOT / "beta-access.html").read_text(encoding="utf-8")
    report.check("sign in below" not in beta, "beta-access does not point to a nonexistent sign-in below")
    report.check("free-check.html" in beta, "beta-access points no-code visitors to the free check")
    # QA metadata: free service first, invite-only beta second
    report.check(
        '<meta name="description" content="Free 5-citation check' in index,
        "homepage metadata leads with the free check, not invite-only",
    )
    report.check(
        "free 5-citation check from Oryx Evidence Audit" in oryx_ai,
        "oryx-ai metadata leads with the free check, not invite-only",
    )
    report.check((ROOT / "scripts" / "verify_site.py").exists(), "verify_site.py is present")
    report.check((ROOT / "assets" / "site-enhance.css").exists(), "site-enhance.css is present")

    print(f"PASS {report.passed}")
    print(f"FAIL {report.failed}")
    if report.failures:
        print("Failed checks:")
        for item in report.failures:
            print(f"  - {item}")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
