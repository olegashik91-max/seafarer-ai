"""Fetch Maritime Union's webmaster feed. No description or contact data copied."""
import datetime as dt
import json
import re
import sys
import urllib.request
from urllib.parse import urlparse
from pathlib import Path

URL = "https://maritime-union.com/feed.json"
ROLE = [
    ("cadet", r"\bcadet\b"), ("eto", r"\b(?:eto|electro[- ]technical officer|electrical engineer|electrician)\b"),
    ("master", r"\b(?:master|captain)\b"), ("officer", r"\b(?:chief mate|chief officer|deck officer|[123](?:st|nd|rd) (?:mate|officer)|[123]o|dpo)\b"),
    ("engine", r"\b(?:chief engineer|[234](?:nd|rd|th) engineer|engineer|[234]e)\b"),
    ("bosun", r"\b(?:bosun|boatswain)\b"), ("ab", r"\b(?:able (?:seaman|seafarer|bodied seaman)|ab)\b"),
    ("os", r"\b(?:ordinary seaman|os)\b"), ("motor", r"\b(?:motorman|oiler|wiper)\b"), ("cook", r"\b(?:cook|chef)\b"),
    ("fitter", r"\b(?:fitter|welder)\b"), ("deckhand", r"\bdeckhand\b"), ("security", r"\bsecurity\b"),
    ("service", r"\b(?:steward|housekeeping|waiter|bartender)\b"),
]
FLEET = [
    ("fishing", r"\b(?:fishing|trawler)\b"), ("research", r"\b(?:research vessel|survey vessel)\b"),
    ("rescue", r"\b(?:rescue vessel|errv)\b"), ("tug", r"\b(?:tug|tugboat|towboat)\b"),
    ("yacht", r"\byacht\b"), ("passenger", r"\b(?:cruise|passenger|ferry|ferries|ro-pax)\b"),
    ("special", r"\b(?:dredger|dredging|cable layer|cable laying|icebreaker|multicat)\b"),
    ("river", r"\b(?:inland|river vessel)\b"), ("offshore", r"\b(?:offshore|ahts|psv|mpsv|osv|dsv|drillship|drill ship|jack-up|sov)\b"),
    ("merchant", r"\b(?:container|bulk carrier|tanker|general cargo|dry cargo|reefer|lng carrier|lpg carrier|ro-ro|car carrier)\b"),
]
def classify(s, rules):
    return next((value for value, pattern in rules if re.search(pattern, s, flags=re.I)), "")
def day(value):
    if not isinstance(value, str):
        return ""
    try:
        return dt.date.fromisoformat(value[:10]).isoformat()
    except ValueError:
        return ""
def normalize(data, checked):
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("Invalid JSON Feed")
    out, seen = [], set()
    for item in data["items"]:
        if not isinstance(item, dict):
            continue
        url = item.get("url") or item.get("id")
        title = item.get("title")
        if not isinstance(url, str) or not isinstance(title, str):
            continue
        u = urlparse(url)
        if u.scheme != "https" or u.hostname not in {"maritime-union.com", "www.maritime-union.com"} or not u.path.strip("/") or url in seen:
            continue
        title = " ".join(title.split())[:250]
        if not title:
            continue
        published = day(item.get("date_published"))
        if published and published > checked:
            continue
        if published and (dt.date.fromisoformat(checked)-dt.date.fromisoformat(published)).days > 30:
            continue
        seen.add(url)
        out.append({"title":title,"source":url,"provider":"Maritime Union","published":published,"role":classify(title, ROLE),"fleet":classify(title,FLEET)})
    out.sort(key=lambda j:j["published"], reverse=True)
    return out[:300]
def self_test():
    data={"items":[{"title":"Able Seaman on Bulk Carrier","url":"https://maritime-union.com/job/test","date_published":"2026-12-04T00:00:00Z"},{"title":"Duplicate","url":"https://maritime-union.com/job/test"},{"title":"Invalid","url":"https://evil.example/job"},{"title":"Old","url":"https://maritime-union.com/job/old","date_published":"2026-10-01"}]}
    j=normalize(data,"2026-12-04")
    assert len(j)==1 and j[0]["role"]=="ab" and j[0]["fleet"]=="merchant"
    assert "start" not in j[0]
    assert normalize({"items":[]},"2026-12-04")==[]
    print("Fixture tests passed")
def main():
    self_test()
    if "--test" in sys.argv:
        return
    request=urllib.request.Request(URL,headers={"User-Agent":"SeafarerAI/0.3 (daily public job feed)","Accept":"application/feed+json, application/json"})
    with urllib.request.urlopen(request,timeout=45) as response:
        raw=response.read(30_000_001)
    if len(raw)>30_000_000:
        raise ValueError("Feed too large")
    checked=dt.datetime.now(dt.timezone.utc).date().isoformat()
    data=json.loads(raw)
    jobs=normalize(data,checked)
    if not jobs:
        raise ValueError("No valid recent jobs; previous deployment remains intact")
    output=Path("_site/jobs.json")
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({"checked":checked,"jobs":jobs},ensure_ascii=False),encoding="utf-8")
    print(f"Imported {len(jobs)} public vacancy links")
if __name__=="__main__":
    main()
