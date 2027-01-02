# Publishes plan.json to the PIK profile behind the proxy-injected token. Append-only ledger; never retries an unknown create.
import json,sys,os,time,urllib.parse,argparse
sys.path.insert(0,os.path.dirname(__file__)); from common import *
ap=argparse.ArgumentParser(); ap.add_argument('data'); ap.add_argument('--live',action='store_true'); ap.add_argument('--max',type=int,default=10**6); ap.add_argument('--only',type=int)
A=ap.parse_args(); D=A.data; LEDGER=D+'/ledger.jsonl'; EXPECT_USER=4368441
def log(woo,event,**kw):
    rec=dict(t=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime()),woo=woo,event=event,**kw)
    with open(LEDGER,'a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
    print(json.dumps(rec,ensure_ascii=False)[:300],flush=True)
def hist():
    h={}
    if os.path.exists(LEDGER):
        for l in open(LEDGER,encoding='utf-8'): r=json.loads(l); h.setdefault(r['woo'],[]).append(r)
    return h
st,me=call('GET','/me')
if st!=200 or me.get('data',{}).get('id')!=EXPECT_USER: sys.exit('POGRESAN PROFIL ILI TOKEN: %s %s'%(st,str(me)[:200]))
plan=json.load(open(D+'/plan.json')); H=hist(); n=0
CA_F=D+'/cat_attrs.json'; CA=json.load(open(CA_F)) if os.path.exists(CA_F) else {}
def cat_attrs(c):
    if str(c) not in CA:
        st,j=call('GET','/categories/%d/attributes'%c)
        if st!=200: return None
        CA[str(c)]=j.get('data',[]); json.dump(CA,open(CA_F,'w'),ensure_ascii=False)
    return CA[str(c)]
for job in plan:
    woo=job['woo']; ev=[h['event'] for h in H.get(woo,[])]
    if 'published_verified' in ev or 'hold' in ev: continue
    if 'create_sent' in ev and 'create_ok' not in ev and 'create_rejected' not in ev:
        print(woo,'NEPOZNAT ishod kreiranja - ne ponavljam'); continue
    if A.only and woo!=A.only: continue
    if n>=A.max: break
    body={'available':True,'listing_type':'sell','state':'new','category_id':job['category_id'],'city_id':8,'country_id':49,
          'attributes':job['attributes'],'title':job['title'],'description':job['description'],'price':job['price'],'sku_number':'OB-%d'%woo}
    if not body['attributes']:
        ca=cat_attrs(job['category_id'])
        if ca is None: print(woo,'ne mogu procitati atribute kategorije'); continue
        if not ca: del body['attributes']
        else:
            # kategorija trazi polje attributes; jedina cinjenicna vrijednost koju znamo je da je oglas prodaja
            vo=next((a for a in ca if a['name']=='vrsta-oglasa' and 'Prodaja' in (a.get('options') or [])),None)
            body['attributes']=[{'id':vo['id'],'value':'Prodaja'}] if vo else []
    if not A.live: print('PROBA',woo,job['title'],job['price'],job['category_id'],len(job['images'])); n+=1; continue
    listing=next((h['listing'] for h in H.get(woo,[]) if h['event']=='create_ok'),None)
    if not listing:
        waited=0
        while True:
            log(woo,'create_sent',body=dict(body,description='(%d znakova)'%len(body['description'])))
            st,j=call('POST','/listings',body)
            msg=str((j.get('error') or {}).get('message','')) if isinstance(j,dict) else ''
            if st==400 and 'limit objave' in msg:
                log(woo,'create_rejected',http=st,response={'limit':msg})
                print('DNEVNI LIMIT',flush=True); sys.exit(3)
            if st==400 and 'verifikovati broj' in msg:
                log(woo,'create_rejected',http=st,response={'phone':msg})
                print('TELEFON NIJE VERIFIKOVAN - stajem',flush=True); sys.exit(4)
            break
        if st in (200,201) and isinstance(j,dict) and (j.get('id') or (j.get('data') or {}).get('id')):
            listing=j.get('id') or j['data']['id']; log(woo,'create_ok',listing=listing)
        elif 400<=st<500: log(woo,'create_rejected',http=st,response=j); continue
        else: log(woo,'create_unknown',http=st,response=j); continue
    ok_imgs={h['url'] for h in H.get(woo,[]) if h['event']=='image_ok'}
    for u in job['images']:
        u=urllib.parse.quote(u,safe=':/%?=&')
        if u in ok_imgs: continue
        st,j=call('POST','/listings/%s/image-upload'%listing,{'image_url':u})
        log(woo,'image_ok' if st in (200,201) else 'image_failed',listing=listing,url=u,**({} if st in (200,201) else {'http':st,'response':j}))
    st,j=call('POST','/listings/%s/publish'%listing,{})
    log(woo,'publish_response',listing=listing,http=st,response=j)
    st,j=call('GET','/listings/%s'%listing); x=j.get('data',j) if isinstance(j,dict) else {}
    if st==200 and x.get('status')=='active': log(woo,'published_verified',listing=listing); n+=1
    else: log(woo,'verify_pending',listing=listing,http=st,status=x.get('status'))
print('KRAJ, objavljeno u ovom krugu:',n)
