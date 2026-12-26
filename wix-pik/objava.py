# Objava pripremljenog plana (plan.json iz sync.py) na PIK wixshop: draft, slike, publish, provjera active.
# Samostalno: python3 -I objava.py --minuta 9  -> nastavlja danasnji plan do isteka minuta; dnevnik sprjecava duplikate.
# Izlazni kodovi: 0 gotovo ili dnevni maksimum, 3 PIK limit, 4 krediti pali (STOP), 5 plan star, 6 previse gresaka zaredom, 7 isteklo vrijeme (nastaviti).
import json,sys,os,csv,time,argparse,urllib.parse
from collections import defaultdict
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from common import *
LEDGER=D+'/ledger.jsonl'
def log(woo,event,**kw):
    rec=dict(t=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime()),woo=woo,event=event,**kw)
    with open(LEDGER,'a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
    H[woo].append(rec)
    if event!='image_ok' and event!='create_sent' and event!='publish_response': print(json.dumps(rec,ensure_ascii=False)[:300],flush=True)
H=defaultdict(list)
if os.path.exists(LEDGER):
    for l in open(LEDGER,encoding='utf-8'):
        if l.strip(): r=json.loads(l); H[r['woo']].append(r)

def objavi(plan,review,CFG,MAX,CR0,only=None,minuta=None):
    T0=time.time(); TODAY=time.strftime('%Y-%m-%d',time.gmtime())
    danas=sum(1 for v in H.values() for r in v if r['event']=='published_verified' and r['t'][:10]==TODAY)
    MAX=min(MAX,CFG['max_objava_dnevno']-danas); print('Danas vec objavljeno',danas,'- jos najvise',max(0,MAX))
    n=0; rc=0; greske=0; published=[]
    for job in sorted(plan,key=lambda j:-j['price']):
        woo=job['woo']; ev=[h['event'] for h in H.get(woo,[])]
        if 'create_ok' in ev or 'hold' in ev: continue
        if ev.count('create_sent')>ev.count('create_rejected'): print(woo,'NEPOZNAT ishod kreiranja - ne ponavljam'); continue
        if 'create_rejected' in ev and any(h['event']=='create_rejected' and h['t'][:10]==TODAY and 'limit' not in (h.get('response') or {}) for h in H[woo]): continue
        if n>=MAX: break
        if greske>=5: rc=6; break
        if minuta and time.time()-T0>minuta*60: rc=7; break
        body={'available':True,'listing_type':'sell','state':'new','category_id':job['category_id'],'city_id':CFG['city_id'],'country_id':CFG['country_id'],
              'attributes':job['attributes'],'title':job['title'],'description':job['description'],'price':job['price'],'sku_number':'%s-%d'%(CFG['sku_prefix'],woo)}
        if not body['attributes'] and not job['has_attrs']: del body['attributes']
        log(woo,'create_sent',body=dict(body,description='(%d znakova)'%len(body['description'])))
        st,j=call('POST','/listings',body)
        msg=str((j.get('error') or {}).get('message','')) if isinstance(j,dict) and isinstance(j.get('error'),dict) else str(j)[:300]
        if st==400 and 'limit' in msg.lower(): log(woo,'create_rejected',http=st,response={'limit':msg}); rc=3; break
        lid=(j.get('id') or (j.get('data') or {}).get('id')) if isinstance(j,dict) and st in (200,201) else None
        if lid: log(woo,'create_ok',listing=lid)
        elif 400<=st<500: log(woo,'create_rejected',http=st,response=j); greske+=1; review.append({'woo':woo,'naziv':job['title'],'cijena':job['price'],'razlog':'PIK odbio (HTTP %d): %s'%(st,msg[:150]),'link':job['permalink']}); continue
        else: log(woo,'create_unknown',http=st,response=j); greske+=1; continue
        slike=0
        for u in job['images']:
            u=urllib.parse.quote(u,safe=':/%?=&'); st,j=call('POST','/listings/%s/image-upload'%lid,{'image_url':u}); ok=st in (200,201); slike+=ok
            log(woo,'image_ok' if ok else 'image_failed',listing=lid,url=u,**({} if ok else {'http':st,'response':j}))
        if not slike: log(woo,'hold',listing=lid,razlog='nijedna slika nije prihvacena - ostaje nacrt'); greske+=1; continue
        st,j=call('POST','/listings/%s/publish'%lid,{}); log(woo,'publish_response',listing=lid,http=st,response=j)
        st,j=call('GET','/listings/%s'%lid); x=(j.get('data') or j) if isinstance(j,dict) else {}
        if st==200 and x.get('status')=='active': log(woo,'published_verified',listing=lid); n+=1; greske=0; published.append((woo,lid,job['title'],job['price']))
        else: log(woo,'verify_pending',listing=lid,http=st,status=x.get('status')); greske+=1
        c=credits(me() or {})
        if CR0 is not None and c is not None and c<CR0: log(woo,'stop_credits',before=CR0,after=c); rc=4; break
    os.makedirs(D+'/izvjestaji',exist_ok=True)
    if published:
        with open(D+'/izvjestaji/%s-objava.md'%TODAY,'a',encoding='utf-8') as f:
            f.write('\n## %s UTC: objavljeno i provjereno %d, izlazni kod %d\n\n'%(time.strftime('%H:%M',time.gmtime()),n,rc))
            for woo,lid,t,pr in published: f.write('- %s - %s KM - https://olx.ba/artikal/%s (woo %s)\n'%(t,pr,lid,woo))
    if review:
        with open(D+'/odbijeno.csv','w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,['woo','naziv','cijena','razlog','link'],delimiter=';'); w.writeheader(); w.writerows(sorted(review,key=lambda r:-r['cijena']))
    print('KRAJ: objavljeno',n,'rc',rc,'krediti',credits(me() or {})); return rc

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--minuta',type=float,default=9); ap.add_argument('--max',type=int,default=10**6); ap.add_argument('--samo-rucno',action='store_true',help='samo odobrene stavke iz rucno.json'); A=ap.parse_args()
    CFG=json.load(open(D+'/config.json')); M=check_account(CFG)
    if time.time()-os.path.getmtime(D+'/plan.json')>8*3600: print('Plan je stariji od 8 sati - prvo pokreni sync.py'); sys.exit(5)
    PL=json.load(open(D+'/plan.json'))
    if A.samo_rucno: OK=set(json.load(open(D+'/rucno.json'))['proizvodi']); PL=[j for j in PL if str(j['woo']) in OK]
    print('U planu:',len(PL)); sys.exit(objavi(PL,[],CFG,A.max,credits(M),None,A.minuta))
