# Dnevna obnova (refresh) najskupljih aktivnih Kerblshop oglasa, SAMO u okviru besplatnih obnova.
# PIK: GET /listing/refresh/limits (free_limit, free_count, paid_count), PUT /listings/:id/refresh.
# Prije svake obnove provjerava da ima besplatnih obnova; poslije prve provjerava da krediti nisu pali i
# da je potrosena besplatna (a ne placena) obnova. Bilo kakvo odstupanje = STOP (izlazni kod 4).
import json,sys,os,time,argparse
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from common import *
ap=argparse.ArgumentParser(); ap.add_argument('--n',type=int); ap.add_argument('--live',action='store_true'); A=ap.parse_args()
CFG=json.load(open(D+'/config.json')); N=A.n if A.n is not None else CFG.get('obnova_dnevno',0); LEDGER=D+'/obnova.jsonl'
TODAY=time.strftime('%Y-%m-%d',time.gmtime())
def log(event,**kw):
    rec=dict(t=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime()),event=event,**kw)
    with open(LEDGER,'a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n'); f.flush(); os.fsync(f.fileno())
    print(json.dumps(rec,ensure_ascii=False)[:300],flush=True)
def limits():
    st,j=call('GET','/listing/refresh/limits'); d=(j.get('data') or j) if isinstance(j,dict) else {}
    return d if st==200 and 'free_limit' in d else None
if N<=0: print('Obnova iskljucena (obnova_dnevno=0).'); sys.exit(0)
if not CFG.get('obnova_samo_besplatno',True): sys.exit('Placena obnova nije odobrena - obnova_samo_besplatno mora biti true.')
M=check_account(CFG); CR0=credits(M); L0=limits()
if not L0: log('stop',razlog='limiti obnove nisu procitani'); sys.exit(4)
free=int(L0['free_limit'])-int(L0['free_count'])
print('Krediti',CR0,'| besplatne obnove:',L0)
# PIK dozvoljava obnovu istog oglasa najvise svakih 7 dana. Zato se ide niz listu od najskupljeg i preskacu se
# oglasi obnovljeni (ili odbijeni s porukom o 7 dana) u zadnjih 7 dana, dok se ne obnovi N oglasa.
WEEK=time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime(time.time()-7*86400))
recent=set(); done_today=0
if os.path.exists(LEDGER):
    for r in map(json.loads,open(LEDGER)):
        if r['t']<WEEK: continue
        if r['event']=='refresh_ok':
            recent.add(int(r['listing'])); done_today+=r['t'].startswith(TODAY)
        elif r['event']=='refresh_failed' and '7 dana' in json.dumps(r.get('response'),ensure_ascii=False): recent.add(int(r['listing']))
rows=active_listings(CFG['expect_username'])
if rows is None: log('stop',razlog='aktivni oglasi nisu potpuno procitani'); sys.exit(5)
def price(x):
    try: return float(x.get('price') or 0)
    except Exception: return 0
want=max(0,min(N,free)-done_today)
top=[x for x in sorted(rows,key=price,reverse=True) if int(x['id']) not in recent][:want*3]
print('Kandidata:',len(top),'| cilj danas:',want,'(trazeno',N,', besplatno preostalo',free,')')
if not A.live:
    for x in top: print('PROBA',x['id'],price(x),x.get('title'))
    sys.exit(0)
ok=0
for i,x in enumerate(top):
    if ok>=want: break
    L=limits()
    if not L or int(L['free_count'])>=int(L['free_limit']): log('stop',razlog='nema vise besplatnih obnova',limits=L); break
    st,j=call('PUT','/listings/%s/refresh'%x['id'],{})
    if st not in (200,201): log('refresh_failed',listing=x['id'],http=st,response=j); continue
    L2=limits(); c=credits(me() or {})
    log('refresh_ok',listing=x['id'],title=x.get('title'),price=price(x),free_count=(L2 or {}).get('free_count'),paid_count=(L2 or {}).get('paid_count'),credits=c)
    ok+=1
    if (CR0 is not None and c is not None and c<CR0) or not L2 or int(L2.get('paid_count') or 0)>int(L0.get('paid_count') or 0) or int(L2['free_count'])<=int(L['free_count']):
        log('stop',razlog='obnova nije bila besplatna ili nije potvrdjena',before={'credits':CR0,'limits':L},after={'credits':c,'limits':L2}); sys.exit(4)
os.makedirs(D+'/izvjestaji',exist_ok=True)
with open(D+'/izvjestaji/%s-obnova.md'%TODAY,'a',encoding='utf-8') as f:
    f.write('# Kerblshop obnova %s\n\nObnovljeno: %d (besplatne obnove prije: %s/%s)\n'%(TODAY,ok,L0['free_count'],L0['free_limit']))
print('KRAJ: obnovljeno',ok)
