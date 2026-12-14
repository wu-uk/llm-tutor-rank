from collections import Counter
from pathlib import Path
import json
import re
from urllib.parse import urlsplit
r=Path(__file__).resolve().parent
def read_js(filename,name):
    js=(r/filename).read_text(encoding='utf-8').strip()
    prefix='window.'+name+' = '
    assert js.startswith(prefix) and js.endswith(';')
    return json.loads(js[len(prefix):-1])
d=read_js('rank-data.js','RANK_DATA')
rows=d['teachers']
assert rows and len(rows)==d['counts']['teachers']
assert sum(x['students'] for x in rows)==d['counts']['pairs']
assert sum(e['count'] for t in rows for e in t['evidence'])==d['counts']['rows']
assert len({e['id'] for t in rows for e in t['evidence']})==d['counts']['scored_papers']
assert sum(c['eligible'] for c in d['coverage'])==d['counts']['eligible']
assert all(t['rank']==1+sum(x['students']>t['students'] for x in rows) for t in rows)
assert all(x['papers']==len(x['evidence']) for x in rows)
assert all(set(t)=={'rank','name','org','students','baseline','papers','vendors','source','evidence'} for t in rows)
# Reviewed non-arXiv reports need an explicit stable ID and exact pinned source.
publisher_reports={
    'doi-10.1364-ofc.2026.th4c.1':'https://doi.org/10.1364/OFC.2026.Th4C.1',
    'sii-nex-n3-266b-base':
        'https://github.com/sii-nex/Nex-N3-266B-Base/blob/7523cb9be0e6ecd8f5832b366c1633dbcad5caf7/report.pdf',
}
for t in rows:
    assert len({e['id'] for e in t['evidence']})==len(t['evidence'])
    for e in t['evidence']:
        p=e['id']
        if p in publisher_reports:
            assert e['url']==publisher_reports[p]
        else:
            assert re.fullmatch(r'\d{4}\.\d{4,5}',p)
            source=urlsplit(e['url'])
            assert source.scheme=='https' and source.hostname and not source.username and not source.password,e
            if source.hostname=='arxiv.org':
                assert re.fullmatch(r'/abs/'+re.escape(p)+r'(?:v\d+)?',source.path),e
known=json.loads((r/'known-ids.json').read_text(encoding='utf-8'))
assert all(re.fullmatch(r'\d{4}\.\d{4,5}',p) for p in known)
update=read_js('update-data.js','RANK_UPDATE')
if update is not None:
    assert update['checkedAt'] and isinstance(update['items'],list)
    for x in update['items']:
        assert re.fullmatch(r'https://arxiv.org/abs/\d{4}\.\d{4,5}',x['url'])
print('Snapshot verified:',d['asOf'],d['counts'])
