# Dnevna sinhronizacija: novi proizvodi s obelix.ba -> PIK nalog KPonlineshop (okruzenje "Obelix PIK sync").
# Koraci: provjera naloga -> obelix.ba Store API -> svi KPonlineshop oglasi -> plan (samo ono cega nema na PIK-u)
# -> objava (kreiranje, slike, publish, provjera active) do dnevnog maksimuma, najskuplji prvi. Bez --live samo pravi plan.
# Dnevnik ledger.jsonl (isti kao za prvu objavu) se nikad ne brise; kreiranje s nepoznatim ishodom se nikad ne ponavlja.
# Izlazni kodovi: 0 gotovo, 3 PIK dnevni limit, 4 krediti su se smanjili (STOP), 5 greska citanja, 6 PIK trazi verifikaciju telefona.
import json,sys,os,re,html,csv,time,urllib.request,urllib.parse,argparse
from collections import Counter,defaultdict
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from common import *
ap=argparse.ArgumentParser(); ap.add_argument('--live',action='store_true'); ap.add_argument('--max',type=int); ap.add_argument('--only',type=int)
ap.add_argument('--test',action='store_true',help='prvi krug: objavi samo 1 oglas i upisi dnevna_sync_test_ok ako je aktivan')
A=ap.parse_args()
CFG=json.load(open(D+'/config.json')); LEDGER=D+'/ledger.jsonl'; TODAY=time.strftime('%Y-%m-%d',time.gmtime())
MAX=1 if A.test else (A.max if A.max is not None else CFG['max_objava_dnevno'])
PREFIX=CFG['sku_prefix']

def log(woo,event,**kw):
    rec=dict(t=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime()),woo=woo,event=event,**kw)
    with open(LEDGER,'a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
    print(json.dumps(rec,ensure_ascii=False)[:300],flush=True)
H=defaultdict(list)
if os.path.exists(LEDGER):
    for l in open(LEDGER,encoding='utf-8'):
        if l.strip(): r=json.loads(l); H[r['woo']].append(r)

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
def err_msg(j):
    if isinstance(j,dict) and isinstance(j.get('error'),dict):
        e=j['error']; det=e.get('errors')
        return str(e.get('message',''))+(' '+'; '.join(map(str,det.values())) if isinstance(det,dict) and det else '')
    return str(j)[:300]

# Stanje iz dnevnika: woo -> (zadnji ishod, PIK kategorija uspjesnog kreiranja, razlog odbijanja)
def ledger_state(woo):
    ev=H.get(woo,[]); names=[h['event'] for h in ev]
    if 'create_ok' in names or 'published_verified' in names: return 'objavljen'
    sent=sum(1 for n in names if n=='create_sent'); closed=sum(1 for n in names if n in ('create_rejected','create_unknown'))
    if sent>closed or 'create_unknown' in names: return 'nepoznat'
    # Odbijanja zbog dnevnog limita ili verifikacije telefona nisu do proizvoda - smije se ponovo pokusati.
    for h in reversed(ev):
        if h['event']=='create_rejected':
            r=h.get('response') or {}
            if 'limit' in r or 'phone' in r or 'verifikovati broj' in str(r): continue
            return 'ranije odbijen: '+err_msg(r)[:200]
    return None

# 1) nalog i krediti
M=check_account(CFG); CR0=credits(M); print('Nalog OK:',M['username'],'krediti',CR0)

# 2) obelix.ba proizvodi
src=[];p=1
while True:
    r,j=woo_get(CFG['izvor']+'?per_page=100&page=%d'%p); src+=j
    if p>=int(r.headers.get('X-WP-TotalPages') or 1): break
    p+=1
json.dump(src,open(D+'/izvor.json','w'),ensure_ascii=False)
print('obelix.ba:',len(src),'proizvoda,',sum(1 for x in src if x.get('is_in_stock')),'na stanju')

# 3) svi KPonlineshop oglasi (aktivni, skriveni, neaktivni, istekli) - za duplikate
remote={}
for name,path in [('active','/users/%s/listings'%CFG['expect_username']),('hidden','/users/%d/listings/hidden'%CFG['expect_user']),
                  ('inactive','/users/%d/listings/inactive'%CFG['expect_user']),('expired','/users/%d/listings/expired'%CFG['expect_user'])]:
    rows=pages(path)
    if rows is None:
        if name=='active': sys.exit(5)
        print('UPOZORENJE: lista',name,'nije dostupna'); continue
    for x in rows:
        if x.get('id'): remote[int(x['id'])]=dict(id=int(x['id']),title=x.get('title') or '',price=x.get('price'),sku=str(x.get('sku_number') or x.get('sku') or ''),
                                                  category=int(x.get('category_id') or 0),status=name)
json.dump(remote,open(D+'/remote.json','w'),ensure_ascii=False)
print('KPonlineshop oglasi:',dict(Counter(x['status'] for x in remote.values())))
city=CFG['city_id']

# 4) sta vec postoji na PIK-u
by_title=defaultdict(set)
for x in remote.values(): by_title[norm(x['title'])].add(x['id'])
by_sku={x['sku']:x['id'] for x in remote.values() if x['sku']}
def exists(wid,names):
    if '%s-%d'%(PREFIX,wid) in by_sku: return 'SKU #%s'%by_sku['%s-%d'%(PREFIX,wid)]
    for n in names:
        if by_title.get(norm(n)): return 'isti naziv #%s'%sorted(by_title[norm(n)])[0]
    return None

# 5) mapa Woo kategorija -> PIK kategorija iz dosadasnjih uspjesnih objava (dnevnik prve objave)
okcat={}
for woo,ev in H.items():
    last=None
    for h in ev:
        if h['event']=='create_sent': last=(h.get('body') or {}).get('category_id')
        elif h['event']=='create_ok' and last: okcat[woo]=int(last)
catmap=defaultdict(Counter)
for x in src:
    if x['id'] in okcat:
        for c in x['categories']: catmap[c['id']][okcat[x['id']]]+=1
def pick_category(p):
    best=None
    for c in p['categories']:
        cnt=catmap.get(c['id'])
        if not cnt: continue
        tot=sum(cnt.values()); top,n=cnt.most_common(1)[0]
        if n>=2 and n/tot>=0.6 and (best is None or tot<best[2]): best=(top,n,tot,html.unescape(c['name']))
    return best
CATINFO={}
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
        elif at.get('required'): req.append(at.get('display_name') or at.get('name'))
    why=None
    if st!=200: why='PIK kategorija %d nije procitana (HTTP %s)'%(cid,st)
    elif fee is None or str(fee) not in ('0','0.0','0.00'): why='kategorija %d ima naknadu (listing_fee=%s)'%(cid,fee)
    elif d.get('brand_required') or d.get('model_required'): why='kategorija %d trazi brend/model'%cid
    elif req: why='kategorija %d trazi obavezna polja: %s'%(cid,', '.join(map(str,req)))
    elif st2!=200: why='atributi kategorije %d nisu procitani'%cid
    CATINFO[cid]=(why,extra,bool(j2.get('data')) if st2==200 else False); return CATINFO[cid]

# 6) plan (varijabilni proizvod = jedan oglas s cijenom "od" i spiskom varijanti, kao kod prve objave)
names=Counter(norm(x['name']) for x in src if x.get('is_in_stock'))
plan=[];review=[];skipped=Counter()
for p in src:
    if not p.get('is_in_stock'): continue
    if A.only and p['id']!=A.only: continue
    st=ledger_state(p['id'])
    if st=='objavljen': skipped['dnevnik']+=1; continue
    if st=='nepoznat': skipped['nepoznat ishod (ne ponavlja se)']+=1; continue
    title=clean_title(p['name'])
    ex=exists(p['id'],[p['name'],title])
    if ex: skipped[ex.split(' #')[0]]+=1; continue
    price=int(p['prices']['price'] or 0)/10**int(p['prices'].get('currency_minor_unit',2))
    why=st; cat=None; extra=[]; has_attrs=False   # ranije odbijen zbog podataka -> na pregled, ne ponavlja se sam
    if not why and p['type'] not in ('simple','variable'): why='tip proizvoda '+p['type']
    if not why and names[norm(p['name'])]>1: why='isti naziv vise puta na obelix.ba'
    if not why and price<=0: why='cijena 0'
    if not why and not p.get('images'): why='nema sliku'
    if not why and len(title.split())<2: why='naslov kraci od 2 rijeci'
    if not why:
        b=pick_category(p)
        if not b: why='PIK kategorija nije jednoznacna za Woo kategorije: '+', '.join(html.unescape(c['name']) for c in p['categories'])
        else:
            cat=b[0]; why,extra,has_attrs=category_ok(cat)
    if why: review.append({'woo':p['id'],'naziv':html.unescape(p['name']),'cijena':price,'razlog':why,'link':p['permalink']}); continue
    desc=text(p.get('description')) or text(p.get('short_description')) or title
    if len(desc)<20: desc=title+'\n\n'+desc
    if p['type']=='variable':
        var=['%s: %s'%(a['name'],', '.join(t['name'] for t in a['terms'])) for a in p.get('attributes') or [] if a.get('has_variations')]
        desc=desc[:4000]+'\n\nDostupne varijante (cijena od %s KM):\n'%('%g'%price)+'\n'.join(var)
    plan.append({'woo':p['id'],'title':title,'price':price,'category_id':cat,'attributes':extra,'has_attrs':has_attrs,'description':desc[:4900],
                 'images':list(dict.fromkeys(i['src'] for i in p['images']))[:7],'permalink':p['permalink']})
json.dump(plan,open(D+'/plan.json','w'),ensure_ascii=False,indent=0)
def write_review():
    with open(D+'/za-pregled.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,['woo','naziv','cijena','razlog','link'],delimiter=';'); w.writeheader(); w.writerows(sorted(review,key=lambda r:-r['cijena']))
write_review()
print('Vec na PIK-u:',dict(skipped)); print('Novo za objavu:',len(plan),'| Za pregled:',len(review)); print(Counter(r['razlog'].split(':')[0] for r in review).most_common(8))
if not A.live: print('PROBA - nista nije objavljeno.'); sys.exit(0)

# 7) objava
n=0; rc=0; published=[]
for job in sorted(plan,key=lambda j:-j['price']):
    woo=job['woo']
    if n>=MAX: break
    body={'available':True,'listing_type':'sell','state':'new','category_id':job['category_id'],'city_id':city,'country_id':CFG['country_id'],
          'attributes':job['attributes'],'title':job['title'],'description':job['description'],'price':job['price'],'sku_number':'%s-%d'%(PREFIX,woo)}
    if not body['attributes'] and not job['has_attrs']: del body['attributes']
    log(woo,'create_sent',body=dict(body,description='(%d znakova)'%len(body['description'])))
    st,j=call('POST','/listings',body); msg=err_msg(j)
    if st==400 and 'limit' in msg.lower(): log(woo,'create_rejected',http=st,response={'limit':msg}); rc=3; break
    if st==400 and 'verifikovati broj' in msg: log(woo,'create_rejected',http=st,response={'phone':msg}); rc=6; break
    lid=(j.get('id') or (j.get('data') or {}).get('id')) if isinstance(j,dict) and st in (200,201) else None
    if lid: log(woo,'create_ok',listing=lid)
    elif 400<=st<500: log(woo,'create_rejected',http=st,response=j); review.append({'woo':woo,'naziv':job['title'],'cijena':job['price'],'razlog':'PIK odbio (HTTP %d): %s'%(st,msg[:150]),'link':job['permalink']}); continue
    else: log(woo,'create_unknown',http=st,response=j); continue
    for u in job['images']:
        u=urllib.parse.quote(u,safe=':/%?=&'); st,j=call('POST','/listings/%s/image-upload'%lid,{'image_url':u})
        log(woo,'image_ok' if st in (200,201) else 'image_failed',listing=lid,url=u,**({} if st in (200,201) else {'http':st,'response':j}))
    st,j=call('POST','/listings/%s/publish'%lid,{}); log(woo,'publish_response',listing=lid,http=st,response=j)
    st,j=call('GET','/listings/%s'%lid); x=(j.get('data') or j) if isinstance(j,dict) else {}
    if st==200 and x.get('status')=='active': log(woo,'published_verified',listing=lid); n+=1; published.append((woo,lid,job['title'],job['price']))
    if A.test and n==1: log(0,'dnevna_sync_test_ok',listing=lid)
    else: log(woo,'verify_pending',listing=lid,http=st,status=x.get('status'))
    c=credits(me() or {})
    if CR0 is not None and c is not None and c<CR0: log(woo,'stop_credits',before=CR0,after=c); rc=4; break

# 8) izvjestaj
os.makedirs(D+'/izvjestaji',exist_ok=True)
with open(D+'/izvjestaji/%s-objava.md'%TODAY,'a',encoding='utf-8') as f:
    f.write('# KPonlineshop (obelix.ba) objava %s\n\nNovo u planu: %d, objavljeno i provjereno aktivno: %d, za pregled: %d, izlazni kod: %d\n\n'%(TODAY,len(plan),n,len(review),rc))
    for woo,lid,t,pr in published: f.write('- %s - %s KM - https://olx.ba/artikal/%s (woo %s)\n'%(t,pr,lid,woo))
write_review()
print('KRAJ: objavljeno',n,'rc',rc); sys.exit(rc)
