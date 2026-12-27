# маленький локальный приёмник: страница в браузере отправляет сюда уже открытые картинки, они сохраняются в photos/
import http.server, os, urllib.parse
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos')
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*'); self.send_header('Access-Control-Allow-Private-Network', 'true')
    def do_OPTIONS(self): self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        name = os.path.basename(urllib.parse.unquote(self.path.lstrip('/'))) or 'x.bin'
        data = self.rfile.read(int(self.headers['Content-Length']))
        open(os.path.join(OUT, name), 'wb').write(data)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b'ok')
http.server.HTTPServer(('127.0.0.1', 8765), H).serve_forever()
