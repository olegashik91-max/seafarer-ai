"""Fetch Maritime Union's webmaster feed. No description or contact data copied."""
import datetime as dt
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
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
def normalize_rss(raw, checked):
    if re.search(br"<!DOCTYPE|<!ENTITY",raw,re.I):
        raise ValueError("Unexpected XML declaration")
    root=ET.fromstring(raw)
    if root.tag != "rss" or root.find("channel") is None:
        raise ValueError("Invalid RSS")
    out,seen=[],set()
    for item in root.findall("./channel/item"):
        url=(item.findtext("link") or "").strip()
        title=" ".join((item.findtext("title") or "").split())[:250]
        u=urlparse(url)
        if u.scheme not in {"http","https"} or u.hostname not in {"jobatsea.online","www.jobatsea.online"} or not u.path.strip("/") or url in seen or not title:
            continue
        try:
            published=parsedate_to_datetime(item.findtext("pubDate") or "").date().isoformat()
        except (ValueError,TypeError,OverflowError):
            continue
        age=(dt.date.fromisoformat(checked)-dt.date.fromisoformat(published)).days
        if not 0<=age<=30:
            continue
        seen.add(url)
        out.append({"title":title,"source":url,"provider":"JobAtSea","published":published,"role":classify(title,ROLE),"fleet":classify(title,FLEET)})
    return sorted(out,key=lambda j:j["published"],reverse=True)[:300]
def fetch(url,accept):
    request=urllib.request.Request(url,headers={"User-Agent":"SeafarerAI/0.4 (daily public job feeds)","Accept":accept})
    with urllib.request.urlopen(request,timeout=45) as response:
        raw=response.read(10_000_001)
    if len(raw)>10_000_000:
        raise ValueError("Feed too large")
    return raw
JOBATSEA_API="https://jobatsea.online/api/api.php?action=getJobs&type=0&category=0&count=100&random=0&days_behind=30&response=json"
def jobatsea_date(value):
    if not isinstance(value,str):
        return ""
    value=value.strip()
    iso=day(value)
    if iso:
        return iso
    for fmt in ("%d-%m-%Y","%d/%m/%Y","%d.%m.%Y","%b %d, %Y","%d %b %Y"):
        try:
            return dt.datetime.strptime(value,fmt).date().isoformat()
        except ValueError:
            pass
    try:
        return parsedate_to_datetime(value).date().isoformat()
    except (ValueError,TypeError,OverflowError):
        return ""
def normalize_jobatsea_api(data,checked):
    if isinstance(data,dict):
        for key in ("jobs","items","data","results"):
            if key in data:
                data=data[key]
                break
        if isinstance(data,dict) and data and all(isinstance(v,dict) for v in data.values()):
            data=list(data.values())
    if not isinstance(data,list):
        raise ValueError("JobAtSea JSON: unrecognized list structure")
    out,seen=[],set()
    for j in data:
        if not isinstance(j,dict):
            continue
        title=next((j.get(k) for k in ("title","job_title","position","name") if isinstance(j.get(k),str) and j[k].strip()),"")
        url=next((j.get(k) for k in ("url","link","job_url","permalink","href") if isinstance(j.get(k),str) and j[k].strip()),"").strip()
        if url.startswith("/job/"):
            url="https://jobatsea.online"+url
        u=urlparse(url)
        if u.scheme not in {"http","https"} or u.hostname not in {"jobatsea.online","www.jobatsea.online"} or not re.match(r"^/job/\d+(?:/|$)",u.path):
            continue
        url="https://jobatsea.online"+u.path
        if url in seen or not title:
            continue
        published=next((d for k in ("date_published","published","pubDate","created_on","created_at","created","date","posted","published_at","post_date") if (d:=jobatsea_date(j.get(k)))),"")
        if not published:
            continue
        age=(dt.date.fromisoformat(checked)-dt.date.fromisoformat(published)).days
        if not 0<=age<=30:
            continue
        title=" ".join(title.split())[:250]
        row={"title":title,"source":url,"provider":"JobAtSea","published":published,"role":classify(title,ROLE),"fleet":classify(title,FLEET)}
        company=j.get("company")
        if isinstance(company,str) and company.strip():
            row["company"]=" ".join(company.split())[:150]
        out.append(row)
        seen.add(url)
    return sorted(out,key=lambda j:j["published"],reverse=True)[:300]
def load_jobatsea(checked):
    try:
        raw=fetch(JOBATSEA_API,"application/json")
        data=json.loads(raw.decode("utf-8-sig"))
        print("JobAtSea API response:",type(data).__name__)
        if isinstance(data,dict):
            print("JobAtSea API top-level fields:",list(data.keys())[:20])
        sample=data[0] if isinstance(data,list) and data else None
        if isinstance(data,dict):
            for k in ("jobs","items","data","results"):
                if isinstance(data.get(k),list) and data[k]:
                    sample=data[k][0]
                    break
        if isinstance(sample,dict):
            print("JobAtSea API record fields:",list(sample.keys())[:30])
        rows=normalize_jobatsea_api(data,checked)
        if rows:
            print("JobAtSea: API selected")
            return rows
        print("JobAtSea API: no validated recent records")
    except Exception as exc:
        print("JobAtSea API failed:",type(exc).__name__,str(exc)[:180])
    try:
        rows=normalize_rss(fetch("https://jobatsea.online/rss/all/","application/rss+xml, application/xml, text/xml"),checked)
        if rows:
            print("JobAtSea: RSS fallback selected")
            return rows
        print("JobAtSea RSS: no validated recent records")
    except Exception as exc:
        print("JobAtSea RSS failed:",type(exc).__name__,str(exc)[:180])
    return []

def self_test():
    data={"items":[{"title":"Able Seaman on Bulk Carrier","url":"https://maritime-union.com/job/test","date_published":"2026-12-04T00:00:00Z"},{"title":"Duplicate","url":"https://maritime-union.com/job/test"},{"title":"Invalid","url":"https://evil.example/job"},{"title":"Old","url":"https://maritime-union.com/job/old","date_published":"2026-10-01"}]}
    j=normalize(data,"2026-12-04")
    assert len(j)==1 and j[0]["role"]=="ab" and j[0]["fleet"]=="merchant"
    assert "start" not in j[0]
    assert normalize({"items":[]},"2026-12-04")==[]
    rss=b'<rss version="2.0"><channel><item><title>Master on Tug</title><link>https://jobatsea.online/jobs/test</link><pubDate>Fri, 04 Dec 2026 08:00:00 GMT</pubDate></item><item><title>Old</title><link>https://jobatsea.online/jobs/old</link><pubDate>Thu, 01 Oct 2026 08:00:00 GMT</pubDate></item></channel></rss>'
    j=normalize_rss(rss,"2026-12-04")
    assert len(j)==1 and j[0]["role"]=="master" and j[0]["fleet"]=="tug"
    api={"jobs":[{"title":"AB on Tug","url":"https://jobatsea.online/job/123/test/","date":"04-12-2026"},{"title":"Old","url":"https://jobatsea.online/job/124/old/","date":"01-10-2026"},{"title":"Invalid","url":"https://evil.example/job/1/","date":"04-12-2026"}]}
    j=normalize_jobatsea_api(api,"2026-12-04")
    assert len(j)==1 and j[0]["role"]=="ab" and j[0]["fleet"]=="tug"
    print("Fixture tests passed")
def main():
    self_test()
    if "--test" in sys.argv:
        return
    checked=dt.datetime.now(dt.timezone.utc).date().isoformat()
    jobs=[]
    status={}
    for provider, loader in [
        ("Maritime Union",lambda:normalize(json.loads(fetch(URL,"application/feed+json, application/json")),checked)),
        ("JobAtSea",lambda:load_jobatsea(checked)),
    ]:
        try:
            items=loader()
            if not items:
                raise ValueError("No valid recent jobs")
            jobs.extend(items)
            status[provider]={"ok":True,"count":len(items)}
            print(f"{provider}: imported {len(items)} vacancies")
        except Exception as exc:
            status[provider]={"ok":False,"count":0}
            print(f"::warning::{provider} unavailable: {type(exc).__name__}")
    if not jobs:
        raise ValueError("All feeds failed; previous deployment remains intact")
    jobs=list({j["source"]:j for j in jobs}.values())
    output=Path("_site/jobs.json")
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({"checked":checked,"jobs":jobs,"sources":status},ensure_ascii=False),encoding="utf-8")
    print(f"Imported {len(jobs)} public vacancy links")
if __name__=="__main__":
    main()
