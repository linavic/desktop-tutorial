"""Web source: daily search (Tavily API) for fresh public requests on forums, Q&A sites and the open web.

Only uses a search engine's public results (title + snippet + link). Nothing is logged into,
nothing is scraped from closed groups. Free Tavily plan: 1,000 searches a month, no card;
the default ~20 queries once a day stays inside it.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from datetime import datetime
from urllib.parse import urlparse

API = "https://api.tavily.com/search"

DEFAULT_QUERIES = [
    # Hebrew
    "ממליצות על קוסמטיקאית בנתניה",
    "מחפשת קוסמטיקאית נתניה",
    "המלצה בוטוקס נתניה",
    "הגדלת שפתיים נתניה המלצות",
    "חומצה היאלורונית נתניה המלצה",
    "מזותרפיה נתניה",
    "ביוסטימולטור המלצה על מזריקה",
    "עיסוי פנים נתניה המלצה",
    "קוסמטיקאית רפואית השרון המלצות",
    "בוטוקס הרצליה רעננה המלצה",
    "פורום בוטוקס המלצה על מזריקה",
    "מישהי מכירה קוסמטיקאית טובה בשרון",
    # Russian
    "посоветуйте косметолога Нетания",
    "ботокс Нетания посоветуйте",
    "увеличение губ Нетания посоветуйте",
    "косметолог Шарон Израиль посоветуйте",
    "биоревитализация Нетания",
    "контурная пластика Израиль посоветуйте",
    "ищу косметолога Израиль",
]


def _search(key: str, query: str, time_range: str, max_results: int) -> list[dict]:
    body = json.dumps({
        "query": query, "search_depth": "basic", "max_results": max_results,
        "time_range": time_range, "include_published_date": True,
    }).encode()
    req = urllib.request.Request(API, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode()).get("results", [])


def iter_web_results(cfg: dict) -> list[dict]:
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        print("  (web search off: no TAVILY_API_KEY in .env)")
        return []
    web = cfg.get("web") or {}
    queries = web.get("queries") or DEFAULT_QUERIES
    time_range = web.get("time_range", "week")
    max_results = int(web.get("max_results", 10))
    out, seen_urls = [], set()
    for q in queries:
        try:
            results = _search(key, q, time_range, max_results)
        except Exception as e:  # noqa: BLE001
            print(f"  ! web search failed for '{q}': {e}")
            continue
        for r in results:
            url = r.get("url") or ""
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            domain = urlparse(url).netloc.replace("www.", "")
            date = r.get("published_date") or datetime.now().isoformat(timespec="minutes")
            out.append({
                "chat": f"web:{domain}",
                "msg_id": int(hashlib.sha1(url.encode()).hexdigest()[:15], 16),
                "group_title": f"🌐 {domain}",
                "date": str(date)[:16],
                "text": f"{r.get('title', '')}\n{r.get('content', '')}".strip(),
                "message_link": url, "dm_link": "", "author_name": "", "author_username": "",
                "source": "web",
            })
    print(f"  - web: {len(queries)} searches, {len(out)} results")
    return out
