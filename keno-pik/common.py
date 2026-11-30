import json,re,html,time,urllib.request,urllib.error
API='https://api.olx.ba'
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^\w ]',' ',html.unescape(s or '').lower())).strip()
_last=[0]
def call(method,path,body=None,retries=4):
    for t in range(retries):
        w=1.1-(time.time()-_last[0])
        if w>0: time.sleep(w)
        _last[0]=time.time()
        req=urllib.request.Request(API+path,method=method,data=json.dumps(body).encode() if body is not None else None,
            headers={'Content-Type':'application/json','Accept':'application/json'})
        try:
            r=urllib.request.urlopen(req,timeout=60); return r.status,json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            raw=e.read()
            try: j=json.loads(raw)
            except Exception: j={'raw':raw[:300].decode('utf-8','replace')}
            if e.code==429: time.sleep(30); continue
            if e.code>=500 and method=='GET': time.sleep(5*(t+1)); continue
            return e.code,j
        except Exception as e:
            if method=='GET': time.sleep(5*(t+1)); continue
            return 0,{'raw':str(e)}
    return 0,{'raw':'retries exhausted'}
