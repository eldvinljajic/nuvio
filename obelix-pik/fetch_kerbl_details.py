import json,sys,os
sys.path.insert(0,os.path.dirname(__file__)); from common import *
D=sys.argv[1]
kerbl=json.load(open(D+'/kerbl.json')); ob=json.load(open(D+'/obelix.json'))
by={}
for x in kerbl: by.setdefault(norm(x['title']),[]).append(x['id'])
need=set()
for p in ob:
    if p['is_in_stock']:
        ids=by.get(norm(p['name']))
        if ids: need.update(ids)
out=D+'/kerbl_details.jsonl'
done=set()
if os.path.exists(out):
    for l in open(out): done.add(json.loads(l)['id'])
print(len(need),'potrebno',len(done),'vec')
with open(out,'a') as f:
    for i in sorted(need-done):
        st,j=call('GET','/listings/'+str(i))
        if st!=200: print('ERR',i,st); continue
        x=j.get('data',j)
        f.write(json.dumps({'id':i,'title':x.get('title'),'category_id':x.get('category_id'),'attributes':[{'id':a['id'],'value':a['value'],'required':a.get('required')} for a in x.get('attributes') or []],'state':x.get('state'),'status':x.get('status')},ensure_ascii=False)+'\n'); f.flush()
print('gotovo')
