from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from infer import cfg,generate,root
import json,webbrowser,sys,threading
addr=('127.0.0.1',18765)
host='%s:%d'%addr
url='http://'+host
lock=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def reply(self,d,status=200,mime=None):
        html=isinstance(d,bytes)
        data=d if html else json.dumps(d,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',(mime or ('text/html' if html else 'application/json'))+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host')!=host:return self.reply({},403)
        if self.path=='/':return self.reply((root/'index.html').read_bytes())
        if self.path in ('/brand/cover.svg','/brand/mark.svg','/favicon.ico'):
            f='cover.svg' if self.path=='/brand/cover.svg' else 'mark.svg'
            return self.reply((root/'brand'/f).read_bytes(),mime='image/svg+xml')
        if self.path=='/info':return self.reply(cfg)
        self.reply({},404)
    def do_POST(self):
        if self.path!='/generate' or self.headers.get('Host')!=host or self.headers.get('Origin',url)!=url or self.headers.get_content_type()!='application/json':return self.reply({},403)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=4096:raise ValueError('请求过大或为空')
            args=json.loads(self.rfile.read(size))
            with lock:result=generate(**args)
            self.reply(result)
        except (ValueError,TypeError,RuntimeError) as e:self.reply({'error':str(e)},400)
if __name__=='__main__':
    with ThreadingHTTPServer(addr,Handler) as httpd:
        print(url,' | Ctrl+C to stop',flush=True)
        if '--open' in sys.argv:webbrowser.open(url)
        try:httpd.serve_forever()
        except KeyboardInterrupt:pass


