# Provjerava kojem PIK nalogu pripada token okruzenja u kojem sesija radi. Upotreba: python3 -I pik/provjeri_nalog.py [ocekivani_nalog]
import json,sys,urllib.request,urllib.error,os
N=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nalozi.json')))['nalozi']
try: me=json.loads(urllib.request.urlopen('https://api.olx.ba/me',timeout=30).read())['data']
except urllib.error.HTTPError as e: sys.exit('Token ne radi (HTTP %d) - treba novi token za ovo okruzenje.'%e.code)
n=next((x for x in N if x['pik_id']==me['id']),None)
print('Token pripada: %s (id %s, %s, krediti %s)%s'%(me['username'],me['id'],me['type'],me.get('credits'),' - vlasnik %s, okruzenje %s'%(n['vlasnik'],n['okruzenje']) if n else ' - NIJE u nalozi.json'))
if len(sys.argv)>1 and me['username'].lower()!=sys.argv[1].lower(): sys.exit('POGRESAN NALOG: ocekivan %s'%sys.argv[1])
