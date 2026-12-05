from collections import Counter
from pathlib import Path
import json
import re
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
update=read_js('update-data.js','RANK_UPDATE')
if update is not None:
    assert update['checkedAt'] and isinstance(update['items'],list)
    for x in update['items']:
        assert re.fullmatch(r'https://arxiv.org/abs/\d{4}\.\d{4,5}',x['url'])
print('Snapshot verified:',d['asOf'],d['counts'])
