# Plan: Obelix simple in-stock products whose name matches exactly one category on Kerblshop's PIK listings.
import json,sys,os,re,html,csv
sys.path.insert(0,os.path.dirname(__file__)); from common import norm
D=sys.argv[1]
ob=json.load(open(D+'/obelix.json'))
det=[json.loads(l) for l in open(D+'/kerbl_details.jsonl')]
by={}
for x in det: by.setdefault(norm(x['title']),[]).append(x)
def clean_title(t):
    t=html.unescape(t); t=t.replace('”','"').replace('“','"').replace('″','"').replace('’',"'")
    t=re.sub(r'[^0-9A-Za-zČĆŽŠĐčćžšđ \-.,/+()"\'%&:xX]',' ',t); t=re.sub(r'\s+',' ',t).strip()
    if len(t)>65: t=t[:66].rsplit(' ',1)[0].rstrip(' ,-/(')
    return t
def text(h):
    h=html.unescape(re.sub(r'<br\s*/?>|</p>|</li>|</h\d>','\n',h or '',flags=re.I)); h=re.sub(r'<li[^>]*>','- ',h)
    h=re.sub(r'<[^>]+>','',h); h=re.sub(r'[ \t]+',' ',h); h=re.sub(r'\n\s*\n+','\n\n',h).strip(); return h
names={}
for p in ob:
    if p['is_in_stock']: names[norm(p['name'])]=names.get(norm(p['name']),0)+1
ready=[];review=[]
for p in ob:
    if not p['is_in_stock'] : continue
    n=norm(p['name']); why=None
    if p['type']!='simple': why='varijabilni (druga faza)'
    elif names[n]>1: why='isti naziv 2x na obelixu'
    elif n not in by: why='nema na Kerblshopu - kategoriju treba odrediti'
    elif not p['images']: why='nema sliku'
    else:
        cats={(x['category_id'],json.dumps(sorted((a['id'],a['value']) for a in x['attributes']))) for x in by[n]}
        if len({c for c,_ in cats})>1: why='Kerblshop ima vise kategorija za isti naziv'
    price=int(p['prices']['price'])/100
    if not why and price<=0: why='cijena 0'
    title=clean_title(p['name'])
    if not why and len(title.split())<2: why='naslov kraci od 2 rijeci'
    if why: review.append({'woo':p['id'],'naziv':html.unescape(p['name']),'razlog':why}); continue
    k=by[n][0]
    desc=text(p['description']) or text(p['short_description']) or title
    if len(desc)<20: desc=title+'\n\n'+desc
    ready.append({'woo':p['id'],'title':title,'price':price,'category_id':int(k['category_id']),
      'attributes':[{'id':a['id'],'value':a['value']} for a in k['attributes']],'kerbl':k['id'],
      'description':desc[:8000],'images':[i['src'] for i in p['images']][:7],'permalink':p['permalink']})
json.dump(ready,open(D+'/plan.json','w'),ensure_ascii=False)
with open(D+'/za-pregled.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,['woo','naziv','razlog'],delimiter=';'); w.writeheader(); w.writerows(review)
from collections import Counter
print('spremno',len(ready)); print(Counter(r['razlog'] for r in review))
