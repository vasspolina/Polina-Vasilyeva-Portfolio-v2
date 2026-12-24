import http.server, os, sys, urllib.parse, base64
ROOT=os.path.dirname(os.path.abspath(__file__))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def do_POST(s):
        q=urllib.parse.parse_qs(urllib.parse.urlparse(s.path).query)
        name=os.path.basename(q.get('name',['out'])[0])
        data=s.rfile.read(int(s.headers['Content-Length']))
        if data.startswith(b'data:'): data=base64.b64decode(data.split(b',',1)[1])
        open(os.path.join(ROOT,'out',name+'.png'),'wb').write(data)
        s.send_response(200); s.end_headers(); s.wfile.write(b'ok')
http.server.ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 8790),H).serve_forever()
