"""Fetch bounded recent Hugging Face Daily Papers, never promote leads to scores."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request,urlopen

ROOT=Path(__file__).resolve().parent
TERMS=re.compile(r'\b(?:large language models?|llms?|vision.language models?|foundation models?|language model training|(?:technical|system) report|qwen|deepseek|hunyuan|nemotron|gemini|llama|mistral|minicpm|olmo|glm|ernie|kimi|seed.oss|gpt.oss)\b',re.I)
ID=re.compile(r'\d{4}\.\d{4,5}')
# Curated official namespaces; these are discovery sources, never rank inputs.
ACCOUNTS = [
    ('小米','XiaomiMiMo','MiMo-'), ('腾讯','tencent','Hy'),
    ('百度','baidu','ERNIE-'), ('华为','openpangu','openPangu-'),
    ('快手','Kwaipilot','KAT-'), ('美团','meituan-longcat','LongCat-'),
    ('蚂蚁 inclusionAI','inclusionAI',('Ling-','Ring-')),
]
MODEL_ID=re.compile(r'[A-Za-z0-9_.-]{1,140}/[A-Za-z0-9_.-]{1,200}')
def load_models(account):
    q=urlencode(dict(author=account,sort='createdAt',direction=-1,limit=30))
    req=Request('https://huggingface.co/api/models?'+q,headers={'User-Agent':'llm-tutor-rank-public-feed/1','Accept':'application/json'})
    with urlopen(req,timeout=12) as response: body=response.read(2_000_001)
    if len(body)>2_000_000: raise ValueError('oversized model list')
    data=json.loads(body)
    if not isinstance(data,list): raise ValueError('invalid model list')
    return data

def select_models(entries, vendor, account, prefix, now):
    found=[]
    seen=set()
    for row in entries:
        if not isinstance(row,dict): continue
        k=row.get('id') or row.get('modelId')
        if not isinstance(k,str) or not MODEL_ID.fullmatch(k) or not k.startswith(account+'/') or k in seen: continue
        name=k.split('/',1)[1]
        if not name.startswith(prefix) or row.get('private') or row.get('disabled'): continue
        when=row.get('createdAt')
        if not isinstance(when,str): continue
        try: stamp=datetime.fromisoformat(when.replace('Z','+00:00'))
        except ValueError: continue
        if not stamp.tzinfo or not (now-timedelta(days=45)<=stamp<=now+timedelta(days=1)): continue
        if re.search(r'(?:-gguf|-int4|-int8|-fp8|-fp4|-awq|-gptq|-base)(?:$|-)',name,re.I): continue
        found.append(dict(vendor=vendor,title=name,url='https://huggingface.co/'+k,date=stamp.date().isoformat()))
        seen.add(k)
        if len(found)>=2: break
    return found

def scan_model_cards(now):
    def work(item):
        vendor,account,prefix=item
        try: return select_models(load_models(account),vendor,account,prefix,now),None
        except (OSError,ValueError) as e:
            print('::warning::Model card feed unavailable for '+account+': '+str(e)[:150])
            return [],vendor
    with ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(work,ACCOUNTS))
    return [m for rows,_ in results for m in rows],[error for _,error in results if error]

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
    cards,failures=([],[]) if args.fixture else scan_model_cards(now)
    update=dict(checkedAt=now.isoformat(),items=select(feeds,known),modelCards=cards,modelSources=len(ACCOUNTS) if not args.fixture else 0,modelSourceFailures=failures)
    tmp=args.output.with_suffix('.tmp')
    tmp.write_text('window.RANK_UPDATE = '+json.dumps(update,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    tmp.replace(args.output); print(f"候选线索：{len(update['items'])} 条（未计分）")
if __name__=='__main__': main()
