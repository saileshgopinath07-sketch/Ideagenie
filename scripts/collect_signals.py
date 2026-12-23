#!/usr/bin/env python3
"""Collect limited public RSS/Atom items into Ideagenie's review-only inbox."""
from __future__ import annotations
import hashlib
import html
import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
FEEDS = ROOT / "data" / "feeds.json"
OUTPUT = ROOT / "data" / "signals.json"
MAX_PER_FEED = 35
MAX_TOTAL = 600

RULES = {
    "Manufacturing": ["manufactur", "factory", "plant", "industrial", "component", "electronics", "semiconductor", "machinery", "production"],
    "Energy": ["energy", "renewable", "solar", "wind", "battery", "hydrogen", "biogas", "cbg", "lpg", "power"],
    "Finance": ["bank", "finance", "fintech", "credit", "lending", "payment", "insurance", "rbi", "sebi", "capital market"],
    "Labour": ["labour", "labor", "workforce", "employment", "skilling", "apprentice", "wage", "gig worker"],
    "Logistics": ["logistics", "warehouse", "supply chain", "freight", "port", "shipping", "rail cargo", "last mile", "cold chain"],
    "AI & Technology": ["artificial intelligence", " ai ", "robot", "automation", "data centre", "datacenter", "cloud", "cyber", "digital", "technology"],
    "Healthcare": ["health", "medical device", "hospital", "pharma", "diagnostic", "biotech", "vaccine", "clinical"],
    "FMCG": ["consumer", "fmcg", "personal care", "cosmetic", "food brand", "retail", "packaged food", "beverage"],
    "Agriculture": ["agriculture", "agri", "farm", "food processing", "fertilizer", "fertiliser", "irrigation", "dairy", "fisheries"],
    "Infrastructure": ["infrastructure", "construction", "road", "highway", "metro", "water", "sewage", "urban development"],
    "Defence": ["defence", "defense", "aerospace", "drone", "military", "space launch"],
    "Government": ["scheme", "policy", "notification", "subsidy", "incentive", "grant", "tender", "government", "ministry", "pli", "procurement"],
    "Packaging": ["packaging", "sachet", "bottle", "container", "paper", "recycling", "plastic", "film", "corrugated"],
    "Services": ["service", "msme", "startup", "small business", "franchise", "outsourcing", "professional services"],
}
SIGNALS = ["tender", "investment", "funding", "grant", "subsidy", "incentive", "approved", "approval", "contract", "order", "procurement", "capacity", "expansion", "manufacturing", "plant", "factory", "pilot", "deployment", "launch", "import", "export", "localisation", "localization", "scheme", "policy", "technology", "jobs", "partnership"]


def clean(value: str) -> str:
    value = html.unescape(re.sub(r"<[^>]+>", " ", value or ""))
    return re.sub(r"\s+", " ", value).strip()


def canonical_url(value: str) -> str:
    try:
        p = urlsplit(value.strip())
        if p.scheme not in ("http", "https") or not p.netloc:
            return ""
        return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), "", ""))
    except Exception:
        return ""


def parse_date(value: str) -> str:
    if not value:
        return ""
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc).isoformat(timespec="seconds")
    except Exception:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat(timespec="seconds")
        except Exception:
            return ""


def lname(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def child_text(node, names: set[str]) -> str:
    for child in list(node):
        if lname(child.tag) in names:
            if lname(child.tag) == "link":
                return child.attrib.get("href") or "".join(child.itertext()).strip()
            return " ".join(child.itertext()).strip()
    return ""


def parse_feed(payload: bytes) -> list[dict]:
    try:
        root = ET.fromstring(payload)
    except ET.ParseError:
        # Some public feeds contain bare ampersands or invalid XML control bytes.
        text = payload.decode("utf-8", errors="replace")
        text = re.sub(r"[\\x00-\\x08\\x0B\\x0C\\x0E-\\x1F]", "", text)
        text = re.sub(r"&(?!#\\d+;|#x[0-9a-fA-F]+;|amp;|lt;|gt;|apos;|quot;)", "&amp;", text)
        root = ET.fromstring(text)
    result = []
    for node in root.iter():
        if lname(node.tag) not in ("item", "entry"):
            continue
        title = clean(child_text(node, {"title"}))
        link = child_text(node, {"link"})
        if not link:
            for child in list(node):
                if lname(child.tag) == "link" and child.attrib.get("href"):
                    link = child.attrib["href"]
                    break
        summary = clean(child_text(node, {"description", "summary", "content", "encoded"}))
        published = child_text(node, {"pubdate", "published", "updated", "date"})
        result.append({"title": title, "url": canonical_url(link), "summary": summary[:700], "publishedAt": parse_date(published)})
        if len(result) >= MAX_PER_FEED:
            break
    return result


def classify(text: str) -> tuple[list[str], int]:
    low = " " + text.lower() + " "
    found = []
    for industry, words in RULES.items():
        score = sum(len(re.findall(re.escape(word), low)) for word in words)
        if score:
            found.append((industry, score))
    found.sort(key=lambda item: (-item[1], item[0]))
    return [name for name, _ in found[:3]], found[0][1] if found else 0


def item_id(url: str, title: str) -> str:
    return hashlib.sha256((url or title.lower()).encode("utf-8")).hexdigest()[:16]


def main() -> None:
    feeds = json.loads(FEEDS.read_text(encoding="utf-8"))
    previous = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {"items": []}
    by_url = {item.get("url"): item for item in previous.get("items", []) if item.get("url")}
    run_time = datetime.now(timezone.utc).isoformat(timespec="seconds")
    log = []

    for feed in feeds:
        try:
            request = Request(feed["url"], headers={
                "User-Agent": "IdeageniePublicRSSReader/1.0",
                "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml",
            })
            with urlopen(request, timeout=12) as response:
                payload = response.read(3_000_000)
            parsed = parse_feed(payload)
            added = 0
            for entry in parsed:
                if not entry["title"] or not entry["url"]:
                    continue
                combined = entry["title"] + " " + entry["summary"]
                industries, hits = classify(combined)
                signal_hits = [term for term in SIGNALS if term in combined.lower()]
                old = by_url.get(entry["url"], {})
                by_url[entry["url"]] = {
                    "id": item_id(entry["url"], entry["title"]),
                    **entry,
                    "publisher": feed["publisher"],
                    "sourceType": feed["sourceType"],
                    "sourceTier": feed["sourceTier"],
                    "feedName": feed["name"],
                    "collectedAt": old.get("collectedAt", run_time),
                    "industries": industries,
                    "signalTerms": signal_hits[:8],
                    "triageScore": min(100, hits * 12 + len(signal_hits) * 7 + (18 if feed["sourceTier"] == "primary" else 0)),
                    "reviewStatus": old.get("reviewStatus", "needs_review"),
                    "notice": "Raw public-source signal only. Not a validated business opportunity or investment recommendation.",
                }
                if not old:
                    added += 1
            log.append({"feed": feed["name"], "status": "ok", "itemsRead": len(parsed), "newItems": added})
        except Exception as error:
            log.append({"feed": feed.get("name", feed.get("url", "unknown")), "status": "error", "error": str(error)[:240]})
        time.sleep(0.4)

    items = sorted(by_url.values(), key=lambda x: x.get("publishedAt") or x.get("collectedAt") or "", reverse=True)[:MAX_TOTAL]
    document = {
        "generatedAt": run_time,
        "runMode": "scheduled-rss-collection",
        "coverageNote": "Only configured public RSS feeds are monitored. Social platforms, paywalled sources and sources without public feeds are not covered.",
        "fetchLog": log,
        "items": items,
    }
    OUTPUT.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    succeeded = sum(1 for row in log if row["status"] == "ok")
    print(f"Ideagenie collection finished: {succeeded}/{len(log)} feeds succeeded; {len(items)} signals retained.")
    for row in log:
        print(row)
    if succeeded == 0:
        raise SystemExit("All configured feeds failed; run is marked unsuccessful.")


if __name__ == "__main__":
    main()
