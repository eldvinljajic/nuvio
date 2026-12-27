# Dnevna sinhronizacija: novi proizvodi s wixshop.ba -> PIK nalog wixshop.
# Koraci: provjera naloga -> wixshop.ba Store API -> svi wixshop oglasi -> plan (samo ono cega nema na PIK-u)
# -> objava (draft, slike, publish, provjera active) do dnevnog maksimuma. Bez --live samo pravi plan.
# Dnevnik ledger.jsonl se nikad ne brise; kreiranje s nepoznatim ishodom se nikad ne ponavlja.
# Izlazni kodovi: 0 gotovo, 3 PIK dnevni limit, 4 krediti su se smanjili (STOP), 5 greska citanja.
import json,sys,os,re,html,csv,time,urllib.request,urllib.parse,argparse
from collections import Counter,defaultdict
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from common import *
from objava import objavi,log,H,LEDGER
ap=argparse.ArgumentParser(); ap.add_argument('--live',action='store_true'); ap.add_argument('--max',type=int); ap.add_argument('--only',type=int,nargs='+')  # samo ovi Woo proizvodi; za-pregled.csv se tada ne dira
A=ap.parse_args()
CFG=json.load(open(D+'/config.json'))
MAX=A.max if A.max is not None else CFG['max_objava_dnevno']

def clean_title(t):
    t=html.unescape(t or ''); t=t.replace('”','"').replace('“','"').replace('″','"').replace('’',"'").replace('×','x').replace('–','-')
    t=re.sub(r'[^0-9A-Za-zČĆŽŠĐčćžšđ \-.,/+()"\'%&:]',' ',t); t=re.sub(r'\s+',' ',t).strip()
    if len(t)>65: t=t[:66].rsplit(' ',1)[0].rstrip(' ,-/(')
    return t
def text(h):
    h=html.unescape(re.sub(r'<br\s*/?>|</p>|</li>|</h\d>','\n',h or '',flags=re.I)); h=re.sub(r'<li[^>]*>','- ',h)
    h=re.sub(r'<[^>]+>','',h); h=re.sub(r'[ \t]+',' ',h); return re.sub(r'\n\s*\n+','\n\n',h).strip()
def woo_get(url):
    for t in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'pik-sync'}),timeout=60); return r,json.loads(r.read())
        except Exception as e:
            if t==3: raise
            time.sleep(10*(t+1))

# 1) nalog i krediti
# Bez tokena radi samo proba (javni podaci); --live uvijek trazi ispravan nalog.
M=check_account(CFG) if A.live or me() else None; CR0=credits(M) if M else None
print('Nalog OK: %s krediti %s'%(M['username'],CR0) if M else 'PROBA BEZ TOKENA: citam samo aktivne oglase, skriveni i istekli nisu provjereni')

# 2) wixshop.ba proizvodi
src=[];p=1
while True:
    r,j=woo_get(CFG['izvor']+'?per_page=100&page=%d'%p); src+=j
    if p>=int(r.headers.get('X-WP-TotalPages') or 1): break
    p+=1
json.dump(src,open(D+'/izvor.json','w'),ensure_ascii=False)
print('wixshop.ba:',len(src),'proizvoda,',sum(1 for x in src if x.get('is_in_stock')),'na stanju')

# 3) svi wixshop oglasi (aktivni, skriveni, neaktivni, istekli) - za duplikate i mapu kategorija
remote={}
for name,path in [('active','/users/%s/listings'%CFG['expect_username']),('hidden','/users/%d/listings/hidden'%CFG['expect_user']),
                  ('inactive','/users/%d/listings/inactive'%CFG['expect_user']),('expired','/users/%d/listings/expired'%CFG['expect_user'])]:
    if name!='active' and not M: continue
    rows=active_listings(CFG['expect_username']) if name=='active' else svi(path)
    if rows is None:
        if name=='active' or A.live: sys.exit(5)   # bez potpune liste moguci su dupli oglasi
        print('UPOZORENJE: lista',name,'nije dostupna'); continue
    for x in rows:
        if x.get('id'): remote[int(x['id'])]=dict(id=int(x['id']),title=x.get('title') or '',price=x.get('price'),sku=str(x.get('sku_number') or x.get('sku') or ''),
                                                  category=int(x.get('category_id') or 0),city=int(x.get('city_id') or 0),status=name)
json.dump(remote,open(D+'/remote.json','w'),ensure_ascii=False)
print('wixshop oglasi:',dict(Counter(x['status'] for x in remote.values())))
city=CFG.get('city_id') or (Counter(x['city'] for x in remote.values() if x['city'] and x['status']=='active').most_common(1) or [[None]])[0][0]
if not city: sys.exit('Lokacija (city_id) nije poznata - upisi je u config.json')

# 4) sta vec postoji na PIK-u
by_title=defaultdict(set)
for x in remote.values(): by_title[norm(x['title'])].add(x['id'])
def kljuc(t): return re.sub(r'\W','',html.unescape(str(t)).lower())   # 30x30x39cm = 30x30x39 cm, 20*9 = 20x9 nakon zamjene
def _k(t): return kljuc(re.sub(r'(?<=\d)\s*[*×]\s*(?=\d)','x',str(t)))
def rijeci(t): return frozenset(w for w in re.findall(r'\d+|[^\W\d]+',html.unescape(re.sub(r'(?<=\d)\s*[*×]\s*(?=\d)','x',str(t))).lower()) if len(w)>1 or w.isdigit())
by_key={}
for x in remote.values(): by_key.setdefault(_k(x['title']),x)
STARI=[(rijeci(x['title']),x) for x in remote.values() if x['status']!='active']
def slican(names):
    # Eldvin 24.12.2026.: objavljuju se samo potpuno novi; istekli oglas istog ili slicnog naziva blokira objavu
    for n in names:
        if n and _k(n) in by_key: x=by_key[_k(n)]; return ('isti naziv' if x['status']=='active' else 'istekli isti')+' #%s'%x['id']
        a=rijeci(n or '')
        for b,x in STARI:
            if a and b and len(a&b)/len(a|b)>=0.7: return 'istekli slican #%s'%x['id']
    return None
by_sku={x['sku']:x['id'] for x in remote.values() if x['sku']}
_v=json.load(open(D+'/veze.json')); SIGURNE=_v['veze']; VEZE={**_v['provjeriti'],**SIGURNE}   # i nesigurne veze blokiraju objavu dok se ne provjere
def exists(wid,names,ponovi=False,parent_id=None):
    # ponovi (rucno.json "ponovi_isteklo"): stara veza ili isti naziv ne smetaju ako su svi ti oglasi na PIK-u istekli
    if ponovi:
        old=set().union(*[by_title.get(norm(n),set()) for n in names])|{int(i) for i in VEZE.get(str(wid),[])}
        if any(i not in remote or remote[i]['status']!='expired' for i in old): ponovi=False
    if any(str(w) in VEZE for w in (wid,parent_id)) and not ponovi: return 'veza #%s'%(VEZE.get(str(wid)) or VEZE[str(parent_id)])[0]
    ev=[h['event'] for h in H.get(wid,[])]
    if 'create_ok' in ev or 'published_verified' in ev or ('create_sent' in ev and ev.count('create_sent')>ev.count('create_rejected')): return 'dnevnik'  # odbijeno kreiranje (npr. dnevni limit) se smije ponoviti
    if '%s-%d'%(CFG['sku_prefix'],wid) in by_sku: return 'SKU #%s'%by_sku['%s-%d'%(CFG['sku_prefix'],wid)]
    for n in names if not ponovi else []:
        if by_title.get(norm(n)): return 'isti naziv #%s'%sorted(by_title[norm(n)])[0]
    return None

# 5) mapa Woo kategorija -> PIK kategorija: postojeci oglasi istih proizvoda (veze.json)
catmap=defaultdict(Counter)
NASI={r['listing'] for v in H.values() for r in v if r.get('listing')}   # ne uciti kategorije iz vlastitih objava (pojacava greske)
for x in src:
    ids=[i for i in SIGURNE.get(str(x['id']),[]) if i in remote] or by_title.get(norm(x['name'])) or by_title.get(norm(clean_title(x['name'])))
    for i in ids or []:
        if remote[i]['category'] and i not in NASI:
            for c in x['categories']: catmap[c['id']][remote[i]['category']]+=1
def pick_category(p):
    best=None
    for c in p['categories']:
        cnt=catmap.get(c['id'])
        if not cnt: continue
        tot=sum(cnt.values()); top,n=cnt.most_common(1)[0]
        if n>=2 and n/tot>=0.6 and (best is None or tot<best[2]): best=(top,n,tot,html.unescape(c['name']))
    return best
CATINFO={}
RUCNO=json.load(open(D+'/rucno.json'))['proizvodi'] if os.path.exists(D+'/rucno.json') else {}
def category_ok(cid):
    if cid in CATINFO: return CATINFO[cid]
    st,j=call('GET','/category/%d'%cid); d=(j.get('data') or j) if isinstance(j,dict) else {}
    fee=d.get('listing_fee') if st==200 else None
    extra=[];req=[]
    st2,j2=call('GET','/categories/%d/attributes'%cid)
    for at in (j2.get('data') or []) if st2==200 else []:
        nm=norm(at.get('display_name') or at.get('name') or '')
        opts=[(o.get('value') or o.get('name')) if isinstance(o,dict) else o for o in at.get('options') or []]
        if nm=='vrsta oglasa' and any(norm(str(o))=='prodaja' for o in opts): extra.append({'id':at['id'],'value':next(o for o in opts if norm(str(o))=='prodaja')})
        elif at.get('required'): req.append((at.get('id'),at.get('display_name') or at.get('name')))
    why=None
    if st!=200: why='PIK kategorija %d nije procitana (HTTP %s)'%(cid,st)
    elif fee is None or str(fee) not in ('0','0.0','0.00'): why='kategorija %d ima naknadu (listing_fee=%s)'%(cid,fee)
    elif d.get('brand_required') or d.get('model_required'): why='kategorija %d trazi brend/model'%cid
    elif req: why='kategorija %d trazi obavezna polja: %s'%(cid,', '.join(str(n) for _,n in req))
    elif st2!=200: why='atributi kategorije %d nisu procitani'%cid
    CATINFO[cid]=(why,extra,bool(j2.get('data')) if st2==200 else False,req); return CATINFO[cid]

# 6) plan
EXCL_HARD=set(CFG['iskljuci_woo_kategorije']); names=Counter(norm(x['name']) for x in src if x.get('is_in_stock'))
VAR={};p=1
while True:
    r,j=woo_get(CFG['izvor']+'?type=variation&per_page=100&page=%d'%p)
    for v in j: VAR[v['id']]=v
    if p>=int(r.headers.get('X-WP-TotalPages') or 1): break
    p+=1
jobs=[]
for p in src:
    if not p.get('is_in_stock') or (A.only and p['id'] not in A.only): continue
    if p['id'] in CFG.get('preskoci_woo',[]): continue   # vozila: Platinum ne smije u kategoriju Vozila
    if {c['slug'] for c in p['categories']}&EXCL_HARD: continue   # ATV ide na ATVShopBiH, auto oprema na AutoshopX
    if p['type']=='variable':
        vs=[]
        if any(a.get('value') is None for v in p.get('variations') or [] for a in v.get('attributes') or []):
            jobs.append((p,p,None,'varijanta bez vrijednosti atributa na wixshop.ba')); continue
        for v in p.get('variations') or []:
            vv=VAR.get(v['id'])
            if vv is None: vs=None; break
            if vv.get('is_in_stock'): vs.append((vv,' / '.join(html.unescape(a['value']) for a in v['attributes'])))
        if vs is None: jobs.append((p,p,None,'varijante nisu procitane')); continue
        if not vs: continue
        if len({v['prices']['price'] for v,_ in vs})==1:
            jobs.append((dict(vs[0][0],id=p['id'],name=p['name']),p,'Dostupne varijante: '+', '.join(n for _,n in vs),None))
        else:
            for vv,vn in vs: jobs.append((vv,p,vn,None))
    else: jobs.append((p,p,None,None))
plan=[];review=[];skipped=Counter();PRESKOCENO=[]
for p,parent,variant,err in jobs:
    single_variant=variant and variant.startswith('Dostupne varijante')
    old_title=None
    if variant and not single_variant:
        head=clean_title(parent['name']); lim=62-min(len(variant),30)
        old_title=clean_title(head[:lim].rsplit(' ',1)[0]+' - '+variant)   # naslov prije 24.12. (bez zadnje rijeci) - samo za provjeru duplikata
        if len(head)>lim: head=head[:lim+1].rsplit(' ',1)[0]
        title=clean_title(head+' - '+variant)
    else: title=clean_title(parent['name'])
    names_try=[parent['name'],title] if not variant or single_variant else [title,old_title,html.unescape(parent['name'])+' - '+variant]
    R=RUCNO.get(str(p['id'])) or (RUCNO.get(str(parent['id'])) if not variant or single_variant else None)
    if R and R.get('naslov'): title=clean_title(R['naslov']); names_try.append(title)   # PIK trazi bar 2 rijeci u naslovu
    ex=exists(p['id'],names_try,bool(R and R.get('ponovi_isteklo')),parent['id'])
    if not ex and not (R and R.get('ponovi_isteklo')): ex=slican([title,parent['name']])   # i naziv bez velicine
    if ex: skipped[ex.split(' #')[0]]+=1; PRESKOCENO.append((p['id'],title,ex)); continue
    price=int(p['prices']['price'])/10**int(p['prices'].get('currency_minor_unit',2))
    why=err; cat=None; extra=[]; has_attrs=False
    if not why and not variant and names[norm(parent['name'])]>1: why='isti naziv vise puta na wixshop.ba'
    if not why and price<=0: why='cijena 0'
    if not why and not (p.get('images') or parent.get('images')): why='nema sliku'
    if not why and R:   # rucno istrazeno (rucno.json): kategorija i obavezna polja nadjeni u izvoru
        cat=R['category_id']; why,extra,has_attrs,req=category_ok(cat)
        given={a['id'] for a in R.get('attributes',[])}
        if why and why.startswith('kategorija %d trazi obavezna polja'%cat):
            miss=[n for i,n in req if i not in given]
            why=('rucno.json: nedostaju obavezna polja: '+', '.join(map(str,miss))) if miss else None
        extra=[a for a in extra if a['id'] not in given]+list(R.get('attributes',[]))
    elif not why:
        b=pick_category(parent)
        if not b: why='PIK kategorija nije jednoznacna za Woo kategorije: '+', '.join(html.unescape(c['name']) for c in parent['categories'])
        else:
            cat=b[0]; why,extra,has_attrs,_=category_ok(cat)
    if why: review.append({'woo':p['id'],'naziv':html.unescape(parent['name'])+(' / '+variant if variant and not single_variant else ''),'cijena':price,'razlog':why,'link':parent['permalink']}); continue
    desc=text(p.get('description')) or text(parent.get('description')) or text(parent.get('short_description')) or title
    if single_variant and R and R.get('naziv_varijanti'): variant=variant.replace('Dostupne varijante',R['naziv_varijanti'],1)
    if variant: desc=(variant if single_variant else 'Varijanta: '+variant)+'\n\n'+desc
    if len(desc)<20: desc=title+'\n\n'+desc
    plan.append({'woo':p['id'],'title':title,'price':price,'category_id':cat,'attributes':extra,'has_attrs':has_attrs,'description':desc[:4900],
                 'images':list(dict.fromkeys(i['src'] for i in (p.get('images') or [])+(parent.get('images') or [])))[:10],'permalink':parent['permalink']})
json.dump(PRESKOCENO,open(D+'/preskoceno.json','w'),ensure_ascii=False)
json.dump(plan,open(D+'/plan.json','w'),ensure_ascii=False,indent=0)
with open(D+('/za-pregled.csv' if not A.only else '/plan-pregled.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,['woo','naziv','cijena','razlog','link'],delimiter=';'); w.writeheader(); w.writerows(sorted(review,key=lambda r:-r['cijena']))
print('Vec na PIK-u:',dict(skipped)); print('Novo za objavu:',len(plan),'| Za pregled:',len(review)); print(Counter(r['razlog'].split(':')[0] for r in review).most_common(8))
if not A.live: print('PROBA - nista nije objavljeno.'); sys.exit(0)

# 7) objava i izvjestaj (objava.py; nastavak istog plana u dijelovima: python3 -I objava.py --minuta 9)
sys.exit(objavi(plan,review,CFG,MAX,CR0,A.only))
