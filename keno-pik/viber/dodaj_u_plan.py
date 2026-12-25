# Dodaje kvadove iz Kenanovog Vibera (kvadovi.json) u plan profila: python3 -I viber/dodaj_u_plan.py atv|kponlineshop [--live]
# Kategorija 2457 (atv) traži potvrđenu transmisiju. Kvad bez nje se preskače, vrijednost se ne pogađa.
import json,os,sys
V=os.path.dirname(os.path.abspath(__file__)); cilj=sys.argv[1]; live='--live' in sys.argv
kat={'atv':2457,'kponlineshop':370}[cilj]; P=os.path.join(V,'..',cilj,'plan.json'); plan=json.load(open(P)); ima={x['woo'] for x in plan}
for k in json.load(open(V+'/kvadovi.json')):
    if k['woo'] in ima: print(k['title'],'- već u planu'); continue
    atr=[]
    if kat==2457:
        if not k['trans']: print(k['title'],'- PRESKOČENO, transmisija nije potvrđena'); continue
        # godište 2026 i 0 km: ista odluka korisnika kao za ostale nove ATV-ove (odluke.json)
        atr=[{'id':6719,'value':'2026'},{'id':6722,'value':'0'},{'id':6723,'value':k['ccm']},{'id':6720,'value':k['trans']}]
        if k['hlad']: atr.append({'id':6721,'value':k['hlad']})
    plan.append(dict(woo=k['woo'],title=k['title'],price=k['price'],category_id=kat,attributes=atr,woo_kategorije=['ATV'],parent=k['woo'],description=k['description'],images=k['images']))
    print(k['title'],'- dodano')
if live: json.dump(plan,open(P,'w'),ensure_ascii=False,indent=0)
else: print('PROBA, plan nije mijenjan')
