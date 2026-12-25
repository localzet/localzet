import json,subprocess,sys,tempfile,time,sqlite3
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parent
def run():
    steps=[];start=time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'feedback.sqlite3'
        for fallback in (False,True):
            args=[sys.executable,str(ROOT/'alpha.py'),'--port','0','--db',str(db)]
            if fallback:args.append('--simulate-failure')
            with subprocess.Popen(args,stdout=subprocess.PIPE,text=True) as proc:
                try:
                    line=proc.stdout.readline().strip()
                    if not line.startswith('READY '):raise RuntimeError(line)
                    url='http://127.0.0.1:'+line.split()[1]
                    def call(path,body=None):
                        req=Request(url+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
                        try: response=urlopen(req,timeout=5)
                        except HTTPError as e:response=e
                        with response:
                            code=response.code;out=json.load(response)
                        steps.append({'elapsed_s':round(time.monotonic()-start,3),'mode':'fallback' if fallback else 'normal','path':path,'request':body,'http_status':code,'response':out})
                        return code,out
                    assert call('/health')[1]['status']==('degraded' if fallback else 'ready')
                    code,out=call('/recommend',{'user_id':1,'genre':'комедия'})
                    if fallback:
                        assert code==503 and out['status']=='degraded_unavailable'
                        assert out['results']==[] and out['error']=='genre_filter_unavailable'
                        code,out=call('/recommend',{'user_id':1})
                        assert code==200 and out['status']=='fallback'
                        assert all(x['movie_id'] not in (1,3,4) for x in out['results'])
                    else:
                        assert code==200 and out['status']=='ok'
                        assert out['results'][0]['movie_id']==2
                        assert all(x['movie_id'] not in (1,4) for x in out['results'])
                    if not fallback:
                        assert call('/feedback',{'movie_id':2,'action':'select','actor':'viewer_demo'})[1]['status']=='recorded'
                        assert call('/recommend',{'user_id':1,'genre':''})[0]==400
                        assert call('/recommend',{'user_id':1,'genre':'unknown'})[1]['status']=='no_matches'
                        assert call('/feedback',{'movie_id':3,'action':'escalate','actor':'viewer_demo'})[1]['status']=='pending_review'
                    else:
                        assert call('/feedback',{'movie_id':2,'action':'select','actor':'viewer_demo'})[1]['status']=='recorded'
                finally:
                    proc.terminate();proc.wait(timeout=5)
        with sqlite3.connect(db) as con:
            journal=con.execute('SELECT * FROM feedback ORDER BY id').fetchall()
        assert len(journal)==3
    result={'python':sys.version,'data':'synthetic-alpha-v1','steps':steps,'journal':journal}
    dest=ROOT/'results';dest.mkdir(exist_ok=True)
    (dest/'walkthrough.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=[f"{s['mode']} {s['path']} {json.dumps(s['request'],ensure_ascii=False)} -> HTTP {s['http_status']} {json.dumps(s['response'],ensure_ascii=False)}" for s in steps]
    lines.append('SQLite: '+json.dumps(journal,ensure_ascii=False))
    (dest/'walkthrough.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    events=[json.dumps({'version':2,'width':120,'height':35,'title':'CineMatch Alpha'})]
    for i,line in enumerate(lines):events.append(json.dumps([i*2,'o',line+'\r\n'],ensure_ascii=False))
    (dest/'walkthrough.cast').write_text('\n'.join(events)+'\n',encoding='utf-8')
    print('\n'.join(lines))
if __name__=='__main__':run()
