#!/usr/bin/env python3
"""Checks data/base.json and writes feed.xml, feed-pl.xml and release.md. Standard library only."""
import json,re,sys
from html import escape as E
B='https://lowcydizajnu.github.io/psychology-of-ai/';D=json.load(open('data/base.json',encoding='utf-8'));P={p['id']:p for p in D['papers']}
bad=[]
for p in D['papers']:
    for k in('title','doi','year','topic','design','en','pl'):
        if not p.get(k):bad.append(f"{p['id']}: no {k}")
    bad+=[f"{p['id']}: unknown study {x}" for x in p.get('cites',[])+[r['to'] for r in p.get('rels',[])] if x not in P]
G=sorted(D['digests'],key=lambda g:g['date'],reverse=True)
bad+=[f"edition {g['date']}: unknown study {i['paper']}" for g in G for i in g['items'] if i['paper'] not in P]
if bad:sys.exit('\n'.join(bad))
ref=lambda s:re.sub(r'\s*\[\[([^\]]+)\]\]',lambda m:f" ({P[m[1]]['surnames'][0]} {P[m[1]]['year']})" if m[1] in P else '',s)
NAME={'en':'Psychology of AI: research base','pl':'Psychologia AI: baza badań'};ACC={'en':'Caveats','pl':'Zastrzeżenia'}
def body(g,l):
    o=f"<p>{E(ref(g['intro'][l]))}</p>"
    for i in g['items']:
        p=P[i['paper']];t=p[l];o+=f"<h3>{E(t['headline'])}</h3><p>{E(t['finding'])}</p><p>{ACC[l]}: {E(t['caution'])}</p><p><a href=\"https://doi.org/{E(p['doi'])}\">{E(p['title'])}</a>, {E(p['journal'])}, {p['year']}</p>"
    return o
for l,f in(('en','feed.xml'),('pl','feed-pl.xml')):
    x=f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{l}"><title>{NAME[l]}</title><id>{B}{f}</id><link href="{B}"/><link rel="self" href="{B}{f}"/><updated>{G[0]["date"]}T06:00:00Z</updated><author><name>{NAME[l]}</name></author>\n'
    for g in G[:20]:x+=f'<entry><title>{E(g["title"][l])}</title><id>{B}{f}#{g["date"]}</id><link href="{B}#news"/><updated>{g["date"]}T06:00:00Z</updated><content type="html">{E(body(g,l))}</content></entry>\n'
    open(f,'w',encoding='utf-8').write(x+'</feed>\n')
g=G[0];open('release.md','w',encoding='utf-8').write(ref(g['intro']['en'])+'\n\n'+'\n'.join(f"- **{P[i['paper']]['en']['headline']}** {P[i['paper']]['en']['finding']} [Paper](https://doi.org/{P[i['paper']]['doi']})" for i in g['items'])+f"\n\n[Open the research base]({B}) · [Po polsku]({B}feed-pl.xml)\n")
print(len(P),'studies,',len(G),'editions, newest',g['date'])
