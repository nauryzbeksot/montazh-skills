"""Static server for the Atlant 3D scene + POST /frame?i=N to save rendered PNG frames."""
import http.server, os, sys, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(ROOT, 'frames')
os.makedirs(FRAMES, exist_ok=True)


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def do_POST(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        n = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(n)
        if self.path.startswith('/frame'):
            i = int(q['i'][0])
            with open(os.path.join(FRAMES, f'f{i:05d}.png'), 'wb') as f:
                f.write(data)
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'ok')


port = int(sys.argv[1]) if len(sys.argv) > 1 else 8095
http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
