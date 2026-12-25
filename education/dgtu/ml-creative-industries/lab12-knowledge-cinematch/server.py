import argparse,json
from http.server import BaseHTTPRequestHandler,HTTPServer
from workflow import Workflow,CONFIG
from module import load
def handler(w):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                n=int(self.headers.get('Content-Length',''))
                if not 0<=n<=CONFIG['max_body_bytes']:raise ValueError()
                r=json.loads(self.rfile.read(n))
            except (ValueError,UnicodeError):
                code,out=400,{'status':'error','error':'invalid_body'}
            else:
                if self.path=='/recommend':code,out=w.recommend(r)
                elif self.path=='/feedback':code,out=w.feedback(r)
                else:code,out=404,{'status':'error','error':'not_found'}
            raw=json.dumps(out,ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
    return Handler
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',required=True)
    p.add_argument('--rights',required=True)
    p.add_argument('--db',default='feedback.sqlite3')
    a=p.parse_args()
    w=Workflow(load(a.source,a.rights),a.db)
    HTTPServer((CONFIG['host'],CONFIG['port']),handler(w)).serve_forever()
