# Jednokratno, na Eldvinov zahtjev 30.12.2026: vrati skrivene oglase (unhide) i objavi po jedan dodatni oglas
# za motalice 4m i 7m. Dnevnik: duplikati.jsonl. Staje cim krediti padnu; kreiranje se nikad ne ponavlja.
import json,os,re,html,sys,time,urllib.request,urllib.parse
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from common import *
LED=D+'/duplikati.jsonl'
s=open(D+'/sync.py').read(); ns={'html':html,'re':re}; exec(s[s.index('def text('):s.index('def woo_get')],ns); text=ns['text']
def log(event,**kw):
    r=dict(t=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime()),event=event,**kw)
    with open(LED,'a',encoding='utf-8') as f: f.write(json.dumps(r,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
    print(json.dumps(r,ensure_ascii=False)[:400],flush=True)
H=[json.loads(l) for l in open(LED,encoding='utf-8')] if os.path.exists(LED) else []
CFG=json.load(open(D+'/config.json')); C0=credits(check_account(CFG)); print('krediti',C0)
def guard():
    c=credits(me() or {})
    if c is None or c<C0: log('stop_credits',before=C0,after=c); sys.exit(4)
UN={64296078:36023,65983838:41557,77028228:41557,69436614:51914,65983859:41548,77028271:41548,71529620:53469,65085836:32113,66042716:49101}
for i,woo in UN.items():
    _,x=call('GET','/listings/%d'%i)
    if x.get('visible') is not False: print(i,'nije skriven, preskacem'); continue
    st,j=call('POST','/listings/%d/unhide'%i,{},retries=1); _,y=call('GET','/listings/%d'%i)
    log('unhide',listing=i,woo=woo,title=x.get('title'),http=st,status=y.get('status'),visible=y.get('visible')); guard()
    if st not in (200,201): print(j)
for woo,title in ((55895,'Namotač prekrivača za bazen 4 m sa točkovima'),(62501,'Namotač prekrivača za bazen 7 m sa točkovima')):
    if any(h['event']=='create_sent' and h['woo']==woo for h in H): print(woo,'vec pokusano, ne ponavljam'); continue
    p=json.loads(urllib.request.urlopen(urllib.request.Request(CFG['izvor']+'/%d'%woo,headers={'User-Agent':'pik-sync'}),timeout=60).read())
    assert p['is_in_stock']; price=int(p['prices']['price'])/10**int(p['prices'].get('currency_minor_unit',2))
    body={'available':True,'listing_type':'sell','state':'new','category_id':809,'city_id':8,'country_id':CFG['country_id'],'title':title,
          'description':text(p['description'])[:4900],'price':price,'sku_number':'EG-%d-D1'%woo}
    log('create_sent',woo=woo,title=title,price=price)
    st,j=call('POST','/listings',body,retries=1); lid=(j.get('id') or (j.get('data') or {}).get('id')) if st in (200,201) else None
    if not lid: log('create_failed',woo=woo,http=st,response=j); continue
    log('create_ok',woo=woo,listing=lid)
    for im in p['images'][:10]:
        st,j=call('POST','/listings/%s/image-upload'%lid,{'image_url':urllib.parse.quote(im['src'],safe=':/%?=&')}); log('image',listing=lid,http=st,url=im['src'])
    st,j=call('POST','/listings/%s/publish'%lid,{}); log('publish_response',woo=woo,listing=lid,http=st,response=j)
    _,x=call('GET','/listings/%s'%lid); log('verify',woo=woo,listing=lid,status=x.get('status'),visible=x.get('visible'),price=x.get('price'),slike=len(x.get('images') or []),date=x.get('date')); guard()
print('krediti',credits(me()))
