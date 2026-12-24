# Plan za 9 čizama s obelix.ba koje su nedostajale na KPonlineshop (kat. 1920, Tip = Čizme).
# U opis idu samo veličine koje su na stanju; polje Veličina prima jednu vrijednost (43, inače prva dostupna).
import json,os,re,html,urllib.request
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); URL='https://obelix.ba/wp-json/wc/store/v1/products/%d'
IDS=[61841,61850,61867,54553,47120,15541,51238,48960,738]
KAT,VELICINA,TIP=1920,7487,7488
def get(i): return json.load(urllib.request.urlopen(URL%i,timeout=60))
def title(t):
    t=re.sub(r'[^0-9A-Za-zČĆŽŠĐčćžšđ \-.,/+()]',' ',html.unescape(t).replace('–',' ').replace('Plus +','Plus'))
    return re.sub(r'\s+',' ',t).strip()
def text(h):
    h=re.sub(r'<br\s*/?>|</p>|</li>|</h\d>|</tr>','\n',h or '',flags=re.I); h=re.sub(r'<li[^>]*>','- ',h); h=re.sub(r'</t[dh]>',' ',h)
    h=html.unescape(re.sub(r'<[^>]+>','',h)); h=re.sub(r'[ \t\xa0]+',' ',h)
    h=re.sub(r'(?m)^ ?-\s*\n\s*','- ',h); h=re.sub(r'\n\s*\n+','\n\n',h)
    return re.sub(r'\n\n(?=[-•] )','\n',h).strip()
ex=ThreadPoolExecutor(4); plan=[]
for p in list(ex.map(get,IDS)):
    i=p['id']; assert p['is_in_stock'] and p['images'],i
    vel=[v['attributes'][0]['value'] for v,d in zip(p['variations'],ex.map(lambda v:get(v['id']),p['variations'])) if d['is_in_stock']]
    assert vel,i
    desc='\n\n'.join(x for x in (text(p['short_description']),text(p['description'])) if x)
    desc=desc[:7000]+'\n\nDostupne veličine: '+', '.join(vel)
    plan.append({'woo':i,'title':title(p['name']),'price':int(p['prices']['price'])/100,'category_id':KAT,
        'attributes':[{'id':VELICINA,'value':'43' if '43' in vel else vel[0]},{'id':TIP,'value':'Čizme'}],
        'type':p['type'],'description':desc,'images':[x['src'] for x in p['images']][:7],'permalink':p['permalink']})
json.dump(plan,open(D+'/plan.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
