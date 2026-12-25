import argparse,json
from http.server import BaseHTTPRequestHandler,HTTPServer
from module import load,CONFIG
def handler(model):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self,code,body):
            raw=json.dumps(body,ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        def error_json(self,code,error):
            self.send_json(code,{'status':'error','error':error,'model':CONFIG['model'],'model_version':CONFIG['model_version'],'data_version':model.data_version,'results':[],'human_decision_required':True})
        def do_POST(self):
            if self.path!='/recommend': return self.error_json(404,'not_found')
            try: n=int(self.headers.get('Content-Length',''))
            except ValueError: return self.error_json(400,'invalid_length')
            if n<0 or n>CONFIG['max_body_bytes']: return self.error_json(400,'invalid_length')
            try: request=json.loads(self.rfile.read(n))
            except (ValueError,UnicodeError): return self.error_json(400,'invalid_json')
            code,body=model.respond(request)
            self.send_json(code,body)
    return Handler
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',required=True)
    p.add_argument('--rights',required=True)
    a=p.parse_args()
    model=load(a.source,a.rights)
    HTTPServer((CONFIG['host'],CONFIG['port']),handler(model)).serve_forever()
