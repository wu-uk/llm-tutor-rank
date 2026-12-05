"""Fetch bounded recent Hugging Face Daily Papers, never promote leads to scores."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request,urlopen

ROOT=Path(__file__).resolve().parent
TERMS=re.compile(r'\b(?:large language models?|llms?|vision.language models?|foundation models?|language model training|(?:technical|system) report|qwen|deepseek|hunyuan|nemotron|gemini|llama|mistral|minicpm|olmo|glm|ernie|kimi|seed.oss|gpt.oss)\b',re.I)
ID=re.compile(r'\d{4}\.\d{4,5}')
def load_day(day):
    q=urlencode(dict(date=day,p=0,limit=100,sort='publishedAt'))
    req=Request('https://huggingface.co/api/daily_papers?'+q,headers={'User-Agent':'llm-tutor-rank-public-feed/1','Accept':'application/json'})
    with urlopen(req,timeout=20) as f:
        body=f.read(20_000_001)
    if len(body)>20_000_000: raise ValueError('oversized paper feed')
    rows=json.loads(body)
    if not isinstance(rows,list) or any(not isinstance(r,dict) or not isinstance(r.get('paper'),dict) for r in rows):
        raise ValueError('unexpected Daily Papers response')
    return rows

def select(feeds,known):
    found={}
    for feed in feeds:
        for row in feed:
            p=row['paper']; k=p.get('id'); title=p.get('title') or row.get('title')
            if not isinstance(k,str) or not ID.fullmatch(k) or k in known or k in found or not isinstance(title,str): continue
            title=' '.join(title.split())[:320]
            if not TERMS.search(title): continue
            found[k]=dict(title=title,url='https://arxiv.org/abs/'+k)
    return list(found.values())[:50]

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--fixture',type=Path,help='local JSON test data: a list of daily response lists')
    a.add_argument('--output',type=Path,default=ROOT/'update-data.js')
    args=a.parse_args(); now=datetime.now(timezone.utc)
    feeds=json.loads(args.fixture.read_text()) if args.fixture else [load_day((now.date()-timedelta(days=i)).isoformat()) for i in range(7)]
    known=set(json.loads((ROOT/'known-ids.json').read_text()))
    update=dict(checkedAt=now.isoformat(),items=select(feeds,known))
    tmp=args.output.with_suffix('.tmp')
    tmp.write_text('window.RANK_UPDATE = '+json.dumps(update,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    tmp.replace(args.output); print(f"候选线索：{len(update['items'])} 条（未计分）")
if __name__=='__main__': main()
