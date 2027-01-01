#!/usr/bin/env python3
"""Usage: python3 sync.py papers.txt topics.txt digests.txt meta.txt
Each file holds one JSON object a line with id and data. Writes data/base.json, then runs feeds.py."""
import json,subprocess,sys
def read(f):
    o=[]
    for l in open(f,encoding='utf-8'):
        i=l.find('{')
        if i<0:continue
        try:d=json.loads(l[i:])
        except ValueError:continue
        if 'id' in d and isinstance(d.get('data'),dict):o.append({'id':d['id'],**d['data']})
    return o
p,t,g,m=map(read,sys.argv[1:5])
# drafts wait for a person's approval and never reach the public site
p=[x for x in p if not x.get('draft')];g=[x for x in g if not x.get('draft')];ids={x['id'] for x in p}
for x in g:x.pop('pending',None)
for x in p:
    if 'cites' in x:x['cites']=[i for i in x['cites'] if i in ids]
    if 'rels' in x:x['rels']=[r for r in x['rels'] if r['to'] in ids]
old=json.load(open('data/base.json',encoding='utf-8'))
if len(p)<len(old['papers']) or not t or not g or not m:sys.exit(f"Incomplete input: {len(p)} studies, {len(old['papers'])} on the site")
for x in p:
    for k in('source','url'):x.pop(k,None)
order={x['id']:i for i,x in enumerate(old['papers'])};p.sort(key=lambda x:(order.get(x['id'],1e9),x['id']))
json.dump({'papers':p,'topics':t,'digests':g,'meta':{x.pop('id'):x for x in m}},open('data/base.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
subprocess.run([sys.executable,'feeds.py'],check=True)
