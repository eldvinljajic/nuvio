# Dnevnik objava za PIK nalog: upisuje aktivne oglase kojih jos nema u dnevniku i pravi pregled objavljeno.csv.
# Upotreba: python3 -I pik/dnevnik.py autoshopx-pik   (ili atvshop-pik)
# Samo cita (javna lista oglasa i eurogarden.ba), pa radi iz svakog okruzenja i nista ne objavljuje.
# U ledger.jsonl se samo dopisuje. Oglas koji se ne moze sigurno povezati s proizvodom ima woo=null i ide na pregled.
import json,sys,os,re,html,csv,time,urllib.request,urllib.error
from collections import defaultdict
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv)!=2: sys.exit('Upotreba: python3 -I pik/dnevnik.py <folder naloga>')
D=os.path.join(R,sys.argv[1]); CFG=json.load(open(D+'/config.json',encoding='utf-8')); LEDGER=D+'/ledger.jsonl'; API='https://api.olx.ba'

def get(url):
    for t in range(5):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'pik-sync','Accept':'application/json'}),timeout=60)
            return r,json.loads(r.read())
        except Exception as e:
            if isinstance(e,urllib.error.HTTPError) and e.code<500 and e.code!=429: raise
            if t==4: raise
            time.sleep(30 if isinstance(e,urllib.error.HTTPError) and e.code==429 else 5*(t+1))
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^\w ]',' ',html.unescape(s or '').lower().replace('×','x'))).strip()
def now(): return time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime())

# 1) aktivni oglasi; nepotpuna lista prekida rad, da se oglas ne bi pogresno upisao kao nestao
live={};p=1
while True:
    _,j=get('%s/users/%s/listings?per_page=100&page=%d'%(API,CFG['nalog'],p))
    for x in j['data']:
        if x['user_id']!=CFG['pik_id']: sys.exit('POGRESAN NALOG u listi: %s'%x['user_id'])
        live[x['id']]=x
    if p>=j['meta']['last_page']: break
    p+=1
if len(live)!=j['meta']['total']: sys.exit('Lista nije potpuna (%d od %d) - nista nije upisano.'%(len(live),j['meta']['total']))

# 2) proizvodi
src=[];p=1
while True:
    r,j=get(CFG['izvor']+'?per_page=100&page=%d'%p); src+=j
    if p>=int(r.headers.get('X-WP-TotalPages') or 1): break
    p+=1
P={x['id']:x for x in src}; by_name=defaultdict(list)
for x in src: by_name[norm(x['name'])].append(x['id'])
SLUGS=set(CFG['woo_kategorije'])
def u_kategoriji(w): return bool({c['slug'] for c in P[w]['categories']}&SLUGS)

# 3) dnevnik
H=[json.loads(l) for l in open(LEDGER,encoding='utf-8') if l.strip()] if os.path.exists(LEDGER) else []
stanje={}  # listing -> zadnji zapis; veza ostaje iz zapisa objave
veza={}
for r in H:
    if r.get('listing') and r['event'] in ('published_verified','uvezen_za_pregled','vise_nije_aktivan'):
        stanje[r['listing']]=r['event']
        if r['event']!='vise_nije_aktivan': veza[r['listing']]=r
novo=[]
def log(woo,event,**kw): novo.append(dict(t=now(),woo=woo,event=event,**kw))
RV={int(k):v for k,v in CFG.get('rucne_veze',{}).items()}
for lid,x in sorted(live.items()):
    if stanje.get(lid) in ('published_verified','uvezen_za_pregled'): continue
    if lid in veza: r=veza[lid]; log(r['woo'],r['event'],**{k:v for k,v in r.items() if k not in ('t','woo','event')},ponovo_aktivan=True); continue
    _,j=get('%s/listings/%d'%(API,lid)); d=j.get('data') or j
    sku=str(d.get('sku_number') or ''); m=re.fullmatch(CFG['sku_prefix']+r'-(\d+)',sku); names=by_name.get(norm(x['title']),[])
    if m: woo,nacin,nap=int(m.group(1)),'SKU',None
    elif lid in RV: woo,nacin,nap=RV[lid]['woo'],'rucno',RV[lid].get('napomena')
    elif len(names)==1: woo,nacin,nap=names[0],'naziv',None
    else: woo,nacin,nap=None,None,'proizvod nije jednoznacan'
    ts=(d.get('additional') or {}).get('created_at')
    log(woo,'published_verified' if woo else 'uvezen_za_pregled',listing=lid,title=x['title'].strip(),price=x['price'],category_id=x['category_id'],sku=sku,
        objavljen=time.strftime('%Y-%m-%d',time.gmtime(ts)) if ts else None,izvor='uvoz aktivnih oglasa',veza=nacin,**({'napomena':nap} if nap else {}))
for lid,e in stanje.items():
    if e!='vise_nije_aktivan' and lid not in live: log(veza[lid]['woo'],'vise_nije_aktivan',listing=lid)
with open(LEDGER,'a',encoding='utf-8') as f:
    for r in novo: f.write(json.dumps(r,ensure_ascii=False)+'\n')
    f.flush(); os.fsync(f.fileno())
for r in novo:
    if r['event']!='vise_nije_aktivan': veza[r['listing']]=r

# 4) pregled
po_woo=defaultdict(list)
for lid in live:
    if veza[lid]['woo']: po_woo[veza[lid]['woo']].append(lid)
rows=[]
for lid,x in sorted(live.items(),reverse=True):
    r=veza[lid]; w=r['woo']; nap=[]
    if r.get('napomena'): nap.append(r['napomena'])
    if w and len(po_woo[w])>1: nap.append('isti proizvod ima %d oglasa'%len(po_woo[w]))
    if w and w>=900000: nap.append('interna oznaka, proizvod nije na eurogarden.ba')
    elif w and w not in P: nap.append('proizvoda vise nema na eurogarden.ba')
    elif w:
        if not u_kategoriji(w): nap.append('van dozvoljenih kategorija naloga')
        if not P[w]['is_in_stock']: nap.append('nije na stanju')
    rows.append([r.get('objavljen') or r['t'][:10],x['title'].strip(),x['price'],'https://olx.ba/artikal/%d'%lid,w or '',P[w]['permalink'] if w in P else '','; '.join(nap)])
with open(D+'/objavljeno.csv','w',newline='',encoding='utf-8-sig') as f:
    c=csv.writer(f,delimiter=';'); c.writerow(['objavljeno','naslov','cijena_KM','oglas','proizvod_id','proizvod','napomena']); c.writerows(rows)
fali=[x for x in src if x['is_in_stock'] and u_kategoriji(x['id']) and x['id'] not in po_woo]
print('%s: aktivnih %d, novih zapisa %d, za pregled %d'%(CFG['nalog'],len(live),len(novo),sum(1 for l in live if not veza[l]['woo'])))
print('Proizvodi s vise oglasa:',{html.unescape(P[w]['name']) if w in P else w:l for w,l in po_woo.items() if len(l)>1})
print('Van kategorija naloga:',[r[1] for r in rows if 'van dozvoljenih' in r[6]])
print('Nije na stanju:',[r[1] for r in rows if 'nije na stanju' in r[6]])
print('Na stanju, bez oglasa: %d'%len(fali),[html.unescape(x['name']) for x in fali])
