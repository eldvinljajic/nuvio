# Plan: Keno Promet simple in-stock products -> OLX category by the Woo category map (no existing PIK listings to copy from).
# Same output as obelix-pik/build_plan.py: plan.json for publish.py and za-pregled.csv for everything held back with a reason.
import json,sys,os,re,html,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import norm
D=sys.argv[1]
src=json.load(open(D+'/keno.json'))
def clean_title(t):
    t=html.unescape(t); t=t.replace('”','"').replace('“','"').replace('″','"').replace('’',"'").replace('×','x').replace('–','-')
    t=re.sub(r'[^0-9A-Za-zČĆŽŠĐčćžšđ \-.,/+()"\'%&:xX]',' ',t); t=re.sub(r'\s+',' ',t).strip()
    if len(t)>65: t=t[:66].rsplit(' ',1)[0].rstrip(' ,-/(')
    return t
def text(h):
    h=html.unescape(re.sub(r'<br\s*/?>|</p>|</li>|</h\d>','\n',h or '',flags=re.I)); h=re.sub(r'<li[^>]*>','- ',h)
    h=re.sub(r'<[^>]+>','',h); h=re.sub(r'[ \t]+',' ',h); h=re.sub(r'\n\s*\n+','\n\n',h).strip(); return h

# Woo subcategory -> (OLX category, attribute rule). Checked in this order; the most specific Woo category wins.
def sijalice(t):
    if 'bixenon' in t: return [(2149,'BiXenon')]
    if 'xenon' in t: return [(2149,'Xenon')]
    if re.search(r'\bled\b|\d+led\b|\bcob\b',t): return [(2149,'LED')]
    return 'vrsta sijalice (LED/Xenon) nije u naslovu'
def kozmetika(t):
    for k,v in [(r'pranj|perač|perac','Pranje'),(r'poliranj','Poliranje'),(r'\bsjaj','Sjaj'),(r'miris','Miris'),(r'osvježiv','Osvježivač'),(r'sprej|spray','Sprej'),(r'\bkrpa\b','Krpa')]:
        if re.search(k,t): return [(2794,v)]
    return 'vrsta autokozmetike nije jasna iz naslova'
RULES=[
 ('ATV',None,None),
 ('Auto kamera',2350,lambda t:[(7886,'Set Prednja i Rikverc' if re.search(r'prednja\s*\+\s*zadnja',t) else 'Prednja')]),
 ('Sijalice i rasvjeta',1453,sijalice),
 ('Auto presvlake',2028,lambda t:[(4730,'Volan' if 'volan' in t else 'Sjedište')]),
 ('Grijalice i grijači sjedišta',1749,lambda t:[(2754,'Za sjedište' if 'sjed' in t else 'Ostalo')]),
 ('Prekrivači za auto',2462,lambda t:[]),
 ('Pumpe za pretakanje goriva',1448,lambda t:[(2844,'Goriva')]),
 ('Pumpe i kompresori',1615,lambda t:[]),
 ('Punjači i kablovi',1599,lambda t:[]),
 ('Čišćenje',942,kozmetika),
 ('Sredstva za održavanje',942,kozmetika),
 ('Hladnjaci za auto',947,lambda t:[]),   # prijenosni frizideri, ne radijatori
 ('Dizalice',947,lambda t:[]),
 ('Ostalo',947,lambda t:[]),
 ('Auto oprema',947,lambda t:[]),
]
names={}
for p in src:
    if p['is_in_stock']: names[norm(p['name'])]=names.get(norm(p['name']),0)+1
ODL=json.load(open(D+'/odluke.json')) if os.path.exists(D+'/odluke.json') else {'atv':{},'kategorija':{}}
VAR=json.load(open(D+'/keno_variations.json')) if os.path.exists(D+'/keno_variations.json') else {}
def atv_attrs(pid):
    a=ODL['atv'].get(str(pid))
    if not a: return None
    r=[(6719,'2026'),(6722,'0'),(6723,a['ccm']),(6720,a['transmisija'])]
    if a.get('hladjenje'): r.append((6721,a['hladjenje']))
    return [{'id':i,'value':v} for i,v in r]
# Variable products: one listing per in-stock variation (own price, SKU KP-<variation id>), title = name + variant.
jobs=[]
for p in src:
    if not p['is_in_stock']: continue
    if p['type']!='variable': jobs.append((p,p,None)); continue
    if not VAR: jobs.append((p,p,None)); continue
    for v in p['variations']:
        vv=VAR.get(str(v['id']))
        if vv and vv['is_in_stock']: jobs.append((vv,p,' / '.join(html.unescape(a['value']) for a in v['attributes'])))
ready=[];review=[]
for p,parent,variant in jobs:
    if variant:
        vt=clean_title(re.split(r' [–-] ',variant)[0] if len(variant)>25 else variant); base=clean_title(re.split(r' [-–] ',html.unescape(parent['name']))[0] if len(clean_title(parent['name']))+len(vt)>62 else parent['name'])
        title=clean_title(base+' - '+vt)
        if not title.endswith(vt): title=clean_title(base[:62-len(vt)].rsplit(' ',1)[0]+' - '+vt)
    else: title=clean_title(p['name'])
    t=title.lower(); cats={html.unescape(c['name']) for c in parent['categories']}
    why=None; cat=None; attrs=[]
    rule=next((r for r in RULES if r[0] in cats),None)
    if p['type']=='variable': why='varijabilni - varijante nisu preuzete'
    elif not variant and names[norm(p['name'])]>1: why='isti naziv 2x na kenopromet.ba'
    elif not rule: why='Woo kategorija nije u mapi: '+', '.join(sorted(cats))
    elif rule[0]=='ATV':
        attrs=atv_attrs(parent['id']); cat=2457
        if not attrs: why='ATV: nema odluke za godište/mjenjač u odluke.json'
    elif str(p['id']) in ODL['kategorija'] or str(parent['id']) in ODL['kategorija']:
        cat,a=ODL['kategorija'].get(str(p['id'])) or ODL['kategorija'][str(parent['id'])]; attrs=[{'id':int(i),'value':v} for i,v in a.items()]
    else:
        cat=rule[1]; r=rule[2](t)
        if isinstance(r,str): why=r
        else: attrs=[{'id':i,'value':v} for i,v in r]
    price=int(p['prices']['price'])/100
    if not why and not (p['images'] or parent['images']): why='nema sliku'
    if not why and price<=0: why='cijena 0'
    if not why and len(title.split())<2: why='naslov kraci od 2 rijeci'
    if why: review.append({'woo':p['id'],'naziv':html.unescape(p['name'])+(' / '+variant if variant else ''),'razlog':why,'link':p['permalink']}); continue
    desc=text(p['description']) or text(parent['description']) or text(parent['short_description']) or title
    if variant: desc='Varijanta: '+variant+'\n\n'+desc
    if len(desc)<20: desc=title+'\n\n'+desc
    ready.append({'woo':p['id'],'title':title,'price':price,'category_id':cat,'attributes':attrs,
      'woo_kategorije':sorted(cats),'parent':parent['id'],'description':desc[:8000],'images':list(dict.fromkeys(i['src'] for i in p['images']+parent['images']))[:7],'permalink':p['permalink']})
json.dump(ready,open(D+'/plan.json','w'),ensure_ascii=False,indent=0)
with open(D+'/za-pregled.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,['woo','naziv','razlog','link'],delimiter=';'); w.writeheader(); w.writerows(review)
from collections import Counter
print('spremno',len(ready)); print(Counter(r['razlog'] for r in review)); print(Counter(r['category_id'] for r in ready))
