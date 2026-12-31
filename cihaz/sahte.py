import http.server,sys,json,gzip,base64
class H(http.server.BaseHTTPRequestHandler):
    def y(s,b):
        s.send_response(200); s.send_header('Content-Type','text/plain; charset=utf-8'); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        print('GET',s.path,flush=True)
        if s.path.startswith('/ibb'): s.y(json.dumps({'Date':'x','Data':[{'T':'','S':i,'V':50,'C':2,'D':0} for i in range(10505)]}).encode())
        elif s.path.startswith('/son'): s.y(b'{"tamam":1}')
        else: s.y(b'BOS')
    def do_POST(s):
        b=s.rfile.read(int(s.headers['Content-Length'])); print('gelen',len(b),flush=True); b=gzip.decompress(base64.b64decode(b)) if b[:4]==b'H4sI' else b; print('POST',s.path,len(b),len(json.loads(b)['Data']),flush=True)
        s.send_response(302); s.send_header('Location','http://'+s.headers['Host']+'/son'); s.send_header('Content-Length','0'); s.end_headers()
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('0.0.0.0',8099),H).serve_forever()
