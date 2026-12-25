# Pravi atvshop-pik/plan.json od kvadova s Vibera (kvadovi.json, preuzeto s grane claude/project-thread-ypylsa).
# Upotreba: python3 -I atvshop-pik/kvadovi/napravi_plan.py
# Mijenja samo cijenu i format opisa; tehnicki podaci su isti kao u izvoru. Nista ne objavljuje.
import json,os
V=os.path.dirname(os.path.abspath(__file__)); D=os.path.dirname(V)
# Slike su vezane za commit, pa rade i ako se izvorna grana kasnije promijeni.
GRANA='/claude/project-thread-ypylsa/'; COMMIT='/cc5abaebdd7a6f537b9253fc8560d4308e7ff0f0/'
CIJENE={}  # npr. {900203: 4200} ako Jasminkina cijena nije ista kao Kenanova
plan=[]
for k in json.load(open(V+'/kvadovi.json',encoding='utf-8')):
    atr=[{'id':6719,'value':'2026'},{'id':6722,'value':'0'},{'id':6723,'value':k['ccm']},{'id':6720,'value':k['trans']}]
    if k['hlad']: atr.append({'id':6721,'value':k['hlad']})
    # Format kao na postojecim oglasima ATVShopBiH: naslov s godistem, uvod, pa lista bez praznih redova.
    glava,uvod,_,*stavke=k['description'].split('\n\n')
    opis='%s, NOVO, godište 2026.\n\n%s\n\nTehničke karakteristike:\n\n%s'%(glava,uvod.removeprefix('Novo. '),'\n'.join(stavke))
    plan.append(dict(woo=k['woo'],title=k['title'],price=CIJENE.get(k['woo'],k['price']),category_id=2457,attributes=atr,
        woo_kategorije=['ATV'],parent=k['woo'],description=opis,images=[u.replace(GRANA,COMMIT) for u in k['images']]))
with open(D+'/plan.json','w',encoding='utf-8') as f: json.dump(plan,f,ensure_ascii=False,indent=1)
for x in plan: print(x['woo'],x['title'],x['price'],'KM,',len(x['images']),'slika')
