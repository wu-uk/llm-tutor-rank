"""Carry forward a recent, valid public candidate snapshot on code pushes.

Never execute downloaded JavaScript. Parse only the documented assignment,
validate bounded content, filter paper IDs already in the reviewed corpus,
and serialize a new local assignment. An unavailable, stale, or invalid
snapshot exits nonzero so the existing refresh step can recover.
"""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
URL = "https://wu-uk.github.io/llm-tutor-rank/update-data.js"
PREFIX = "window.RANK_UPDATE = "
LIMIT = 1_000_000
MAX_AGE = timedelta(hours=4)
PAPER = re.compile(r"https://arxiv\.org/abs/(\d{4}\.\d{4,5})")
KEYS = {"checkedAt", "items", "paperSourceFailures", "modelCards", "modelSources",
        "modelSourceFailures", "modelReleases", "modelReleaseSources", "modelReleaseSourceFailures"}

def parse_snapshot(body, known, now):
    if len(body) > LIMIT:
        raise ValueError("oversized snapshot")
    text = body.decode("utf-8").strip()
    if not text.startswith(PREFIX) or not text.endswith(";"):
        raise ValueError("invalid assignment")
    update = json.loads(text[len(PREFIX):-1])
    if not isinstance(update, dict) or set(update) != KEYS:
        raise ValueError("missing or unexpected snapshot fields")
    stamp = datetime.fromisoformat(update["checkedAt"])
    if stamp.tzinfo is None or not timedelta(0) <= now-stamp <= MAX_AGE:
        raise ValueError("snapshot is stale or future-dated")
    if any(type(update[key]) is not int or not 0 <= update[key] <= 10_000
           for key in ("modelSources", "modelReleaseSources")):
        raise ValueError("invalid source counts")
    def bounded_strings(value):
        return isinstance(value,list) and len(value)<=10_000 and all(isinstance(s,str) and len(s)<=500 for s in value)
    for key in ("paperSourceFailures","modelSourceFailures","modelReleaseSourceFailures"):
        if not bounded_strings(update[key]):
            raise ValueError("invalid failure information")
    if not isinstance(update["items"],list) or len(update["items"])>50:
        raise ValueError("invalid paper list")
    items, seen = [], set()
    for item in update["items"]:
        if not isinstance(item,dict) or set(item)!={"title","url"} or not all(isinstance(v,str) for v in item.values()):
            raise ValueError("invalid paper")
        m=PAPER.fullmatch(item["url"])
        if not m or not 0<len(item["title"])<=320:
            raise ValueError("invalid paper fields")
        p=m.group(1)
        if p not in known and p not in seen:
            items.append(item)
            seen.add(p)
    update["items"]=items
    for key,host in (("modelCards","huggingface.co"),("modelReleases","github.com")):
        if not isinstance(update[key],list) or len(update[key])>10_000:
            raise ValueError("invalid release list")
        for item in update[key]:
            if not isinstance(item,dict) or set(item)!={"vendor","title","url","date"} or not all(isinstance(v,str) and 0<len(v)<=500 for v in item.values()):
                raise ValueError("invalid release")
            u=urlsplit(item["url"])
            if u.scheme!="https" or u.netloc!=host or not u.path.startswith("/") or u.fragment:
                raise ValueError("invalid release URL")
            datetime.strptime(item["date"],"%Y-%m-%d")
    return update

def main():
    try:
        known=set(json.loads((ROOT/"known-ids.json").read_text(encoding="utf-8")))
        req=Request(URL,headers={"User-Agent":"llm-tutor-rank-public-feed/1","Accept":"application/javascript"})
        with urlopen(req,timeout=15) as f:
            if f.geturl()!=URL:
                raise ValueError("unexpected snapshot destination")
            body=f.read(LIMIT+1)
        update=parse_snapshot(body,known,datetime.now(timezone.utc))
        tmp=ROOT/"update-data.tmp"
        tmp.write_text(PREFIX+json.dumps(update,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
        tmp.replace(ROOT/"update-data.js")
        print("Preserved candidate snapshot from",update["checkedAt"])
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print("Public candidate snapshot unavailable:",type(exc).__name__)
        raise SystemExit(1)
if __name__=="__main__":
    main()
