"""Export only reviewed, publishable aggregates from the source ZIP."""
import argparse
from collections import Counter, defaultdict
from datetime import date
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile

def norm(s):
    return ' '.join(unicodedata.normalize('NFKC',s).casefold().replace('.','').split()).strip(' *†‡')

def build(archive):
    with ZipFile(archive) as z:
        def raw(p): return z.read('tutor-rank/'+p).decode('utf-8-sig')
        def read(p): return json.loads(raw(p))
        def lines(p): return (l.strip() for l in raw(p).splitlines() if l.strip() and not l.lstrip().startswith('#'))
        base, orig = read('baseline.json'),read('people-base.json')
        selected = {}
        for l in lines('selected.txt'):
            vendor, ids=l.split('|')
            for k in ids.split():
                if k in selected: raise ValueError('duplicate paper: '+k)
                selected[k]=vendor
        seed_ids={i for l in lines('seed-llm-ids.txt') for i in l.split()}
        seed, primary, index=[read('snapshot/'+n+'.json') for n in ('seed','primary','index')]
        known=set(base)|set(index)|set(primary)|set(seed)|set(selected)
        papers={}
        for k in sorted(known):
            item=base.get(k) or primary.get(k) or seed.get(k)
            vendor=selected.get(k) or base.get(k,{}).get('vendor')
            if not vendor and k in seed_ids and 'LLM' in seed.get(k,{}).get('teams',[]):
                vendor='字节跳动'
            if vendor and item and item.get('authors'):
                papers[k]={**item,'vendor':vendor}
        people=json.loads(json.dumps(orig))
        people['Zheng Leng Thai']['aliases'].append('Zhen Leng Thai')
        groups={}
        def expand(s): return {x for w in s.split() for x in (groups[w] if w.startswith('@') else [w])}
        for l in [*lines('reviews.txt'),*lines('extra-reviews.txt')]:
            if l.startswith('@'):
                g,*ids=l.split()
                groups[g]=ids
                continue
            fields=l.split('|')
            if fields[0]=='+':
                _,uid,ids=fields
                people[uid]['papers']=sorted(set(people[uid]['papers'])|expand(ids))
            else:
                role,uid,aliases,display,org,source,note,ids=fields
                if uid in people or role not in {'teacher','student'}: raise ValueError(uid)
                people[uid]=dict(role=role,aliases=aliases.split('/'),display=display,org=org,source=source,papers=sorted(expand(ids)))
        def edges(table,reg):
            names=defaultdict(set)
            for uid,person in reg.items():
                for p in person['papers']:
                    for a in person['aliases']: names[p,norm(a)].add(uid)
            for k,p in table.items():
                actors=defaultdict(set)
                for a in p['authors']:
                    matches=names[k,norm(a)]
                    if len(matches)>1: raise ValueError('ambiguous verified match: '+k)
                    for u in matches: actors[reg[u]['role']].add(u)
                for t in actors['teacher']:
                    for s in actors['student']:
                        if t!=s: yield (t,s,k)
        old=defaultdict(set)
        for t,s,k in edges({k:papers[k] for k in base},orig): old[t].add(s)
        all_edges=set(edges(papers,people))
        tot,details=defaultdict(set),defaultdict(lambda:defaultdict(set))
        for t,s,k in all_edges:
            tot[t].add(s)
            details[t][k].add(s)
        teachers=[]
        for t in sorted(tot,key=lambda u:(-len(tot[u]),u)):
            p=people[t]
            evidence=[]
            for k,students in sorted(details[t].items(),key=lambda kv:(papers[kv[0]].get('date',''),kv[0]),reverse=True):
                record=papers[k]
                evidence.append(dict(id=k,title=' '.join(record['title'].split()),vendor=record['vendor'],date=record.get('date',''),url=record.get('source',''),count=len(students)))
            teachers.append(dict(rank=1+sum(len(ss)>len(tot[t]) for ss in tot.values()),name=p['display'],org=p['org'],students=len(tot[t]),baseline=len(old[t]),papers=len(evidence),vendors=sorted({e['vendor'] for e in evidence}),source=p['source'],evidence=evidence))
        eligible=Counter(p['vendor'] for p in papers.values())
        scored=Counter(papers[k]['vendor'] for k in {k for t,s,k in all_edges})
        counts=dict(discovered=len(set(base)|set(index)|set(seed)|set(selected)),eligible=len(papers),publishers=len(eligible),scored_papers=sum(scored.values()),scored_publishers=len(scored),teachers=len(teachers),students=len({s for t,s,k in all_edges}),rows=len(all_edges),pairs=sum(map(len,tot.values())))
        expected=read('snapshot/counts.json')
        diff={k:(expected.get(k),v) for k,v in counts.items() if expected.get(k)!=v}
        if diff: raise ValueError(f'Snapshot counts mismatch; regenerate source counts before export: {diff}')
        asof=read('snapshot/run.json')['until']
        date.fromisoformat(asof)
        return dict(asOf=asof,counts=counts,teachers=teachers,coverage=[dict(vendor=v,eligible=eligible[v],scored=scored[v]) for v in sorted(eligible,key=lambda v:(-eligible[v],v))],knownIds=sorted(k for k in known if re.fullmatch(r'\d{4}\.\d{4,5}',k)))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path)
    p.add_argument('--site',type=Path,default=Path(__file__).resolve().parent)
    a=p.parse_args(); d=build(a.archive)
    print(d['counts']); print([(t['rank'],t['name'],t['students']) for t in d['teachers'][:5]])
    (a.site/'known-ids.json').write_text(json.dumps(d.pop('knownIds'))+'\n',encoding='utf-8')
    (a.site/'rank-data.js').write_text('window.RANK_DATA = '+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')

if __name__=='__main__': main()
