import hashlib
import urllib.robotparser
from datetime import datetime, timezone
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup

OFFICIAL_SOURCES = [
    {"id": "org-iitd", "name": "IIT Delhi SRFP", "url": "https://srfp.iitd.ac.in/"},
    {"id": "org-iitm", "name": "IIT Madras SFP", "url": "https://ssp.iitm.ac.in/summer-fellowship-registration"},
    {"id": "org-nitr", "name": "NIT Rourkela SIP", "url": "https://eapplication.nitrkl.ac.in/internship/"},
    {"id": "org-iiith", "name": "IIIT Hyderabad Programs", "url": "https://www.iiit.ac.in/programs/"},
    {"id": "org-isro", "name": "ISRO Internship Scheme", "url": "https://www.isro.gov.in/InternshipAndProjects.html"},
    {"id": "org-ethz", "name": "ETH Zurich SSRF", "url": "https://inf.ethz.ch/studies/summer-research-fellowship.html"},
]

source_state = {}
monitoring_logs = []


def is_allowed_by_robots(url: str, user_agent: str = "InternTrackAI-Bot/1.0") -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        return True


async def check_official_sources():
    """Polls permitted official internship pages, respects robots.txt, and hashes text to detect updates."""
    now = datetime.now(timezone.utc).isoformat()
    async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
        for src in OFFICIAL_SOURCES:
            url = src["url"]
            if not is_allowed_by_robots(url):
                monitoring_logs.append({
                    "source": src["name"],
                    "timestamp": now,
                    "result": "Skipped (disallowed by robots.txt)",
                    "changed": False,
                })
                continue
            try:
                resp = await client.get(url, headers={"User-Agent": "InternTrackAI-Monitor/1.0"})
                if resp.status_code != 200:
                    monitoring_logs.append({
                        "source": src["name"],
                        "timestamp": now,
                        "result": f"HTTP {resp.status_code} — manual check recommended",
                        "changed": False,
                    })
                    continue
                soup = BeautifulSoup(resp.text, "html.parser")
                text = " ".join(soup.get_text(" ", strip=True).split())
                digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
                prev = source_state.get(src["id"])
                changed = prev is not None and prev["hash"] != digest
                source_state[src["id"]] = {"hash": digest, "last_checked": now, "url": url}
                monitoring_logs.append({
                    "source": src["name"],
                    "timestamp": now,
                    "result": "Content update detected!" if changed else "Checked — no change since last scan",
                    "changed": changed,
                })
            except Exception as exc:
                monitoring_logs.append({
                    "source": src["name"],
                    "timestamp": now,
                    "result": f"Fetch error: {type(exc).__name__}",
                    "changed": False,
                })
    # Keep latest 100 logs in memory
    del monitoring_logs[:-100]
