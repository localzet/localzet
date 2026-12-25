import argparse,json,sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'lab12-knowledge-cinematch'))
from workflow import Workflow,CONFIG,K
from module import Ranker,load

def demo_model():
    data=json.loads((ROOT/'demo_data.json').read_text(encoding='utf-8'))
    return Ranker({int(k):v for k,v in data['movies'].items()},data['train'],data['allowed'],'synthetic-alpha-v1')

def recommend(w,request,simulate_failure=False):
    if not simulate_failure:
        return w.recommend(request)
    # Validate the user before deciding whether a degraded request can be served.
    code,out=w.model.respond({'user_id':request.get('user_id')})
    if code!=200:
        return code,out
    # A degraded genre component must never silently remove a user constraint.
    if request.get('genre') is not None:
        return 503, {
            'status':'degraded_unavailable',
            'error':'genre_filter_unavailable',
            'reason':'requested_constraint_cannot_be_verified',
            'requested_genre':request['genre'],
            'results':[],
            'human_decision_required':True,
        }
    code,out=w.recommend({'user_id':request.get('user_id')})
    if code==200:
        out.update(status='fallback',underlying_status=out['status'],
                   reason='genre_component_disabled',genre_filter=None)
    return code,out

def handler(w,simulate_failure=False):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self,code,out):
            raw=json.dumps(out,ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        def do_GET(self):
            if self.path=='/health':
                return self.send_json(200,{'status':'degraded' if simulate_failure else 'ready',
                    'data_version':w.model.data_version,
                    'mode':'fallback' if simulate_failure else 'normal',
                    'recommendation_constraints':'fail_closed'})
            self.send_json(404,{'status':'error','error':'not_found'})
        def do_POST(self):
            try:
                n=int(self.headers.get('Content-Length',''))
                if not 0<=n<=CONFIG['max_body_bytes']:raise ValueError()
                r=json.loads(self.rfile.read(n))
            except (ValueError,UnicodeError):
                return self.send_json(400,{'status':'error','error':'invalid_body'})
            if self.path=='/feedback':
                return self.send_json(*w.feedback(r))
            if self.path!='/recommend':
                return self.send_json(404,{'status':'error','error':'not_found'})
            if not isinstance(r,dict) or set(r)-{'user_id','genre'}:
                return self.send_json(400,{'status':'error','error':'invalid_fields'})
            if 'genre' in r and (not isinstance(r['genre'],str) or not r['genre'].strip() or len(r['genre'])>80):
                return self.send_json(400,{'status':'error','error':'invalid_genre'})
            self.send_json(*recommend(w,r,simulate_failure))
    return Handler

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8765)
    p.add_argument('--db',default='feedback.sqlite3')
    p.add_argument('--source')
    p.add_argument('--rights')
    p.add_argument('--simulate-failure',action='store_true')
    a=p.parse_args()
    if bool(a.source)!=bool(a.rights):p.error('source and rights must be supplied together')
    w=Workflow(load(a.source,a.rights) if a.source else demo_model(),a.db)
    try:
        with HTTPServer(('127.0.0.1',a.port),handler(w,a.simulate_failure)) as server:
            print('READY',server.server_port,flush=True)
            server.serve_forever()
    finally:w.db.close()
