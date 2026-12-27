"""
Static Portfolio Builder, Proof-Dossier Emitter & Fail-Closed Linter (SSOT v1.6)
Zero external dependencies (Python 3.10+ stdlib only).
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "site_config.json"
CASES_DATA_PATH = ROOT / "content" / "cases.json"
DOCS_DIR = ROOT / "docs"
CASES_OUT_DIR = ROOT / "cases"

PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+91[\s-]?[6-9]\d{9}|(?<!\w)[6-9]\d{9})(?!\d)")
CK_BIRLA_PATTERN = re.compile(r"\bCK\s+Birla\b", re.IGNORECASE)
B2B_SAAS_PATTERN = re.compile(r"\bB2B\s+SaaS\b", re.IGNORECASE)
SUPPLY_CHAIN_PATTERN = re.compile(r"\bSupply\s+Chain\b", re.IGNORECASE)
BANNED_STEMS_PATTERN = re.compile(
    r"\b(?:delv\w*|spearhead\w*|leverag\w*|synerg\w*|tapestr\w*|robust\w*|"
    r"pivotal|transformative|passionate\s+about|uniquely\s+positioned)\b",
    re.IGNORECASE,
)

ICON_PATHS: dict[str, str] = {
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9M13 17V5M8 17v-3"/>',
    "building": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/>',
    "workflow": '<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="15" width="6" height="6" rx="1"/><path d="M9 6h4a2 2 0 0 1 2 2v7"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "mobile": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>',
    "share": '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.59 13.51 6.83 3.98M15.41 6.51l-6.82 3.98"/>',
    "copy": '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "alert": '<circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/>',
    "user-check": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="m16 11 2 2 4-4"/>',
    "scale": '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10M12 3v18M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    "trending": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "arrow-up": '<path d="M12 19V5"/><path d="m5 12 7-7 7 7"/>',
    "external": '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>',
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    "github": '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "x-circle": '<circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>',
    "eye": '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>',
}


def icon_svg(name: str, size: int = 15) -> str:
    paths = ICON_PATHS.get(name, ICON_PATHS["grid"])
    return (
        f'<svg class="icon" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.85" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


def render_clearfare_toggle(variant: str = "card") -> str:
    extra_cls = " cf-widget--case" if variant == "case" else ""
    return f"""<div class="cf-widget{extra_cls}" data-cf-widget data-state="after">
  <div class="cf-toolbar">
    <span class="cf-route">BLR → HDO · 6E 2518 Comparison</span>
    <div class="cf-toggle-group" role="group" aria-label="Toggle checkout flow comparison">
      <button type="button" class="cf-toggle-btn" data-target="before" aria-pressed="false">Today's Drip Flow</button>
      <button type="button" class="cf-toggle-btn" data-target="after" aria-pressed="true">ClearFare All-In</button>
    </div>
  </div>

  <div class="cf-panel cf-panel--before" data-cf-panel="before" hidden>
    <div class="cf-price-col">
      <span class="cf-price-label">Headline → Payment</span>
      <span class="cf-price-main">INR 9,200 → 9,549</span>
      <span class="cf-delta cf-delta--bad">+INR 349 late fee jump</span>
    </div>
    <ul class="cf-notes-col">
      <li><strong>Trust break:</strong> Late payment jump triggers airline-direct re-checks (6E 2518 adds INR 350 fee).</li>
      <li><strong>Impact:</strong> Checkout drop-off even when final fare is competitive.</li>
    </ul>
  </div>

  <div class="cf-panel cf-panel--after" data-cf-panel="after">
    <div class="cf-price-col">
      <span class="cf-price-label">Upfront All-In Fare</span>
      <span class="cf-price-main cf-price-main--after">INR 9,549</span>
      <span class="cf-delta cf-delta--good">Zero payment jump</span>
    </div>
    <ul class="cf-notes-col">
      <li><strong>Clear protection:</strong> Transparent <strong>INR 10,745</strong> Free Cancellation comparison, zero coupon burn.</li>
      <li><strong>Sizing:</strong> Modeled ~INR 1.1 Cr annual upside across ~65,000 monthly searchers.</li>
    </ul>
  </div>
</div>"""


def flagship_schematic_svg(slug: str) -> str:
    if slug == "job-search-copilot":
        return """<svg viewBox="0 0 480 175" role="img" aria-label="Multi-model AI routing and grounded vault architecture schematic" xmlns="http://www.w3.org/2000/svg">
  <rect x="0" y="0" width="480" height="175" rx="8" fill="#132C36"/>
  <rect x="16" y="22" width="106" height="88" rx="7" fill="#1B3B48" stroke="#2D5A6C"/>
  <text x="26" y="42" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#8FC8D9">01 · INGEST</text>
  <text x="26" y="62" font-family="Inter, sans-serif" font-size="11" font-weight="600" fill="#FAF8F5">Multi-Source</text>
  <text x="26" y="78" font-family="Inter, sans-serif" font-size="9.8" fill="#C7DCE3">IMAP Thread Sync</text>
  <text x="26" y="95" font-family="Inter, sans-serif" font-size="9.5" fill="#8FC8D9">__NEXT_DATA__</text>

  <line class="svg-flow-line" x1="124" y1="66" x2="144" y2="66" stroke="#8FC8D9" stroke-width="2"/>
  <path d="M139 62 144 66 139 70" fill="none" stroke="#8FC8D9" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>

  <rect x="146" y="22" width="108" height="88" rx="7" fill="#1B3B48" stroke="#2D5A6C"/>
  <text x="156" y="42" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#8FC8D9">02 · GUARDS</text>
  <text x="156" y="62" font-family="Inter, sans-serif" font-size="11" font-weight="600" fill="#FAF8F5">Rule Filters</text>
  <text x="156" y="78" font-family="Inter, sans-serif" font-size="9.8" fill="#C7DCE3">Pre-Eval Screening</text>
  <text x="156" y="95" font-family="Inter, sans-serif" font-size="9.5" fill="#8FC8D9">Zero-token triage</text>

  <line class="svg-flow-line" x1="256" y1="66" x2="276" y2="66" stroke="#8FC8D9" stroke-width="2"/>
  <path d="M271 62 276 66 271 70" fill="none" stroke="#8FC8D9" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>

  <rect x="278" y="22" width="186" height="88" rx="7" fill="#1F4E5F" stroke="#5EA4B9"/>
  <text x="290" y="42" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#C7E8F2">03 · 4-MODEL ROUTER</text>
  <text x="290" y="62" font-family="Inter, sans-serif" font-size="11" font-weight="600" fill="#FFFFFF">Claude · Gemini · Groq</text>
  <text x="290" y="79" font-family="Inter, sans-serif" font-size="9.8" fill="#E3F2F7">Grounded Knowledge Vault</text>
  <text x="290" y="96" font-family="Inter, sans-serif" font-size="9.5" fill="#C7E8F2">Batch cache + Telegram UI</text>

  <rect x="16" y="123" width="448" height="34" rx="6" fill="#0E222A" stroke="#244857"/>
  <circle class="svg-live-dot" cx="32" cy="140" r="4" fill="#4ADE80"/>
  <text x="45" y="144" font-family="Inter, sans-serif" font-size="11" font-weight="500" fill="#FAF8F5">152/152 Regression Checks  ·  ~USD 0.50/day  ·  Google Cloud Run</text>
</svg>"""

    if slug == "pii-safe-feedback-triage":
        return """<svg viewBox="0 0 480 175" role="img" aria-label="PII-Safe Feedback Triage Pipeline schematic" xmlns="http://www.w3.org/2000/svg">
  <rect x="0" y="0" width="480" height="175" rx="8" fill="#F6F3EC"/>
  <rect x="16" y="24" width="122" height="126" rx="8" fill="#FFFFFF" stroke="#E2DDD3"/>
  <text x="26" y="44" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="600" fill="#6C7074">GOOGLE SHEETS</text>
  <text x="26" y="66" font-family="Inter, sans-serif" font-size="11.5" font-weight="600" fill="#17191A">30–50 Rows</text>
  <rect x="26" y="80" width="102" height="22" rx="4" fill="#FDECEC"/>
  <text x="32" y="94" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#9B2C2C">name@mail.com</text>
  <text x="26" y="122" font-family="Inter, sans-serif" font-size="9.5" fill="#6C7074">Raw feedback</text>
  <text x="26" y="136" font-family="Inter, sans-serif" font-size="9.5" fill="#6C7074">entries per run</text>

  <line class="svg-flow-line" x1="140" y1="87" x2="164" y2="87" stroke="#1F4E5F" stroke-width="2"/>
  <path d="M159 83 164 87 159 91" fill="none" stroke="#1F4E5F" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>

  <rect x="166" y="24" width="138" height="126" rx="8" fill="#E8F1F4" stroke="#1F4E5F" stroke-width="1.5"/>
  <text x="178" y="44" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="600" fill="#1F4E5F">PRE-LLM BOUNDARY</text>
  <text x="178" y="66" font-family="Inter, sans-serif" font-size="11.5" font-weight="600" fill="#132C36">JS Regex Scrub</text>
  <rect x="178" y="80" width="114" height="22" rx="4" fill="#132C36"/>
  <text x="188" y="94" font-family="JetBrains Mono, monospace" font-size="9" fill="#FAF8F5">[PII REDACTED]</text>
  <text x="178" y="122" font-family="Inter, sans-serif" font-size="9.5" fill="#1F4E5F">Deterministic local</text>
  <text x="178" y="136" font-family="Inter, sans-serif" font-size="9.5" fill="#1F4E5F">n8n Code node</text>

  <line class="svg-flow-line" x1="306" y1="87" x2="330" y2="87" stroke="#1F4E5F" stroke-width="2"/>
  <path d="M325 83 330 87 325 91" fill="none" stroke="#1F4E5F" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>

  <rect x="332" y="24" width="132" height="126" rx="8" fill="#FFFFFF" stroke="#E2DDD3"/>
  <text x="342" y="44" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="600" fill="#1F4E5F">GMAIL BRIEF</text>
  <text x="342" y="66" font-family="Inter, sans-serif" font-size="11.5" font-weight="600" fill="#17191A">Top-3 Themes</text>
  <text x="342" y="88" font-family="Inter, sans-serif" font-size="9.5" fill="#4D5154">Theme · Sentiment</text>
  <text x="342" y="103" font-family="Inter, sans-serif" font-size="9.5" fill="#4D5154">Severity + Quotes</text>
  <rect x="342" y="116" width="110" height="22" rx="4" fill="#EFECE4"/>
  <text x="350" y="130" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#17191A">15-row manual eval</text>
</svg>"""

    # Mathematically proportional 2-zone Shiprocket Margin Bridge:
    # Right chart plane: 0% at y=134, 15.0% at y=48 (86px total => 5.733px per 1%).
    # 11.2% Adj. EBITDA = 64px (y=70 to y=134); +3.81 pp gap = 22px stacked directly on top (y=48 to y=70).
    return """<svg viewBox="0 0 480 175" role="img" aria-label="Shiprocket Growth Drivers and Proportional Q2 FY29 Adjusted EBITDA Bridge (11.2% plus 3.81 pp gap to 15.0% target)" xmlns="http://www.w3.org/2000/svg">
  <rect x="0" y="0" width="480" height="175" rx="8" fill="#F6F3EC"/>

  <!-- Left Zone: Revenue Growth Assumptions (separate scale from EBITDA margin) -->
  <rect x="14" y="14" width="148" height="132" rx="7" fill="#FFFFFF" stroke="#E2DDD3"/>
  <text x="24" y="31" font-family="JetBrains Mono, monospace" font-size="8.3" font-weight="600" fill="#1F4E5F">GROWTH DRIVERS</text>
  <text x="24" y="43" font-family="Inter, sans-serif" font-size="8.4" fill="#6C7074">Q2 FY27–FY29 (2-yr CAGR)</text>

  <rect x="24" y="53" width="128" height="38" rx="5" fill="#F3F7F8" stroke="#DFEBEE"/>
  <text x="32" y="68" font-family="Inter, sans-serif" font-size="8.8" fill="#4D5154">Core Segment</text>
  <text x="32" y="83" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="#132C36">20.0% CAGR</text>

  <rect x="24" y="98" width="128" height="39" rx="5" fill="#E6F1F4" stroke="#C5DCE3"/>
  <text x="32" y="113" font-family="Inter, sans-serif" font-size="8.8" fill="#1F4E5F">Emerging (Protected)</text>
  <text x="32" y="128" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="#132C36">40.0% CAGR</text>

  <!-- Right Zone: Mathematically Proportional EBITDA Margin Bridge (0% to 15.0%) -->
  <rect x="172" y="14" width="294" height="132" rx="7" fill="#FFFFFF" stroke="#E2DDD3"/>
  <text x="184" y="31" font-family="JetBrains Mono, monospace" font-size="8.3" font-weight="600" fill="#1F4E5F">Q2 FY29 ADJ. EBITDA BRIDGE</text>

  <rect x="372" y="19" width="84" height="17" rx="4" fill="#FDF4E7" stroke="#E9CFA8"/>
  <text x="380" y="30.5" font-family="JetBrains Mono, monospace" font-size="8.2" font-weight="600" fill="#9A4D08">15.0% Target</text>

  <!-- Y-Axis Labels & Reference Lines -->
  <text x="184" y="51" font-family="JetBrains Mono, monospace" font-size="7.8" fill="#9A4D08">15.0%</text>
  <line x1="216" y1="48" x2="456" y2="48" stroke="#9A4D08" stroke-width="1.2" stroke-dasharray="3 3"/>

  <text x="184" y="73" font-family="JetBrains Mono, monospace" font-size="7.8" fill="#1F4E5F">11.2%</text>
  <text x="194" y="136" font-family="JetBrains Mono, monospace" font-size="7.8" fill="#6C7074">0%</text>
  <line x1="216" y1="134" x2="456" y2="134" stroke="#CCC5B7" stroke-width="1"/>

  <!-- Proportional 11.2% Adj. EBITDA Bar (height=64px of 86px) -->
  <g class="svg-bar-grow">
    <rect x="228" y="70" width="102" height="64" rx="4" fill="#1F4E5F"/>
    <text x="239" y="91" font-family="Inter, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">11.2%</text>
    <text x="239" y="106" font-family="Inter, sans-serif" font-size="9" fill="#E3F2F7">Adj. EBITDA</text>
    <text x="239" y="121" font-family="Inter, sans-serif" font-size="9" font-weight="600" fill="#8FC8D9">INR 1,209 Mn</text>
  </g>

  <!-- Bridge Connector from 11.2% top to stacked gap box -->
  <line x1="330" y1="70" x2="346" y2="70" stroke="#1F4E5F" stroke-width="1.2" stroke-dasharray="2 2"/>

  <!-- Stacked +3.81 pp Gap (height=22px sitting directly from y=48 to y=70) -->
  <rect x="346" y="48" width="102" height="22" rx="3" fill="#FDF4E7" stroke="#9A4D08" stroke-width="1.2" stroke-dasharray="3 2"/>
  <text x="360" y="62.5" font-family="Inter, sans-serif" font-size="9.5" font-weight="700" fill="#9A4D08">+3.81 pp gap</text>

  <!-- Supporting Context Box under the Gap -->
  <rect x="346" y="74" width="102" height="60" rx="3" fill="#FAF8F5" stroke="#EFECE4"/>
  <text x="355" y="93" font-family="Inter, sans-serif" font-size="8.6" font-weight="600" fill="#4D5154">Tradeoff Choice</text>
  <text x="355" y="107" font-family="Inter, sans-serif" font-size="8.2" fill="#6C7074">Preserve 40% growth</text>
  <text x="355" y="119" font-family="Inter, sans-serif" font-size="8.2" fill="#6C7074">vs. forcing 15.0%</text>

  <text x="16" y="162" font-family="Inter, sans-serif" font-size="9.2" fill="#4D5154">Public-filing bridge adjusting for consulting exits and the Social Security Code levy.</text>
</svg>"""


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def doc_exists(filename: str) -> bool:
    if not filename:
        return False
    return (DOCS_DIR / filename).is_file()


def find_avatar_file(config: dict[str, Any]) -> str | None:
    for fname in config.get("avatar_candidates", ["avatar.jpg", "avatar.jpeg", "avatar.png", "avatar.webp"]):
        if doc_exists(fname):
            return fname
    return None


def get_base_url(config: dict[str, Any]) -> str:
    custom = (config.get("custom_domain") or "").strip()
    if custom:
        return f"https://{custom.rstrip('/')}"
    return str(config["site_url"]).rstrip("/")


def strip_https(url: str) -> str:
    return re.sub(r"^https?://", "", url).rstrip("/")


def normalize_loom_embed(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    if "loom.com/share/" in url:
        return url.replace("loom.com/share/", "loom.com/embed/")
    return url


def build_favicon_href(initials: str) -> str:
    safe_initials = re.sub(r"[^A-Za-z0-9]", "", initials or "AA")[:2].upper()
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
        f"<rect width='64' height='64' rx='12' fill='%23132C36'/>"
        f"<text x='50%' y='54%' dominant-baseline='middle' text-anchor='middle' "
        f"fill='%23FAF8F5' font-family='Georgia,serif' font-size='28' font-weight='600'>"
        f"{safe_initials}</text></svg>"
    )
    return f"data:image/svg+xml,{svg}"


def render_analytics(analytics: dict[str, str]) -> str:
    snippets: list[str] = []
    cf_token = (analytics.get("cloudflare_beacon_token") or "").strip()
    gc_code = (analytics.get("goatcounter_code") or "").strip()

    if cf_token:
        snippets.append(
            f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
            f'data-cf-beacon=\'{{"token": "{esc(cf_token)}"}}\'></script>'
        )
    if gc_code:
        snippets.append(
            "<script>window.goatcounter={path:function(p){"
            "var v=new URLSearchParams(location.search).get('view');"
            "return(p==='/'&&(v==='product'||v==='strategy'||v==='enterprise'))?'/?view='+v:p;"
            "}};</script>"
        )
        snippets.append(
            f'<script data-goatcounter="https://{esc(gc_code)}.goatcounter.com/count" '
            f'async src="https://gc.zgo.at/count.js"></script>'
        )
    return "\n  ".join(snippets)


def render_head(
    config: dict[str, Any],
    title: str,
    description: str,
    canonical_path: str,
    og_type: str = "website",
    include_canonical: bool = True,
    robots_noindex: bool = False,
) -> str:
    base_url = get_base_url(config)
    canonical_url = f"{base_url}{canonical_path}"
    analytics_html = render_analytics(config.get("analytics", {}))
    favicon_href = build_favicon_href(config["profile"].get("initials", "AA"))

    og_image_file = (config.get("og_image") or "").strip()
    if og_image_file and doc_exists(og_image_file):
        og_img_url = f"{base_url}/docs/{og_image_file}"
        og_image_tags = (
            f'\n  <meta property="og:image" content="{esc(og_img_url)}">'
            f'\n  <meta name="twitter:card" content="summary_large_image">'
        )
    else:
        og_image_tags = '\n  <meta name="twitter:card" content="summary">'

    canonical_tag = (
        f'\n  <link rel="canonical" href="{esc(canonical_url)}">' if include_canonical else ""
    )
    robots_tag = (
        '\n  <meta name="robots" content="noindex, nofollow">' if robots_noindex else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">{robots_tag}{canonical_tag}
  <meta property="og:type" content="{esc(og_type)}">
  <meta property="og:site_name" content="{esc(config["profile"]["name"])}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical_url)}">{og_image_tags}
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <link rel="icon" type="image/svg+xml" href="{favicon_href}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/styles.css">
  {analytics_html}
</head>"""


def render_header(config: dict[str, Any], current: str = "home") -> str:
    profile = config["profile"]
    ui = config["ui_copy"]
    prof_href = "#professional" if current == "home" else "/#professional"
    proj_href = "#projects" if current == "home" else "/#projects"
    career_href = "#background" if current == "home" else "/#background"
    return f"""<header class="site-header" id="top">
  <a class="skip-link" href="#main-content">Skip to content</a>
  <div class="container header-inner">
    <a class="brand-link" href="/">
      <span class="brand-mark" aria-hidden="true">{esc(profile.get("initials", "AA"))}</span>
      <span>{esc(profile["name"])}</span>
    </a>
    <nav class="site-nav" aria-label="Primary navigation">
      <a href="{prof_href}">{esc(ui["nav_professional"])}</a>
      <a href="{proj_href}">{esc(ui["nav_projects"])}</a>
      <a class="nav-desktop-only" href="{career_href}">{esc(ui["nav_career"])}</a>
      <a class="nav-cta" href="mailto:{esc(profile["email"])}">{icon_svg("mail", 14)}<span>{esc(ui["nav_email"])}</span></a>
    </nav>
  </div>
</header>"""


def render_footer(config: dict[str, Any]) -> str:
    profile = config["profile"]
    ui = config["ui_copy"]
    return f"""<footer class="site-footer">
  <div class="container footer-inner">
    <div>
      <strong>{esc(profile["name"])}</strong> · {esc(profile["location"])}
    </div>
    <div class="footer-links">
      <a class="utility-link" href="/work-samples.html">{icon_svg("file", 14)}<span>{esc(ui["brief_link_label"])}</span></a>
      <a class="utility-link" href="#top">{icon_svg("arrow-up", 14)}<span>Back to top</span></a>
    </div>
  </div>
</footer>
<div id="sr-status" class="sr-only" aria-live="polite" aria-atomic="true"></div>"""


def resolve_secondary_shelf(
    config: dict[str, Any], report: dict[str, list[str]]
) -> tuple[bool, list[tuple[dict[str, Any], bool]]]:
    shelf_cfg = config["secondary_shelf"]
    resolved: list[tuple[dict[str, Any], bool]] = []
    for item in shelf_cfg["items"]:
        fname = item.get("file", "")
        if doc_exists(fname):
            report["found"].append(f"docs/{fname}")
            resolved.append((item, True))
        else:
            report["hidden"].append(f"docs/{fname} (Secondary Shelf: {item['title']})")
            if shelf_cfg.get("force_show"):
                resolved.append((item, False))

    visible_count = sum(1 for _, exists in resolved if exists)
    show = visible_count >= int(shelf_cfg.get("min_visible_items", 2)) or bool(
        shelf_cfg.get("force_show")
    )
    return show, resolved


def build_homepage(config: dict[str, Any], report: dict[str, list[str]]) -> str:
    profile = config["profile"]
    ui = config["ui_copy"]
    email = esc(profile["email"])

    og_file = (config.get("og_image") or "").strip()
    if og_file:
        if doc_exists(og_file):
            report["found"].append(f"docs/{og_file} (OpenGraph social preview card)")
        else:
            report["hidden"].append(f"docs/{og_file} (optional 1200x630 OpenGraph preview card)")

    avatar_file = find_avatar_file(config)
    if avatar_file:
        report["found"].append(f"docs/{avatar_file} (Hero headshot)")
        avatar_inner = f'<img src="/docs/{esc(avatar_file)}" alt="{esc(profile["name"])} portrait">'
    else:
        report["hidden"].append("docs/avatar.jpg (optional Hero headshot — showing AA crest fallback)")
        avatar_inner = f'<span class="operator-crest" aria-hidden="true">{esc(profile.get("initials", "AA"))}</span>'

    op_card = profile["operator_card"]
    ledger_rows = "".join(
        f'<div class="operator-ledger-row"><dt>{esc(row["label"])}</dt><dd>{esc(row["value"])}</dd></div>'
        for row in op_card["ledger"]
    )

    tabs_html: list[str] = []
    default_caption = ""
    for idx, lens in enumerate(ui["lenses"]):
        is_first = idx == 0
        if is_first:
            default_caption = lens["caption"]
        tabs_html.append(
            f'<button type="button" role="tab" class="lens-tab" '
            f'id="tab-{esc(lens["id"])}" data-lens="{esc(lens["id"])}" '
            f'data-caption="{esc(lens["caption"])}" '
            f'aria-selected="{"true" if is_first else "false"}" '
            f'tabindex="{"0" if is_first else "-1"}">'
            f'{icon_svg(lens.get("icon", "grid"), 14)}<span>{esc(lens["label"])}</span></button>'
        )

    impact_items_html: list[str] = []
    for item in config["impact_strip"]:
        cnt = item.get("count")
        count_attrs = ""
        if cnt:
            count_attrs = (
                f' data-count-from="{esc(cnt["from"])}"'
                f' data-count-to="{esc(cnt["to"])}"'
                f' data-count-prefix="{esc(cnt["prefix"])}"'
                f' data-count-suffix="{esc(cnt["suffix"])}"'
                f' data-count-comma="{"true" if cnt.get("comma") else "false"}"'
            )
        impact_items_html.append(
            f"""<div class="impact-item">
        <div class="impact-top">
          {icon_svg(item.get("icon", "chart"), 15)}
          <span class="impact-metric"{count_attrs}>{esc(item["metric"])}</span>
        </div>
        <span class="impact-label">{esc(item["label"])}</span>
      </div>"""
        )

    flagship_cards_html: list[str] = []
    for idx, fs in enumerate(config["flagships"]):
        orders = fs["lens_order"]
        slug = fs["slug"]
        case_href = f"/cases/{esc(slug)}.html"
        delay = idx * 60

        screenshot_file = fs.get("screenshot", "")
        if screenshot_file and doc_exists(screenshot_file):
            visual_block = (
                f'<a class="card-visual" href="{case_href}" aria-label="Open {esc(fs["title"])} decision memo">'
                f'<img src="/docs/{esc(screenshot_file)}" alt="{esc(fs["title"])} preview" loading="lazy"></a>'
            )
        elif slug == "clearfare-easemytrip":
            visual_block = (
                f'<div class="card-visual card-visual--interactive">{render_clearfare_toggle("card")}</div>'
            )
        else:
            visual_block = (
                f'<a class="card-visual" href="{case_href}" aria-label="Open {esc(fs["title"])} decision memo">'
                f'{flagship_schematic_svg(slug)}</a>'
            )

        deliverable_html = (
            f'<span class="deliverable-tag">{esc(fs["deliverable_tag"])}</span>'
            if fs.get("deliverable_tag")
            else ""
        )
        lead_html = (
            f'<span class="lead-metric-badge">{esc(fs["lead_metric"])}</span>'
            if fs.get("lead_metric")
            else ""
        )
        sub_metrics_html = "".join(
            f'<span class="sub-metric-item">{esc(m)}</span>' for m in fs.get("metrics", [])
        )

        secondary_actions: list[str] = []
        if fs.get("live_link"):
            ll = fs["live_link"]
            secondary_actions.append(
                f'<a class="card-action-secondary" href="{esc(ll["url"])}" target="_blank" rel="noopener noreferrer">'
                f'<span>{esc(ll["label"])}</span>{icon_svg("external", 13)}</a>'
            )
        else:
            for art in fs.get("local_artifacts", []):
                if doc_exists(art["file"]):
                    secondary_actions.append(
                        f'<a class="card-action-secondary" href="/docs/{esc(art["file"])}" target="_blank" rel="noopener noreferrer">'
                        f'<span>{esc(art["label"])}</span>{icon_svg("external", 13)}</a>'
                    )
                    break

        secondary_block = (
            f'<div class="card-action-secondary-group">{"".join(secondary_actions)}</div>'
            if secondary_actions
            else ""
        )

        flagship_cards_html.append(
            f"""<article class="card card--flagship" data-reveal style="--reveal-delay: {delay}ms;"
        data-order-all="{orders["all"]}"
        data-order-product="{orders["product"]}"
        data-order-strategy="{orders["strategy"]}"
        data-order-enterprise="{orders["enterprise"]}">
        {visual_block}
        <div class="card-body">
          <div class="card-meta-row">
            <p class="card-tag">{icon_svg(fs.get("icon", "grid"), 13)}<span>{esc(fs["category"])}</span></p>
            {deliverable_html}
          </div>
          <h3 class="card-title"><a href="{case_href}">{esc(fs["title"])}</a></h3>
          <p class="card-desc">{esc(fs["summary"])}</p>
          <div class="card-metrics-block">
            {lead_html}{sub_metrics_html}
          </div>
        </div>
        <div class="card-actions">
          <a class="card-action-primary" href="{case_href}">
            <span>{esc(ui["read_memo_label"])}</span>
            <span class="arrow-shift" aria-hidden="true">{icon_svg("arrow-right", 14)}</span>
          </a>
          {secondary_block}
        </div>
      </article>"""
        )

    ent = config["enterprise"]
    anchor = ent["anchor"]
    anchor_pills = "".join(f"<li>{esc(m)}</li>" for m in anchor["metrics"])

    ent_cards_html: list[str] = []
    for idx, item in enumerate(ent["initiatives"]):
        orders = item["lens_order"]
        pills = "".join(f"<li>{esc(m)}</li>" for m in item["metrics"])
        delay = idx * 55
        ent_cards_html.append(
            f"""<article class="card card--enterprise" data-reveal style="--reveal-delay: {delay}ms;"
        data-order-all="{orders["all"]}"
        data-order-product="{orders["product"]}"
        data-order-strategy="{orders["strategy"]}"
        data-order-enterprise="{orders["enterprise"]}">
        <div class="ent-card-head">
          <span class="ent-icon-badge" aria-hidden="true">{icon_svg(item.get("icon", "building"), 17)}</span>
          <p class="card-tag">{esc(item["tag"])}</p>
        </div>
        <h3 class="card-title">{esc(item["title"])}</h3>
        <p class="card-desc">{esc(item["description"])}</p>
        <ul class="metric-pills">{pills}</ul>
      </article>"""
        )

    show_shelf, resolved_shelf = resolve_secondary_shelf(config, report)
    shelf_section_html = ""
    if show_shelf:
        rows = []
        for item, exists in resolved_shelf:
            links: list[str] = []
            if exists:
                p_label = item.get("primary_label", "Open PDF")
                links.append(
                    f'<a class="utility-link" href="/docs/{esc(item["file"])}" target="_blank" rel="noopener noreferrer">'
                    f'<span>{esc(p_label)}</span>{icon_svg("external", 13)}</a>'
                )
            sec_file = item.get("secondary_file", "")
            if sec_file and doc_exists(sec_file):
                report["found"].append(f"docs/{sec_file}")
                s_label = item.get("secondary_label", "Full Document")
                links.append(
                    f'<a class="utility-link" href="/docs/{esc(sec_file)}" target="_blank" rel="noopener noreferrer">'
                    f'<span>{esc(s_label)}</span>{icon_svg("external", 13)}</a>'
                )
            link_html = "".join(links) if links else '<span class="bg-period">Available on request</span>'
            rows.append(
                f"""<li class="shelf-row">
          <div class="shelf-main">
            <span class="shelf-title">{esc(item["title"])}</span>
            <span class="shelf-focus">— {esc(item["focus"])}</span>
          </div>
          <div class="card-action-secondary-group">{link_html}</div>
        </li>"""
            )
        shelf_section_html = f"""<div class="container">
      <section class="portfolio-section" id="secondary-work" aria-labelledby="shelf-heading" data-reveal>
        <div class="section-header">
          <p class="section-kicker">{esc(ui["shelf_kicker"])}</p>
          <h2 class="section-title" id="shelf-heading">{esc(ui["shelf_heading"])}</h2>
          <p class="section-subtitle">{esc(ui["shelf_subtitle"])}</p>
        </div>
        <ul class="shelf-list">
          {"".join(rows)}
        </ul>
      </section>
    </div>"""

    stack_cards_html = []
    for grp in config.get("core_stack", []):
        items_li = "".join(f"<li>{esc(x)}</li>" for x in grp["items"])
        stack_cards_html.append(
            f"""<div class="stack-group">
        <p class="stack-group-head">{icon_svg(grp.get("icon", "grid"), 14)}<span>{esc(grp["group"])}</span></p>
        <ul class="stack-pills">{items_li}</ul>
      </div>"""
        )
    stack_section_html = f"""<section class="stack-section" id="stack" aria-labelledby="stack-heading" data-reveal>
      <div class="container">
        <div class="section-header" style="margin-bottom: 0.9rem;">
          <p class="section-kicker">{esc(ui["stack_kicker"])}</p>
          <h2 class="section-title" id="stack-heading">{esc(ui["stack_heading"])}</h2>
        </div>
        <div class="stack-grid">
          {"".join(stack_cards_html)}
        </div>
      </div>
    </section>"""

    bg_rows_html: list[str] = []
    for row in config["background"]:
        node_cls = "timeline-node timeline-node--active" if row.get("active") else "timeline-node"
        bg_rows_html.append(
            f"""<div class="bg-row">
        <span class="{node_cls}" aria-hidden="true"></span>
        <div class="bg-period">{esc(row["period"])}</div>
        <div>
          <span class="bg-org">{esc(row["org"])}</span> · <span class="bg-role">{esc(row["role"])}</span>
          <div class="bg-detail">{esc(row["detail"])}</div>
        </div>
      </div>"""
        )

    testimonials = config.get("testimonials", [])
    testimonials_html = ""
    if testimonials:
        t_cards = []
        for t in testimonials:
            link_part = ""
            if t.get("linkedin_url"):
                link_part = (
                    f'<a class="utility-link" href="{esc(t["linkedin_url"])}" target="_blank" rel="noopener noreferrer">'
                    f'{icon_svg("linkedin", 13)}<span>Profile</span></a>'
                )
            t_cards.append(
                f"""<figure class="testimonial-card" data-reveal>
          <blockquote class="testimonial-quote">“{esc(t["quote"])}”</blockquote>
          <figcaption class="testimonial-author">
            <span><strong>{esc(t["name"])}</strong> · {esc(t["role"])}, {esc(t["org"])}</span>
            {link_part}
          </figcaption>
        </figure>"""
            )
        testimonials_html = f"""<section class="portfolio-section" id="endorsements" aria-labelledby="endorsements-heading" data-reveal>
        <div class="section-header">
          <p class="section-kicker">{esc(ui["testimonials_kicker"])}</p>
          <h2 class="section-title" id="endorsements-heading">{esc(ui["testimonials_heading"])}</h2>
          <p class="section-subtitle">{esc(ui["testimonials_subtitle"])}</p>
        </div>
        <div class="testimonial-grid">
          {"".join(t_cards)}
        </div>
      </section>"""
        report["found"].append(f"{len(testimonials)} peer/stakeholder note(s) rendered")
    else:
        report["hidden"].append("testimonials[] in site_config.json (empty — Perspectives section auto-hidden)")

    ap = config["approach"]
    pillars_html = "".join(
        f"""<article class="pillar-card" data-reveal style="--reveal-delay: {idx * 60}ms;">
          <div class="pillar-top">
            <span class="pillar-num">{esc(p["num"])}</span>
            <span class="pillar-icon" aria-hidden="true">{icon_svg(p.get("icon", "chart"), 17)}</span>
          </div>
          <h3 class="pillar-title">{esc(p["title"])}</h3>
          <p class="pillar-desc">{esc(p["desc"])}</p>
        </article>"""
        for idx, p in enumerate(ap["pillars"])
    )

    cta = config["closing_cta"]
    closing_cta_html = f"""<section class="closing-cta-wrap no-print" id="contact" aria-labelledby="closing-cta-heading" data-reveal>
      <div class="container">
        <div class="closing-cta">
          <p class="closing-cta-kicker"><span class="live-dot" aria-hidden="true"></span><span>{esc(cta["kicker"])}</span></p>
          <h2 class="closing-cta-title" id="closing-cta-heading">{esc(cta["headline"])}</h2>
          <p class="closing-cta-sub">{esc(cta["subtitle"])}</p>
          <div class="closing-cta-actions">
            <a class="btn btn--light" href="mailto:{email}">{icon_svg("mail", 15)}<span>{esc(cta["primary_label"])}</span></a>
            <button type="button" class="btn btn--dark-outline" data-copy-email="{email}" aria-label="Copy email address">{icon_svg("copy", 14)}<span data-btn-label>{esc(cta["copy_label"])}</span></button>
            <a class="btn btn--dark-outline" href="{esc(profile["linkedin"])}" target="_blank" rel="noopener noreferrer">{icon_svg("linkedin", 14)}<span>LinkedIn</span></a>
            <a class="btn btn--dark-outline" href="{esc(profile["github"])}" target="_blank" rel="noopener noreferrer">{icon_svg("github", 14)}<span>GitHub</span></a>
          </div>
        </div>
      </div>
    </section>"""

    head = render_head(
        config,
        ui["site_title_home"],
        profile["subhead"],
        "/",
        og_type="website",
    )
    header = render_header(config, current="home")
    footer = render_footer(config)

    return f"""{head}
<body>
  {header}

  <main id="main-content">
    <section class="hero">
      <div class="container hero-grid">
        <div>
          <p class="eyebrow"><span class="eyebrow-dot" aria-hidden="true"></span><span>{esc(profile["eyebrow"])}</span></p>
          <h1 class="hero-headline">{esc(profile["headline"])}</h1>
          <p class="hero-subhead">{esc(profile["subhead"])}</p>
          <div class="hero-actions">
            <a class="btn btn--primary" href="#professional"><span>{esc(ui["hero_primary_cta"])}</span>{icon_svg("arrow-right", 15)}</a>
            <a class="btn btn--secondary" href="#projects">{icon_svg("cpu", 15)}<span>{esc(ui["hero_secondary_cta"])}</span></a>
          </div>
          <div class="utility-strip">
            <span class="email-group">
              <a class="utility-link" href="mailto:{email}">{icon_svg("mail", 14)}<span>{email}</span></a>
              <button type="button" class="copy-pill" data-copy-email="{email}" aria-label="Copy email address">{icon_svg("copy", 12)}<span data-btn-label>Copy</span></button>
            </span>
            <span class="utility-divider" aria-hidden="true">·</span>
            <a class="utility-link" href="{esc(profile["linkedin"])}" target="_blank" rel="noopener noreferrer">{icon_svg("linkedin", 14)}<span>LinkedIn</span></a>
            <span class="utility-divider" aria-hidden="true">·</span>
            <a class="utility-link" href="{esc(profile["github"])}" target="_blank" rel="noopener noreferrer">{icon_svg("github", 14)}<span>GitHub</span></a>
          </div>
        </div>

        <aside class="operator-card" aria-label="Profile overview">
          <div class="operator-top">
            <div class="operator-avatar">{avatar_inner}</div>
            <div>
              <p class="operator-name">{esc(profile["name"])}</p>
              <p class="operator-status">{esc(op_card["status_label"])}</p>
            </div>
          </div>
          <dl class="operator-ledger">
            {ledger_rows}
          </dl>
        </aside>
      </div>
    </section>

    <div class="container lens-bar-wrap no-print">
      <div class="lens-bar">
        <div class="lens-scroll-wrap">
          <div class="lens-tabs" id="lens-tablist" role="tablist" aria-label="Filter view by focus area">
            <span class="lens-slider-pill" id="lens-slider-pill" aria-hidden="true"></span>
            {"".join(tabs_html)}
          </div>
        </div>
        <button type="button" class="share-view-btn" id="share-view-btn" aria-label="Copy link to current view">{icon_svg("share", 13)}<span data-btn-label>{esc(ui["share_view_label"])}</span></button>
      </div>
      <p class="lens-caption" id="lens-caption" aria-live="polite" hidden>{esc(default_caption)}</p>
    </div>

    <div id="sections-root">
      <section class="section-band section-band--professional" id="professional" aria-labelledby="professional-heading">
        <div class="container">
          <div class="section-header" data-reveal>
            <div class="section-kicker-row">
              <p class="section-kicker">{esc(ui["professional_kicker"])}</p>
              <span class="scope-badge scope-badge--professional">{icon_svg("building", 12)}<span>{esc(ui["professional_badge"])}</span></span>
            </div>
            <h2 class="section-title" id="professional-heading">{esc(ent["company"])}</h2>
            <p class="section-subtitle">{esc(ent["role"])} · {esc(ent["context"])}</p>
          </div>

          <div class="impact-strip" id="impact-strip" aria-label="Gmmco Ltd. enterprise scale highlights">
            {"".join(impact_items_html)}
          </div>

          <div class="nda-banner" data-reveal>
            {icon_svg("lock", 15)}
            <span>{esc(ent["nda_note"])}</span>
          </div>

          <article class="card card--anchor" data-reveal>
            <div class="ent-card-head">
              <span class="ent-icon-badge" aria-hidden="true">{icon_svg(anchor.get("icon", "chart"), 17)}</span>
              <p class="card-tag">{esc(anchor["tag"])}</p>
            </div>
            <h3 class="card-title">{esc(anchor["title"])}</h3>
            <p class="card-desc">{esc(anchor["description"])}</p>
            <ul class="metric-pills">{anchor_pills}</ul>
          </article>

          <div class="card-grid" id="enterprise-grid">
            {"".join(ent_cards_html)}
          </div>
        </div>
      </section>

      <section class="section-band section-band--projects" id="projects" aria-labelledby="projects-heading">
        <div class="container">
          <div class="section-header" data-reveal>
            <div class="section-kicker-row">
              <p class="section-kicker">{esc(ui["projects_kicker"])}</p>
              <span class="scope-badge scope-badge--independent">{icon_svg("cpu", 12)}<span>{esc(ui["projects_badge"])}</span></span>
            </div>
            <h2 class="section-title" id="projects-heading">{esc(ui["projects_heading"])}</h2>
            <p class="section-subtitle">{esc(ui["projects_subtitle"])}</p>
          </div>
          <div class="card-grid" id="flagship-grid">
            {"".join(flagship_cards_html)}
          </div>
        </div>
      </section>
    </div>

    {shelf_section_html}
    {stack_section_html}

    <div class="container">
      <section class="portfolio-section" id="background" aria-labelledby="background-heading" data-reveal style="border-top: none;">
        <div class="section-header">
          <p class="section-kicker">{esc(ui["background_kicker"])}</p>
          <h2 class="section-title" id="background-heading">{esc(ui["background_heading"])}</h2>
        </div>
        <div class="timeline-list">
          {"".join(bg_rows_html)}
        </div>
      </section>

      {testimonials_html}

      <section class="portfolio-section" id="approach" aria-labelledby="approach-heading" data-reveal>
        <div class="section-header">
          <p class="section-kicker">{esc(ui["approach_kicker"])}</p>
          <h2 class="section-title" id="approach-heading">{esc(ap["heading"])}</h2>
          <p class="section-subtitle">{esc(ap["subtitle"])}</p>
        </div>
        <div class="pillar-grid">
          {pillars_html}
        </div>
      </section>
    </div>

    {closing_cta_html}
  </main>

  {footer}
  <script src="/assets/app.js"></script>
</body>
</html>
"""


def build_case_page(
    config: dict[str, Any],
    fs_meta: dict[str, Any],
    case_body: dict[str, Any],
    next_fs: dict[str, Any],
    report: dict[str, list[str]],
) -> str:
    profile = config["profile"]
    email = esc(profile["email"])
    slug = fs_meta["slug"]

    resource_btns: list[str] = []
    inline_previews_html: list[str] = []

    if fs_meta.get("live_link"):
        ll = fs_meta["live_link"]
        resource_btns.append(
            f'<a class="btn btn--primary" href="{esc(ll["url"])}" target="_blank" rel="noopener noreferrer">'
            f'<span>{esc(ll["label"])}</span>{icon_svg("external", 14)}</a>'
        )
    if fs_meta.get("secondary_link"):
        sl = fs_meta["secondary_link"]
        resource_btns.append(
            f'<a class="btn btn--secondary" href="{esc(sl["url"])}" target="_blank" rel="noopener noreferrer">'
            f'<span>{esc(sl["label"])}</span>{icon_svg("external", 14)}</a>'
        )
    for art in fs_meta.get("local_artifacts", []):
        fname = art["file"]
        if doc_exists(fname):
            report["found"].append(f"docs/{fname}")
            resource_btns.append(
                f'<a class="btn btn--secondary" href="/docs/{esc(fname)}" target="_blank" rel="noopener noreferrer">'
                f'{icon_svg("file", 14)}<span>{esc(art["label"])}</span></a>'
            )
            if art.get("inline_preview"):
                report["found"].append(f"docs/{fname} (inline preview active on {slug})")
                inline_previews_html.append(
                    f"""<details class="inline-preview-box">
      <summary class="inline-preview-summary">
        <span class="inline-preview-summary-left">{icon_svg("eye", 15)}<span>Interactive Inline Preview: {esc(art["label"])}</span></span>
        <span class="bg-period">Click to expand</span>
      </summary>
      <div class="inline-preview-body">
        <div class="inline-preview-bar">
          <span>Embedded local artifact (/docs/{esc(fname)})</span>
          <a href="/docs/{esc(fname)}" target="_blank" rel="noopener noreferrer">Open Fullscreen ↗</a>
        </div>
        <iframe class="inline-preview-frame" src="/docs/{esc(fname)}" title="{esc(art["label"])}" loading="lazy"></iframe>
      </div>
    </details>"""
                )
        else:
            suffix = " + inline preview" if art.get("inline_preview") else ""
            report["hidden"].append(f"docs/{fname} ({slug}{suffix})")

    resource_bar_html = (
        f'<div class="resource-bar">{"".join(resource_btns)}</div>' if resource_btns else ""
    )

    verified_html = ""
    if fs_meta.get("verified_date"):
        verified_html = (
            f'<p class="case-verified">{icon_svg("check-circle", 13)}<span>Live repository metrics verified: {esc(fs_meta["verified_date"])}</span></p>'
        )

    loom_embed = normalize_loom_embed(fs_meta.get("loom_url", ""))
    loom_html = ""
    if loom_embed:
        loom_html = f"""<div class="loom-wrap">
      <p class="loom-label">2-Minute Walkthrough</p>
      <div class="loom-frame-box">
        <iframe src="{esc(loom_embed)}" allowfullscreen title="2-minute walkthrough for {esc(fs_meta["title"])}"></iframe>
      </div>
    </div>"""

    screenshot_file = fs_meta.get("screenshot", "")
    if screenshot_file and doc_exists(screenshot_file):
        report["found"].append(f"docs/{screenshot_file}")
        caption = case_body.get("screenshot_caption", fs_meta["title"])
        case_visual_html = f"""<figure class="case-figure">
        <img src="/docs/{esc(screenshot_file)}" alt="{esc(caption)}" loading="lazy">
        <figcaption>{esc(caption)}</figcaption>
      </figure>"""
    elif slug == "clearfare-easemytrip":
        if screenshot_file:
            report["hidden"].append(f"docs/{screenshot_file} (optional screenshot — using interactive 2-state toggle for {slug})")
        case_visual_html = (
            f'<div class="case-schematic-frame case-schematic-frame--widget">{render_clearfare_toggle("case")}</div>'
        )
    else:
        if screenshot_file:
            report["hidden"].append(f"docs/{screenshot_file} (optional screenshot — using vector schematic for {slug})")
        case_visual_html = f'<div class="case-schematic-frame" data-reveal>{flagship_schematic_svg(slug)}</div>'

    tldr = case_body["tldr"]

    def render_paragraphs(items: list[str]) -> str:
        return "".join(f"<p>{esc(p)}</p>" for p in items)

    def render_bullets(items: list[str], css_class: str = "") -> str:
        if not items:
            return ""
        cls_attr = f' class="{css_class}"' if css_class else ""
        return f"<ul{cls_attr}>" + "".join(f"<li>{esc(b)}</li>" for b in items) + "</ul>"

    chosen_html = render_bullets(case_body["decisions"]["chosen"], "decision-list")
    rejected_html = render_bullets(case_body["decisions"]["rejected"], "decision-list")
    visual_html = case_body["execution"].get("visual_html", "")

    head = render_head(
        config,
        f'{fs_meta["title"]} — {profile["name"]}',
        fs_meta["summary"],
        f"/cases/{slug}.html",
        og_type="article",
    )
    header = render_header(config, current="case")
    footer = render_footer(config)

    return f"""{head}
<body>
  {header}
  <div class="reading-progress" id="reading-progress" aria-hidden="true"></div>

  <main id="main-content" class="container container--case case-main">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/#projects">← Back to Independent Projects</a>
    </nav>

    <header class="case-header">
      <div class="section-kicker-row">
        <p class="card-tag">{icon_svg(fs_meta.get("icon", "grid"), 13)}<span>{esc(fs_meta["category"])}</span></p>
        <span class="scope-badge scope-badge--independent">Independent Project</span>
      </div>
      <h1 class="case-title">{esc(fs_meta["title"])}</h1>
      <p class="case-subtitle">{esc(fs_meta["summary"])}</p>
      {verified_html}
      {resource_bar_html}
    </header>

    {loom_html}

    <section id="sec-tldr" aria-label="Executive TL;DR" data-reveal>
      <div class="tldr-grid">
        <div class="tldr-cell">
          <p class="tldr-label">{icon_svg("alert", 13)}<span>1. Problem</span></p>
          <p class="tldr-value">{esc(tldr["problem"])}</p>
        </div>
        <div class="tldr-cell">
          <p class="tldr-label">{icon_svg("user-check", 13)}<span>2. Ownership</span></p>
          <p class="tldr-value">{esc(tldr["ownership"])}</p>
        </div>
        <div class="tldr-cell">
          <p class="tldr-label">{icon_svg("scale", 13)}<span>3. Key Tradeoff</span></p>
          <p class="tldr-value">{esc(tldr["tradeoff"])}</p>
        </div>
        <div class="tldr-cell tldr-cell--outcome">
          <p class="tldr-label">{icon_svg("trending", 13)}<span>4. Outcome / Sizing</span></p>
          <p class="tldr-value">{esc(tldr["outcome"])}</p>
        </div>
      </div>
    </section>

    <section class="memo-section" id="sec-context" data-reveal>
      <h2 class="memo-heading"><span class="memo-num">01</span><span>Context &amp; Problem</span></h2>
      {render_paragraphs(case_body["context"]["paragraphs"])}
      {render_bullets(case_body["context"].get("bullets", []))}
    </section>

    <section class="memo-section" id="sec-decisions" data-reveal>
      <h2 class="memo-heading"><span class="memo-num">02</span><span>Key Decisions &amp; What I Rejected</span></h2>
      {render_paragraphs(case_body["decisions"].get("intro", []))}
      <div class="decision-grid">
        <div class="decision-card decision-card--chosen">
          <h3>{icon_svg("check-circle", 15)}<span>Chosen Path</span></h3>
          {chosen_html}
        </div>
        <div class="decision-card decision-card--rejected">
          <h3>{icon_svg("x-circle", 15)}<span>Rejected Alternatives</span></h3>
          {rejected_html}
        </div>
      </div>
    </section>

    <section class="memo-section" id="sec-built" data-reveal>
      <h2 class="memo-heading"><span class="memo-num">03</span><span>What I Built / Executed</span></h2>
      {render_paragraphs(case_body["execution"]["paragraphs"])}
      {case_visual_html}
      {"".join(inline_previews_html)}
      {visual_html}
    </section>

    <section class="memo-section" id="sec-eval" data-reveal>
      <h2 class="memo-heading"><span class="memo-num">04</span><span>Evaluation, Failure Modes &amp; Iterations</span></h2>
      {render_paragraphs(case_body["evaluation"]["paragraphs"])}
      {render_bullets(case_body["evaluation"].get("bullets", []))}
    </section>

    <section class="memo-section" id="sec-outcome" data-reveal>
      <h2 class="memo-heading"><span class="memo-num">05</span><span>Outcome &amp; What I Would Do Differently</span></h2>
      {render_paragraphs(case_body["outcome"]["paragraphs"])}
      {render_bullets(case_body["outcome"].get("bullets", []))}
    </section>

    <aside class="author-strip" aria-label="Author bio and contact" data-reveal>
      <p><strong>{esc(profile["author_bio_line"])}</strong></p>
      <div class="utility-strip">
        <span class="email-group">
          <a class="utility-link" href="mailto:{email}">{icon_svg("mail", 14)}<span>{email}</span></a>
          <button type="button" class="copy-pill" data-copy-email="{email}" aria-label="Copy email address">{icon_svg("copy", 12)}<span data-btn-label>Copy</span></button>
        </span>
        <span class="utility-divider" aria-hidden="true">·</span>
        <a class="utility-link" href="{esc(profile["linkedin"])}" target="_blank" rel="noopener noreferrer">{icon_svg("linkedin", 14)}<span>LinkedIn</span></a>
        <span class="utility-divider" aria-hidden="true">·</span>
        <a class="utility-link" href="{esc(profile["github"])}" target="_blank" rel="noopener noreferrer">{icon_svg("github", 14)}<span>GitHub</span></a>
      </div>
    </aside>

    <nav class="case-nav-footer" aria-label="Case study navigation">
      <a href="/#projects">← All Independent Projects</a>
      <a href="/cases/{esc(next_fs["slug"])}.html">Next: {esc(next_fs["title"])} →</a>
    </nav>
  </main>

  {footer}
  <script src="/assets/app.js"></script>
</body>
</html>
"""


def build_work_samples_page(config: dict[str, Any]) -> str:
    """1-Page Clickable Proof Dossier (noindex, neutral domains, ~60% Independent Proof)."""
    profile = config["profile"]
    ui = config["ui_copy"]
    base_url = get_base_url(config)
    base_short = strip_https(base_url)

    kpi_cells = "".join(
        f"""<div class="brief-kpi">
        <span class="brief-kpi-val">{esc(k["metric"])}</span>
        <span class="brief-kpi-lbl">{esc(k["label"])}</span>
      </div>"""
        for k in config["impact_strip"]
    )

    fs_cards: list[str] = []
    for fs in config["flagships"]:
        case_href = f'{base_url}/cases/{fs["slug"]}.html'
        links = [
            f'<a href="{esc(case_href)}" target="_blank" rel="noopener noreferrer">Decision Memo ↗</a>'
        ]
        if fs.get("live_link"):
            ll = fs["live_link"]
            links.append(
                f'<a href="{esc(ll["url"])}" target="_blank" rel="noopener noreferrer">{esc(ll["label"])} ↗</a>'
            )
        else:
            for art in fs.get("local_artifacts", []):
                if doc_exists(art["file"]):
                    links.append(
                        f'<a href="{esc(base_url)}/docs/{esc(art["file"])}" target="_blank" rel="noopener noreferrer">{esc(art["label"])} ↗</a>'
                    )
                    break

        fs_cards.append(
            f"""<div class="brief-mini-card brief-mini-card--proof">
        <div class="brief-mini-top">
          <p class="brief-mini-title">{esc(fs["title"])}</p>
          <span class="brief-mini-tag">{esc(fs.get("deliverable_tag") or fs["category"])}</span>
        </div>
        <p class="brief-mini-desc">{esc(fs.get("print_summary") or fs["summary"])}</p>
        <div class="brief-mini-links">
          {" ".join(links)}
        </div>
      </div>"""
        )

    ent = config["enterprise"]
    ent_lines = [
        f'<li><strong>{esc(ent["anchor"]["title"])}:</strong> {esc(ent["anchor"].get("print_line") or ent["anchor"]["description"])}</li>'
    ]
    for item in ent["initiatives"]:
        ent_lines.append(
            f'<li><strong>{esc(item["title"])}:</strong> {esc(item.get("print_line") or item["description"])}</li>'
        )

    stack_summary = " · ".join(
        item for grp in config.get("core_stack", []) for item in grp["items"][:3]
    )

    head = render_head(
        config,
        ui["site_title_samples"],
        ui["site_desc_samples"],
        "/work-samples.html",
        og_type="website",
        robots_noindex=True,
    )
    header = render_header(config, current="samples")
    footer = render_footer(config)

    return f"""{head}
<body>
  {header}

  <main id="main-content" class="container">
    <div class="brief-toolbar-wrap no-print">
      <a class="utility-link" href="/">← Back to Homepage</a>
      <button type="button" class="btn btn--primary" onclick="window.print()">{icon_svg("file", 15)}<span>{esc(ui["print_button_label"])}</span></button>
    </div>

    <article class="brief-sheet" aria-label="1-Page Executive Proof Dossier">
      <header class="brief-banner">
        <div class="brief-banner-top">
          <div class="brief-identity">
            <h1>{esc(profile["name"])}</h1>
            <p class="brief-role">Senior Manager, Corporate Strategy · Gmmco Ltd. (CKA Birla Group) · {esc(profile["location"])}</p>
          </div>
          <div class="brief-contact-grid">
            <a href="mailto:{esc(profile["email"])}">{esc(profile["email"])}</a>
            <a href="{esc(base_url)}" target="_blank" rel="noopener noreferrer">{esc(base_short)}</a>
            <a href="{esc(profile["linkedin"])}" target="_blank" rel="noopener noreferrer">{esc(profile.get("linkedin_short", "linkedin.com/in/anshu-ankit"))}</a>
            <a href="{esc(profile["github"])}" target="_blank" rel="noopener noreferrer">{esc(profile.get("github_short", "github.com/anshu-ankit-in"))}</a>
          </div>
        </div>
        <p class="brief-scope-line"><strong>Operating Domains:</strong> {esc(profile["operating_domains"])}</p>
      </header>

      <div class="brief-kpi-bar" aria-label="Enterprise scale highlights">
        {kpi_cells}
      </div>

      <div class="brief-body">
        <section class="brief-section">
          <div class="brief-sec-head">
            <h2>01 · Independent Projects &amp; Clickable Proof</h2>
            <span class="brief-sec-note">Full 6-part decision memos live at {esc(base_short)}</span>
          </div>
          <div class="brief-grid-2">
            {"".join(fs_cards)}
          </div>
        </section>

        <section class="brief-section">
          <div class="brief-sec-head">
            <h2>02 · Professional Scope — {esc(ent["company"])}</h2>
            <span class="brief-sec-note">NDA-Safe Summary · May 2023 – Present</span>
          </div>
          <ul class="brief-compact-list">
            {"".join(ent_lines)}
          </ul>
        </section>

        <section class="brief-section brief-bottom-grid">
          <div>
            <div class="brief-sec-head">
              <h2>03 · Career Lineage</h2>
            </div>
            <ul class="brief-meta-list">
              <li><strong>Gmmco Ltd. (CKA Birla Group)</strong> — Sr. Manager, Corporate Strategy (May 2023 – Present). CSO &amp; CEO Office across 4 SBUs.</li>
              <li><strong>Inflection Point Ventures (IPV)</strong> — VC Analyst Intern (2-month MBA internship, Apr – Jun 2022).</li>
              <li><strong>SB Energy Ltd.</strong> — Operations Analyst (Jan 2018 – Jun 2020). Mumbai-based Indian EPC; greenfield solar site launches &amp; operations.</li>
            </ul>
          </div>
          <div>
            <div class="brief-sec-head">
              <h2>04 · Education, Credentials &amp; Stack</h2>
            </div>
            <ul class="brief-meta-list">
              <li><strong>MBA (Strategy &amp; Finance)</strong> — IIM Kozhikode (2021–2023)</li>
              <li><strong>B.Tech (Engineering Physics)</strong> — NIT Calicut (2013–2017) · <strong>CFA Level 1 Cleared</strong></li>
              <li><strong>Core Stack:</strong> {esc(stack_summary)}</li>
            </ul>
          </div>
        </section>
      </div>
    </article>
  </main>

  {footer}
  <script src="/assets/app.js"></script>
</body>
</html>
"""


def build_404_page(config: dict[str, Any]) -> str:
    profile = config["profile"]
    ui = config["ui_copy"]
    head = render_head(
        config,
        f'Page Not Found — {profile["name"]}',
        ui["not_found_desc"],
        "/404.html",
        og_type="website",
        include_canonical=False,
        robots_noindex=True,
    )
    return f"""{head}
<body>
  <main class="container container--case" style="padding-block: 4rem;">
    <p class="eyebrow">{esc(ui["not_found_eyebrow"])}</p>
    <h1 class="case-title">{esc(ui["not_found_title"])}</h1>
    <p class="case-subtitle">{esc(ui["not_found_desc"])}</p>
    <div class="hero-actions">
      <a class="btn btn--primary" href="/">{esc(ui["not_found_home_cta"])}</a>
      <a class="btn btn--secondary" href="/work-samples.html">{esc(ui["brief_link_label"])}</a>
    </div>
  </main>
</body>
</html>
"""


def strip_tags_for_lint(raw_html: str) -> str:
    cleaned = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", raw_html, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    return html.unescape(cleaned)


def count_case_narrative_words(case_body: dict[str, Any]) -> int:
    """Counts only narrative JSON prose fields (excludes SVGs, tables, and UI labels)."""
    chunks: list[str] = []
    chunks.extend(case_body["context"].get("paragraphs", []))
    chunks.extend(case_body["context"].get("bullets", []))
    chunks.extend(case_body["decisions"].get("intro", []))
    chunks.extend(case_body["decisions"].get("chosen", []))
    chunks.extend(case_body["decisions"].get("rejected", []))
    chunks.extend(case_body["execution"].get("paragraphs", []))
    chunks.extend(case_body["evaluation"].get("paragraphs", []))
    chunks.extend(case_body["evaluation"].get("bullets", []))
    chunks.extend(case_body["outcome"].get("paragraphs", []))
    chunks.extend(case_body["outcome"].get("bullets", []))
    return len(re.findall(r"\b[\w'-]+\b", " ".join(chunks)))


def validate_schema(config: dict[str, Any], cases_data: dict[str, Any] | None) -> list[str]:
    errors: list[str] = []
    required_top = [
        "site_url", "profile", "ui_copy", "impact_strip", "core_stack",
        "flagships", "enterprise", "secondary_shelf",
        "background", "approach", "closing_cta",
    ]
    for key in required_top:
        if key not in config:
            errors.append(f"site_config.json missing required top-level key: '{key}'")

    profile = config.get("profile", {})
    for key in ["name", "location", "email", "linkedin", "github", "headline", "subhead", "operator_card", "operating_domains"]:
        if not profile.get(key):
            errors.append(f"site_config.json profile missing required field: '{key}'")

    if cases_data is not None:
        required_case_keys = ["tldr", "context", "decisions", "execution", "evaluation", "outcome"]
        for fs in config.get("flagships", []):
            slug = fs["slug"]
            if slug not in cases_data:
                errors.append(f"content/cases.json missing flagship slug: '{slug}'")
                continue
            body = cases_data[slug]
            for ck in required_case_keys:
                if ck not in body:
                    errors.append(f"content/cases.json['{slug}'] missing required section: '{ck}'")
            if all(ck in body for ck in required_case_keys):
                wc = count_case_narrative_words(body)
                if wc < 500 or wc > 800:
                    errors.append(
                        f"content/cases.json['{slug}'] narrative word count is {wc} (SSOT requires 500–800 words)."
                    )
    return errors


def lint_generated_html(generated_files: dict[str, str]) -> list[str]:
    errors: list[str] = []
    for rel_path, raw_html in generated_files.items():
        visible_text = strip_tags_for_lint(raw_html)

        if "₹" in raw_html:
            errors.append(f"[{rel_path}] Forbidden rupee symbol '₹' detected (use 'INR').")

        phone_match = PHONE_PATTERN.search(visible_text)
        if phone_match:
            errors.append(f"[{rel_path}] Possible mobile/phone number detected: '{phone_match.group(0)}'.")

        if CK_BIRLA_PATTERN.search(visible_text):
            errors.append(f"[{rel_path}] Forbidden 'CK Birla' detected (must be 'CKA Birla Group').")

        if B2B_SAAS_PATTERN.search(visible_text):
            errors.append(f"[{rel_path}] Forbidden domain claim 'B2B SaaS' detected.")

        if SUPPLY_CHAIN_PATTERN.search(visible_text):
            errors.append(f"[{rel_path}] Forbidden domain claim 'Supply Chain' detected.")

        for match in BANNED_STEMS_PATTERN.finditer(visible_text):
            errors.append(f"[{rel_path}] Banned buzzword stem detected: '{match.group(0)}'.")

    return errors


def main() -> None:
    if not CONFIG_PATH.is_file():
        print("[ERROR] site_config.json not found.", file=sys.stderr)
        sys.exit(1)

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    cases_data: dict[str, Any] | None = None
    if CASES_DATA_PATH.is_file():
        cases_data = json.loads(CASES_DATA_PATH.read_text(encoding="utf-8-sig"))

    schema_errors = validate_schema(config, cases_data)
    if schema_errors:
        print("\n[LINT FAILED — SCHEMA / WORD-COUNT ERRORS]", file=sys.stderr)
        for err in schema_errors:
            print(f"  x {err}", file=sys.stderr)
        sys.exit(1)

    DOCS_DIR.mkdir(exist_ok=True)
    CASES_OUT_DIR.mkdir(exist_ok=True)

    report: dict[str, list[str]] = {"found": [], "hidden": []}
    generated_files: dict[str, str] = {}

    generated_files["index.html"] = build_homepage(config, report)
    generated_files["work-samples.html"] = build_work_samples_page(config)
    generated_files["404.html"] = build_404_page(config)

    built_cases = 0
    if cases_data is not None:
        flagships = config["flagships"]
        for idx, fs in enumerate(flagships):
            slug = fs["slug"]
            next_fs = flagships[(idx + 1) % len(flagships)]
            generated_files[f"cases/{slug}.html"] = build_case_page(
                config, fs, cases_data[slug], next_fs, report
            )
            built_cases += 1

    lint_errors = lint_generated_html(generated_files)
    if lint_errors:
        print("\n[LINT FAILED — BUILD ABORTED (FAIL-CLOSED)]", file=sys.stderr)
        for err in lint_errors:
            print(f"  x {err}", file=sys.stderr)
        sys.exit(1)

    for rel_path, content in generated_files.items():
        out_path = ROOT / rel_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")

    (ROOT / ".nojekyll").write_text("", encoding="utf-8")

    custom_domain = (config.get("custom_domain") or "").strip()
    cname_path = ROOT / "CNAME"
    if custom_domain:
        cname_path.write_text(custom_domain + "\n", encoding="utf-8")
    elif cname_path.exists():
        cname_path.unlink()

    print("\nBuild & fail-closed lint PASSED (exit 0).")
    print(f"  Generated: index.html, work-samples.html, 404.html, .nojekyll, and {built_cases} case page(s).")
    if report["found"]:
        print("  Active /docs/ & optional slots:")
        for item in sorted(set(report["found"])):
            print(f"    + {item}")
    if report["hidden"]:
        print("  Auto-hidden slots (zero 404s):")
        for item in sorted(set(report["hidden"])):
            print(f"    - {item}")


if __name__ == "__main__":
    main()