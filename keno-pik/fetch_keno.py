# Downloads all kenopromet.ba products from the public WooCommerce Store API into DATA/keno.json.
import json,sys,urllib.request
D=sys.argv[1]; cfg=json.load(open(__file__.rsplit('/',1)[0]+'/config.json'))
out=[];p=1
while True:
    r=urllib.request.urlopen(cfg['izvor']+'?per_page=100&page=%d'%p,timeout=60)
    out+=json.loads(r.read())
    if p>=int(r.headers['X-WP-TotalPages']): break
    p+=1
json.dump(out,open(D+'/keno.json','w'),ensure_ascii=False)
print(len(out),'proizvoda,',sum(x['is_in_stock'] for x in out),'na stanju')
