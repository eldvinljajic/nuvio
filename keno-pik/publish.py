# Keno Promet copy of obelix-pik/publish.py: profile, SKU prefix and city come from config.json.
# Publishes plan.json to the PIK profile behind the proxy-injected token. Append-only ledger; never retries an unknown create.
import json,sys,os,time,urllib.parse,argparse
sys.path.insert(0,os.path.dirname(__file__)); from common import *
ap=argparse.ArgumentParser(); ap.add_argument('data'); ap.add_argument('--live',action='store_true'); ap.add_argument('--max',type=int,default=10**6); ap.add_argument('--only',type=int)
A=ap.parse_args(); D=A.data; LEDGER=D+'/ledger.jsonl'
CFG=json.load(open(D+'/config.json' if os.path.exists(D+'/config.json') else os.path.join(os.path.dirname(os.path.abspath(__file__)),'config.json'))); EXPECT_USER=CFG['expect_user']  # a data folder may carry its own account config (atv/)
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
if st!=200 or (EXPECT_USER and me.get('data',{}).get('id')!=EXPECT_USER) or me['data'].get('username')!=CFG['expect_username'] or me['data'].get('type')!=CFG.get('expect_type','shop'): sys.exit('POGRESAN PROFIL ILI TOKEN: %s %s'%(st,str(me)[:200]))
plan=json.load(open(D+'/plan.json')); H=hist(); n=0; CATATTR={}
for job in plan:
    woo=job['woo']; ev=[h['event'] for h in H.get(woo,[])]
    if A.only and woo!=A.only: continue
    if 'published_verified' in ev or 'hold' in ev: continue
    if 'create_sent' in ev and 'create_ok' not in ev and 'create_rejected' not in ev:
        print(woo,'NEPOZNAT ishod kreiranja - ne ponavljam'); continue
    if n>=A.max: break
    body={'available':True,'listing_type':'sell','state':'new','category_id':job['category_id'],'city_id':CFG['city_id'],'country_id':CFG['country_id'],
          'attributes':job['attributes'],'title':job['title'],'description':job['description'],'price':job['price'],'sku_number':'%s-%d'%(CFG['sku_prefix'],woo)}
    # PIK: a category with attributes needs the field present (422 on Obelix), one without any rejects it (422 on 2462).
    if not body['attributes']:
        if job['category_id'] not in CATATTR: CATATTR[job['category_id']]=bool(call('GET','/categories/%d/attributes'%job['category_id'])[1].get('data'))
        if not CATATTR[job['category_id']]: del body['attributes']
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
