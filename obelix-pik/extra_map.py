# Category for in-stock Obelix products the exact-name plan could not place:
# 1) Kerblshop listing with the same name after normalising ×/½/Ø/dashes, or a prefix / close match (category; attributes copied
#    in full only on an exact match, otherwise only select-type ones), 2) the PIK category most Obelix products of the same
#    WooCommerce category already got (>=60%), 3) PIK's own category suggestion. Writes data/extra_map.json.
import json,sys,os,re,html,difflib,collections,urllib.parse
sys.path.insert(0,os.path.dirname(__file__)); from common import norm,call
D=sys.argv[1]
def n2(s):
    s=html.unescape(s or '').lower().replace('×','x')
    for c in '½¾¼øØ”“″': s=s.replace(c,'')
    s=re.sub(r'[–—]',' ',s); s=re.sub(r'[^\w]+',' ',s); return re.sub(r'\s+',' ',s).strip()
ob=json.load(open(D+'/obelix.json')); kerbl=json.load(open(D+'/kerbl.json'))
det={}
for l in open(D+'/kerbl_details.jsonl'): x=json.loads(l); det[x['id']]=x
exact_names={norm(x['title']) for x in det.values()}
kt=collections.defaultdict(list)
for x in kerbl: kt[n2(x['title'])].append(x)
keys=list(kt)
plan={j['woo']:j['category_id'] for j in json.load(open(D+'/plan.json'))}
for l in open(D+'/ledger.jsonl'):
    r=json.loads(l)
    if r['event']=='create_sent' and r['woo'] not in plan: plan[r['woo']]=r['body']['category_id']
votes=collections.defaultdict(collections.Counter)
for p in ob:
    if p['id'] in plan:
        for c in p['categories']: votes[c['id']][plan[p['id']]]+=1
OUT=D+'/extra_map.json'; res=json.load(open(OUT)) if os.path.exists(OUT) else {}
CA_F=D+'/cat_attrs.json'; CA=json.load(open(CA_F)) if os.path.exists(CA_F) else {}
def cat_attrs(c):
    if str(c) not in CA:
        st,j=call('GET','/categories/%d/attributes'%c); CA[str(c)]=j.get('data',[]) if st==200 else []
        json.dump(CA,open(CA_F,'w'),ensure_ascii=False)
    return CA[str(c)]
for p in ob:
    w=str(p['id'])
    if not p['is_in_stock'] or w in res: continue
    if p['type']=='simple' and norm(p['name']) in exact_names: continue   # already handled by build_plan
    n=n2(p['name']); kind=m=None
    if n in kt: kind,m='exact',n
    else:
        pre=[t for t in keys if len(t)>=20 and (n.startswith(t) or t.startswith(n))]
        if pre: kind,m='prefix',max(pre,key=len)
        else:
            mm=difflib.get_close_matches(n,keys,1,0.85)
            if mm: kind,m='fuzzy',mm[0]
    if kind:
        xs=kt[m]; cat=collections.Counter(x['category_id'] for x in xs).most_common(1)[0][0]
        k=next(x for x in xs if x['category_id']==cat); kid=k['id']
        if kid not in det:
            st,j=call('GET','/listings/%d'%kid); x=j.get('data',j) if st==200 else {}
            det[kid]={'id':kid,'category_id':x.get('category_id',cat),'attributes':[{'id':a['id'],'value':a['value']} for a in x.get('attributes') or []]}
        attrs=det[kid]['attributes']
        if kind!='exact':
            sel={a['id'] for a in cat_attrs(det[kid]['category_id']) if a.get('input_type')=='select'}
            attrs=[a for a in attrs if a['id'] in sel]
        res[w]={'how':'kerbl-'+kind,'category_id':int(det[kid]['category_id']),'attributes':[{'id':a['id'],'value':a['value']} for a in attrs],'kerbl':kid,'kerbl_title':k['title']}
    else:
        best=None
        for c in p['categories']:
            tot=sum(votes[c['id']].values())
            if tot>=3:
                cat,cnt=votes[c['id']].most_common(1)[0]
                if cnt/tot>=0.6 and (not best or tot<best[1]): best=(cat,tot,c['name'])
        if best: res[w]={'how':'woo-kategorija '+best[2],'category_id':int(best[0]),'attributes':[]}
        else:
            st,j=call('GET','/categories/suggest?keyword='+urllib.parse.quote(n2(p['name'])))
            d=j.get('data') if st==200 else None
            res[w]={'how':'pik-prijedlog '+(' > '.join(d[0]['parent_categories']+[d[0]['name']]) if d else ''),'category_id':int(d[0]['id']) if d else None,'attributes':[]}
    json.dump(res,open(OUT,'w'),ensure_ascii=False)
print(collections.Counter(v['how'].split(' ')[0] for v in res.values()))
