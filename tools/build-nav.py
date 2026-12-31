#!/usr/bin/env python3
"""Build the Zepfusion mega menu (header nav) and the shared footer on every page.

One source of truth: the MENU / FEATURED / LATEST definitions below. Running this
script rewrites <nav id="navbar">...</nav> and <footer>...</footer> on every page
that has them, so every page gets identical markup except:
  * the active top-level section (derived from the file name),
  * aria-current="page" on the link to the current page,
  * the page's own logo/brand link, which is preserved.

Usage (from the repo root):  python tools/build-nav.py [--check]
  --check  exit 1 if any page would change (useful in CI), write nothing.

Safe to re-run: it also strips the old inline dropdown/hamburger scripts and
ensures styles/megamenu.css and scripts/megamenu.js are linked once.
Files are written with CRLF line endings, matching the rest of the site.
"""
import glob
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_TAG = '<link rel="stylesheet" href="./styles/megamenu.css?v=2" />'
JS_TAG = '<script src="./scripts/megamenu.js?v=1" defer></script>'
WA = "https://wa.me/918981031212"
CAL = "https://calendly.com/zepfusion/30min"

# ---------------------------------------------------------------- icons
_P = {
    "erp": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M9 9v11"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4A2 2 0 0 0 19 18l-5-9V3"/><path d="M7.5 15h9"/>',
    "hospital": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M12 8v6M9 11h6M10 21v-4h4v4"/>',
    "bot": '<rect x="4" y="7" width="16" height="12" rx="3"/><path d="M12 3v4M8 12h.01M16 12h.01M9 16h6"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>',
    "scale": '<path d="M12 3v18M5 21h14M4 7h16M6 7l-3 7h6zM18 7l-3 7h6z"/>',
    "leaf": '<path d="M5 19c0-8 5-14 14-14 0 9-5 14-14 14z"/><path d="M5 19c3-4 6-7 10-9"/>',
    "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    "cap": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "check": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 9l1.5 1.5L12 8M8 15l1.5 1.5L12 14M14 9h3M14 15h3"/>',
    "gauge": '<path d="M4 16a8 8 0 1 1 16 0"/><path d="M12 16l4-5"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "cube": '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/>',
    "home": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',
    "gem": '<path d="M6 3h12l4 6-10 12L2 9z"/><path d="M2 9h20M9 3l3 6 3-6M12 9l-3 12M12 9l3 12"/>',
    "book": '<path d="M4 4h7a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4z"/><path d="M20 4h-7a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h7z"/>',
    "news": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h6v5H7zM16 8h1M16 12h1M7 16h10"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="M10 8.5v7l6-3.5z"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    "route": '<circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="6" r="2.5"/><path d="M8.5 18H15a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h6.5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "pen": '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13 7l4 4"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M21.5 20a6.5 6.5 0 0 0-4.5-6.2"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
}


def icon(name):
    return ('<span class="zf-mm-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" focusable="false">' + _P[name] + '</svg></span>')


CARET = ('<svg class="zf-mm-caret" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg>')

# ---------------------------------------------------------------- menu definition
# column = (heading or None, [ (href, title, description, icon), ... ])  OR ("chips", [...])
MENU = [
    ("products", "Products", [
        (None, [
            ("erp.html", "Zepfusion ERP", "ERPNext implementation, GST and custom modules", "erp"),
            ("document-management.html", "Document Management", "Versions, approvals and full-text search", "folder"),
            ("web-content-management.html", "Web Content Management", "Author, approve and publish websites", "globe"),
            ("industrial-computer-vision.html", "Zepfusion Vision", "AI cameras for mines, plants and sites", "camera"),
            ("labs.html", "Zepfusion Labs", "Focused AI proofs of concept", "flask"),
        ]),
        ("Plan &amp; assess", [
            ("erp-readiness.html", "ERP Readiness", "Nine areas to check before an ERP project", "gauge"),
            ("ai-readiness.html", "AI Readiness Assessment", "See if a workflow is ready for AI agents", "check"),
            ("hospital-vision.html", "Hospital Visitor &amp; Access", "QR passes and access control prototype", "hospital"),
        ]),
    ]),
    ("solutions", "Solutions", [
        ("Industries", [
            ("legal-law-firms.html", "Legal &amp; Law Firms", "Matter files, drafting and review workflows", "scale"),
            ("agro-commerce.html", "Agro-Commerce", "Farmer, buyer and supply platforms", "leaf"),
            ("healthcare-diagnostics.html", "Healthcare &amp; Diagnostics", "Diagnostics and pathology workflows", "heart"),
            ("hospital-vision.html", "Hospital Visitor &amp; Access", "Visitor passes and area occupancy", "hospital"),
            ("education.html", "Skill Exchange", "Learning marketplace and credentials", "cap"),
        ]),
        ("Enterprise", [
            ("enterprise-automation.html", "Enterprise Automation", "AI agents for documents, invoices and finance", "gear"),
            ("real-estate.html", "Real Estate Records", "Verifiable property records", "home"),
        ]),
        ("Case studies", [
            ("case-study-ai-invoice-processing.html", "AI Invoice Processing", "Invoice intake and data capture", "doc"),
            ("case-study-document-workflow-automation.html", "Document Workflow Automation", "Document intake you can trust", "folder"),
            ("case-study-finance-reconciliation-automation.html", "Finance Reconciliation", "Faster finance close", "chart"),
        ]),
    ]),
    ("agentic", "Agentic AI", [
        (None, [
            ("/#agents", "Agentic AI at Zepfusion", "How we design and run AI agents", "bot"),
            ("enterprise-automation.html", "Enterprise Automation", "Agents for business operations", "gear"),
            ("/#approach", "Our Approach", "How we take agents from idea to production", "route"),
        ]),
        ("Insights", [
            ("ai-agent-autonomy-levels.html", "AI Agent Autonomy Levels", "How much an agent should be allowed to do", "layers"),
            ("ai-news-briefing-pipeline.html", "AI News Briefing Pipeline", "Summaries with editor approval", "news"),
        ]),
    ]),
    ("readiness", "AI Readiness", [
        (None, [
            ("ai-readiness.html", "AI Readiness Assessment", "Assess one workflow before you automate it", "check"),
            ("ai-readiness-checklist.html", "AI Readiness Checklist", "Free printable checklist, no sign-up", "doc"),
            ("erp-readiness.html", "ERP Readiness", "Assessment and checklist for ERP projects", "gauge"),
        ]),
        ("Guides", [
            ("ai-video-analytics-site-survey-checklist.html", "AI Camera Site Survey", "Checklist before an AI video pilot", "camera"),
            ("prepare-documents-for-ai.html", "Prepare Documents for AI", "Permissions, metadata and citations", "folder"),
            ("ai-camera-pilot-guide.html", "Offline AI Camera Pilot", "Plan a pilot for a mine or factory", "play"),
        ]),
    ]),
    ("blockchain", "Blockchain &amp; Assets", [
        (None, [
            ("real-world-assets.html", "Public Blockchain &amp; Assets", "Open network for verifiable assets", "cube"),
            ("real-world-assets.html#open-network", "Open Network", "How the public network works", "link"),
            ("real-world-assets.html#principles", "Verifiable Assets", "Evidence and authorised transactions", "shield"),
            ("real-estate.html", "Real Estate Records", "Pilot-ready property records", "home"),
            ("rare-earth.html", "Rare Earth &amp; Magnets", "Supply-chain traceability showcase", "gem"),
        ]),
        ("Showcases", [
            ("veda-project.html", "The Veda Series", "AI-made Vedic learning, verifiable on blockchain", "book"),
            ("blockchain-document-verification.html", "Document Verification", "Prove a document hasn't changed", "lock"),
        ]),
    ]),
    ("insights", "Insights", [
        (None, [
            ("insights.html", "All Insights", "Articles, guides and checklists", "news"),
        ]),
        ("categories", "chips"),
    ]),
    ("company", "Company", [
        (None, [
            ("/#about", "About Us", "Who we are and what we build", "info"),
            ("about-santosh-padhi.html", "Founder &amp; CTO", "Santosh Padhi — author &amp; technical lead", "info"),
            ("/#approach", "Our Approach", "How we work with clients", "route"),
            ("/#contact", "Contact", "Tell us about your project", "mail"),
            ("veda-project.html", "The Veda Series", "Our Vedic learning showcase", "book"),
        ]),
        ("Policies", [
            ("privacy-policy.html", "Privacy Policy", "How we handle personal data", "lock"),
            ("terms-and-conditions.html", "Terms &amp; Conditions", "Terms for using our services", "doc"),
            ("product-pricing.html", "Product Pricing", "Pricing and payment terms", "tag"),
        ]),
    ]),
]

CATEGORIES = [
    ("insights.html?category=agentic-ai", "Agentic AI"),
    ("insights.html?category=ai-readiness", "AI Readiness"),
    ("insights.html?category=enterprise-automation", "Enterprise Automation"),
    ("insights.html?category=guides-checklists", "Guides &amp; Checklists"),
    ("insights.html?category=document-management", "Document Management"),
    ("insights.html?category=web-cms", "Web CMS"),
]

# Right-hand featured card per panel: (href, eyebrow, title, text, cta, image or None, external, button-style)
FEATURED = {
    "products": (CAL, "See it in action", "Book a 30-minute demo", "Walk through Zepfusion ERP, Document Management, Web CMS or Vision with our team.", "Book a demo &rarr;", None, True, True),
    "solutions": ("case-study-document-workflow-automation.html", "Case study", "Document workflow automation", "How structured intake and review make document handling reliable.", "Read the case study &rarr;", None, False, False),
    "agentic": ("ai-agent-autonomy-levels.html", "Featured insight", "AI agent autonomy levels", "How much should an agent be allowed to do? A guide from advice to delegated operation.", "Read the article &rarr;", "assets/insights/ai-agent-autonomy-levels.svg", False, False),
    "readiness": ("ai-readiness-checklist.html", "Free resource", "AI Readiness Checklist", "Nine dimensions and a first-use-case checklist. Print it or save it as PDF.", "Get the checklist &rarr;", "assets/insights/ai-readiness-checklist.svg", False, False),
    "blockchain": ("rare-earth.html", "Showcase", "Rare Earth &amp; Magnets", "Traceability for critical minerals, from source to buyer.", "Explore the showcase &rarr;", None, False, False),
    "company": (CAL, "Talk to us", "Book a 30-minute call", "Tell us about your workflow and we will suggest a practical next step.", "Book a call &rarr;", None, True, True),
}

LATEST = [
    ("erpnext-implementation-guide.html", "assets/insights/erpnext-implementation-guide.svg", "How to prepare for an ERPNext implementation", "Enterprise Automation"),
    ("ai-camera-pilot-guide.html", "assets/insights/ai-camera-pilot-guide.svg", "How to plan an offline AI camera pilot for a mine or factory", "Guides &amp; Checklists"),
    ("ai-video-analytics-site-survey-checklist.html", "assets/insights/ai-video-analytics-site-survey-checklist.svg", "A site survey checklist for AI video analytics", "Guides &amp; Checklists"),
]

# Which top-level section is active for each page.
SECTION = {}
for p in "erp.html document-management.html web-content-management.html industrial-computer-vision.html labs.html".split():
    SECTION[p] = "products"
for p in ("enterprise-automation.html legal-law-firms.html agro-commerce.html healthcare-diagnostics.html hospital-vision.html "
          "education.html real-estate.html case-study-ai-invoice-processing.html case-study-document-workflow-automation.html "
          "case-study-finance-reconciliation-automation.html").split():
    SECTION[p] = "solutions"
for p in "ai-readiness.html ai-readiness-checklist.html erp-readiness.html".split():
    SECTION[p] = "readiness"
for p in "real-world-assets.html rare-earth.html".split():
    SECTION[p] = "blockchain"
for p in ("insights.html ai-agent-autonomy-levels.html erpnext-implementation-guide.html ai-camera-pilot-guide.html "
          "ai-video-analytics-site-survey-checklist.html prepare-documents-for-ai.html document-approval-workflows.html "
          "document-approvals-drive-sharepoint.html headless-cms-aem-alternative.html intranet-vs-web-cms.html "
          "ai-news-briefing-pipeline.html blockchain-document-verification.html").split():
    SECTION[p] = "insights"
for p in ("veda-project.html privacy-policy.html terms-and-conditions.html data-deletion-policy.html product-pricing.html "
          "refund-and-return-policy.html cancellation-policy.html").split():
    SECTION[p] = "company"
SECTION["index.html"] = None  # homepage spans every section


def page_of(href):
    return href.split("#")[0].split("?")[0]


def link_html(href, title, desc, ic, page, mobile=False):
    cur = ' aria-current="page"' if page_of(href) == page and "#" not in href else ""
    cls = "zf-mm-link mobile-link" if mobile else "zf-mm-link"
    return (f'<li><a href="{href}" class="{cls}"{cur}>{icon(ic)}<span class="zf-mm-text">'
            f'<span class="zf-mm-title">{title}</span><span class="zf-mm-desc">{desc}</span></span></a></li>')


def chips_html(mobile=False):
    cls = "zf-mm-chip mobile-link" if mobile else "zf-mm-chip"
    return '<div class="zf-mm-chips">' + "".join(f'<a class="{cls}" href="{h}">{t}</a>' for h, t in CATEGORIES) + "</div>"


def columns_html(cols, page, mobile=False):
    out = []
    for heading, links in cols:
        if links == "chips":
            out.append('<div class="zf-mm-col"><p class="zf-mm-heading">Categories</p>' + chips_html(mobile) + "</div>")
            continue
        h = f'<p class="zf-mm-heading">{heading}</p>' if heading else ""
        out.append(f'<div class="zf-mm-col">{h}<ul>' + "".join(link_html(*l, page, mobile) for l in links) + "</ul></div>")
    return out


def featured_html(key, mobile=False):
    if key == "insights":
        items = "".join(
            f'<a class="zf-mm-mini{" mobile-link" if mobile else ""}" href="{h}"><img src="{img}" alt="" width="1600" height="900" loading="lazy" decoding="async" />'
            f'<span><span class="zf-mm-mini-title">{t}</span><span class="zf-mm-mini-meta">{c} &middot; 29 December 2026</span></span></a>'
            for h, img, t, c in LATEST)
        return f'<div class="zf-mm-side zf-mm-latest"><p class="zf-mm-heading">Latest posts</p>{items}</div>'
    href, eyebrow, title, text, cta, img, ext, btn = FEATURED[key]
    attrs = ' target="_blank" rel="noopener noreferrer"' if ext else ""
    image = f'<img class="zf-mm-feature-img" src="{img}" alt="" width="1600" height="900" loading="lazy" decoding="async" />' if img else ""
    cls = "zf-mm-feature" + (" zf-mm-feature--button" if btn else "") + (" mobile-link zf-mm-acc-feature" if mobile else "")
    return (f'<a class="{cls}" href="{href}"{attrs}>{image}<span class="zf-mm-eyebrow">{eyebrow}</span>'
            f'<span class="zf-mm-feature-title">{title}</span><span class="zf-mm-feature-text">{text}</span>'
            f'<span class="zf-mm-feature-cta">{cta}</span></a>')


THEME_DESKTOP = '''<button class="theme-toggle" id="theme-toggle-btn" aria-label="Toggle theme" title="Toggle light/dark mode">
          <svg id="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
          </svg>
          <svg id="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display:none;">
            <circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/>
            <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
            <line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/>
            <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>
          </svg>
        </button>'''

THEME_MOBILE = '''<button class="theme-toggle" id="theme-toggle-mobile" aria-label="Toggle theme">
          <svg id="icon-moon-m" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
          <svg id="icon-sun-m" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display:none;"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>
        </button>'''

HAMBURGER = '''<button id="hamburger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-menu" style="background:none;border:none;cursor:pointer;padding:8px;">
          <svg class="zf-mm-hamb-open" width="22" height="22" fill="none" stroke="var(--text-primary)" stroke-width="2" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 12h16M4 18h16"/>
          </svg>
          <svg class="zf-mm-hamb-close" width="22" height="22" fill="none" stroke="var(--text-primary)" stroke-width="2" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" d="M6 6l12 12M18 6L6 18"/>
          </svg>
        </button>'''

WA_ICON = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3z"/></svg>')


def build_nav(brand, page):
    active = SECTION.get(page)
    desk, mob = [], []
    for key, label, cols in MENU:
        is_act = key == active
        pid, bid = f"zf-mm-panel-{key}", f"zf-mm-btn-{key}"
        cols_html = "".join(columns_html(cols, page))
        desk.append(
            f'<li class="zf-mm-item{" is-active" if is_act else ""}" data-section="{key}">'
            f'<button type="button" class="zf-mm-top" id="{bid}" aria-expanded="false" aria-controls="{pid}">{label} {CARET}</button>'
            f'<div class="zf-mm-panel" id="{pid}" aria-labelledby="{bid}"><div class="zf-mm-inner">'
            f'<div class="zf-mm-cols" data-cols="{len(cols)}">{cols_html}</div>{featured_html(key)}'
            f'</div></div></li>')
        aid, apid = f"zf-mm-acc-{key}", f"zf-mm-accpanel-{key}"
        mcols = "".join(columns_html(cols, page, True))
        mob.append(
            f'<div class="zf-mm-acc{" is-active" if is_act else ""}" data-section="{key}">'
            f'<button type="button" class="zf-mm-acc-btn" id="{aid}" aria-expanded="false" aria-controls="{apid}"><span>{label}</span>{CARET}</button>'
            f'<div class="zf-mm-acc-panel" id="{apid}" role="region" aria-labelledby="{aid}">{mcols}{featured_html(key, True)}</div></div>')
    return f'''<nav id="navbar" class="zf-mm" aria-label="Main">
  <div class="zf-mm-bar">
      {brand}

      <div class="zf-mm-desktop">
        <ul class="zf-mm-list">
          {"".join(desk)}
        </ul>
      </div>

      <div class="zf-mm-actions zf-mm-desktop">
        {THEME_DESKTOP}
        <a href="/#contact" class="nav-cta">Talk to us &rarr;</a>
      </div>

      <div class="zf-mm-mobilebar nav-toolbar-right">
        {THEME_MOBILE}
        {HAMBURGER}
      </div>
  </div>
  <div id="mobile-menu" class="zf-mm-drawer" aria-label="Site menu">
    <div class="zf-mm-drawer-scroll">
      {"".join(mob)}
    </div>
    <div class="zf-mm-drawer-foot">
      <a href="/#contact" class="nav-cta mobile-link">Talk to us &rarr;</a>
      <a href="{WA}" class="zf-mm-wa mobile-link" target="_blank" rel="noopener noreferrer">{WA_ICON}<span>WhatsApp</span></a>
    </div>
  </div>
</nav>'''


# ---------------------------------------------------------------- footer
FL = 'style="color:var(--text-muted);font-size:0.82rem;text-decoration:none;transition:color 0.2s;" onmouseover="this.style.color=\'var(--text-primary)\'" onmouseout="this.style.color=\'var(--text-muted)\'"'
FH = 'style="font-size:0.68rem;font-weight:700;letter-spacing:0.12em;text-transform:uppercase;color:var(--teal-text);margin-bottom:16px;"'


def footer_col(title, links):
    lis = "\n".join(f'          <li><a href="{h}" {FL}>{t}</a></li>' for h, t in links)
    return (f'      <div>\n        <div {FH}>{title}</div>\n'
            f'        <ul style="list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:10px;">\n{lis}\n        </ul>\n      </div>')


def build_footer(brand_col):
    cols = [
        footer_col("Products", [
            ("erp.html", "ERP"),
            ("document-management.html", "Document Management"),
            ("web-content-management.html", "Web Content Management"),
            ("industrial-computer-vision.html", "Zepfusion Vision"),
            ("hospital-vision.html", "Hospital Visitor &amp; Access"),
            ("labs.html", "Zepfusion Labs"),
        ]),
        footer_col("Solutions", [
            ("enterprise-automation.html", "Enterprise Automation"),
            ("legal-law-firms.html", "Legal &amp; Law Firms"),
            ("agro-commerce.html", "Agro-Commerce"),
            ("healthcare-diagnostics.html", "Healthcare &amp; Diagnostics"),
            ("education.html", "ZepFusion Skill Exchange"),
            ("real-world-assets.html", "Real World Assets"),
        ]),
        footer_col("Resources", [
            ("ai-readiness.html", "AI Readiness"),
            ("ai-readiness-checklist.html", "AI Readiness Checklist"),
            ("erp-readiness.html", "ERP Readiness"),
            ("erp-readiness.html#checklist", "ERP Readiness Checklist"),
            ("insights.html", "Insights"),
            ("veda-project.html", "Veda Series"),
            ("rare-earth.html", "Rare Earth &amp; Magnets"),
        ]),
        footer_col("Company", [
            ("/#about", "About Us"),
            ("about-santosh-padhi.html", "Founder &amp; CTO"),
            ("/#approach", "Our Approach"),
            ("/#contact", "Contact"),
            ("terms-and-conditions.html", "Terms &amp; Conditions"),
            ("privacy-policy.html", "Privacy Policy"),
            ("data-deletion-policy.html", "Data Deletion Policy"),
            ("product-pricing.html", "Product Pricing"),
            ("refund-and-return-policy.html", "Refund &amp; Return Policy"),
            ("cancellation-policy.html", "Cancellation Policy"),
        ]),
    ]
    return ('<footer style="background:var(--brand-surface);border-top:1px solid var(--brand-border);padding:60px 0 32px;">\n'
            '  <div style="max-width:1200px;margin:0 auto;padding:0 24px;">\n'
            '    <div style="display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr 1.1fr;gap:36px;margin-bottom:48px;" class="footer-grid">\n\n'
            + brand_col.rstrip() + "\n\n" + "\n\n".join(cols) + "\n\n    </div>\n\n"
            '    <div style="border-top:1px solid var(--brand-border);padding-top:24px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;">\n'
            '      <span style="font-size:0.78rem;color:var(--text-muted);">&copy; 2026 Zepfusion Noble Path Ventures Private Limited. All rights reserved.</span>\n'
            '    </div>\n  </div>\n</footer>')


# ---------------------------------------------------------------- page processing
NAV_RE = re.compile(r'<nav id="navbar"[^>]*>.*?</nav>', re.S)
BRAND_RE = re.compile(r'<a href="[^"]*" class="nav-brand-link".*?</a>', re.S)
FOOT_RE = re.compile(r'<footer[\s>].*?</footer>', re.S)
OLD_DD_RE = re.compile(r'[ \t]*// ---- Sectors dropdown \(touch / no-hover devices\) ----\r?\n[ \t]*\(function \(\) \{.*?\}\)\(\);\r?\n', re.S)
OLD_HAM_RE = re.compile(r"[ \t]*(?:// ---- HAMBURGER ----\r?\n)?[ \t]*(?:// Hamburger\r?\n)?[ \t]*document\.getElementById\('hamburger'\)\??\.addEventListener\('click'.*?\}\);\r?\n[ \t]*document\.querySelectorAll\('\.mobile-link'\)\.forEach\(.*?\}\);\r?\n", re.S)


def brand_column(footer):
    """Return the footer's first (brand) column, from the existing footer if present."""
    m = re.search(r'(<div>\s*<div class="footer-brand-row">.*?</div>\s*</div>)\s*<div>\s*<div[^>]*>Sectors</div>', footer, re.S)
    if m:
        return m.group(1)
    m = re.search(r'(<div>\s*<div class="footer-brand-row">.*?</div>\s*</div>)\s*<div>\s*<div[^>]*>Products</div>', footer, re.S)
    if m:
        return m.group(1)
    return None


def process(path, check=False, brand_fallback=None):
    raw = open(path, "rb").read().decode("utf-8")
    s = raw.replace("\r\n", "\n")
    page = os.path.basename(path)
    nav_m = NAV_RE.search(s)
    if not nav_m:
        return None
    old_nav = nav_m.group(0)
    bm = BRAND_RE.search(old_nav)
    brand = bm.group(0) if bm else None
    if brand is None:
        raise SystemExit(f"{page}: brand link not found")
    brand = brand.replace('href="index.html"', 'href="/"').replace('href="./index.html"', 'href="/"')
    s = s[:nav_m.start()] + build_nav(brand, page) + s[nav_m.end():]

    fm = FOOT_RE.search(s)
    if fm:
        bc = brand_column(fm.group(0)) or brand_fallback
        if bc is None:
            raise SystemExit(f"{page}: footer brand column not found")
        s = s[:fm.start()] + build_footer(bc) + s[fm.end():]

    s = OLD_DD_RE.sub("", s)
    s = OLD_HAM_RE.sub("", s)

    if "styles/megamenu.css" not in s:
        m = re.search(r'<link[^>]+href="(?:\./|/)zf-styles(?:\.min)?\.css[^"]*"[^>]*>', s)
        if not m:
            raise SystemExit(f"{page}: zf-styles.css link not found")
        s = s[:m.end()] + "\n  " + CSS_TAG + s[m.end():]
    if "scripts/megamenu.js" not in s:
        i = s.rfind("</body>")
        s = s[:i] + JS_TAG + "\n" + s[i:]

    out = s.replace("\n", "\r\n")
    changed = out != raw
    if changed and not check:
        open(path, "wb").write(out.encode("utf-8"))
    return changed


def main():
    check = "--check" in sys.argv
    os.chdir(ROOT)
    base = open("ai-readiness.html", encoding="utf-8").read() if os.path.exists("ai-readiness.html") else ""
    changed = []
    for path in sorted(glob.glob("*.html")):
        r = process(path, check)
        if r:
            changed.append(path)
    print(("would change: " if check else "updated: ") + (", ".join(changed) if changed else "none"))
    return 1 if (check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
