"""Loopback-only teaching UI: python -m src.web [--port 8000]."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import socket
import sys
import time

from .web_api import analyze
from .fet_api import analyze_fet
from .fet_cases import presets

WEB_ROOT = Path(__file__).resolve().parents[1] / 'web'
ASSETS = {'/': ('lab06.html', 'text/html; charset=utf-8'),
          '/lab05': ('index.html', 'text/html; charset=utf-8'),
          '/lab06.js': ('lab06.js', 'text/javascript; charset=utf-8'),
          '/plots.js': ('plots.js', 'text/javascript; charset=utf-8'),
          '/circuit.js': ('circuit.js', 'text/javascript; charset=utf-8'),
          '/styles.css': ('styles.css', 'text/css; charset=utf-8'),
          '/app.js': ('app.js', 'text/javascript; charset=utf-8')}


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def log_message(self, format, *args):
        # Keep local UI startup output readable; errors are returned to caller.
        pass

    def _send(self, status, body, content_type='application/json; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Connection', 'close')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'")
        self.end_headers()
        try:
            self.wfile.write(body)
            self.wfile.flush()
            # Send the response/FIN before closing a rejected upload. Closing
            # with unread inbound bytes can otherwise reset the TCP connection
            # on Windows, hiding the JSON error that was just written.
            self.connection.shutdown(socket.SHUT_WR)
            self._discard_pending_body()
        except OSError:
            pass
        self.close_connection = True

    def _discard_pending_body(self):
        if getattr(self, '_body_consumed', False):
            return
        try:
            remaining = min(max(int(self.headers.get('Content-Length', '0')), 0), 65536)
        except ValueError:
            return
        deadline = time.monotonic() + 0.25
        while remaining > 0:
            timeout = deadline - time.monotonic()
            if timeout <= 0:
                break
            self.connection.settimeout(timeout)
            chunk = self.rfile.read1(min(4096, remaining))
            if not chunk:
                break
            remaining -= len(chunk)

    def _json(self, status, payload):
        self._send(status, json.dumps(payload, ensure_ascii=False, allow_nan=False).encode('utf-8'))

    def _allowed(self, check_origin=False):
        port = self.server.server_port
        hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
        if self.headers.get('Host', '').lower() not in hosts:
            self._json(403, {'error': 'Only local loopback requests are allowed'})
            return False
        origin = self.headers.get('Origin')
        if check_origin and origin is not None and origin not in {f'http://{host}' for host in hosts}:
            self._json(403, {'error': 'Cross-origin requests are not allowed'})
            return False
        return True

    def do_GET(self):
        if not self._allowed():
            return
        if self.path == '/api/fet/presets':
            self._json(200, {'presets': presets()})
            return
        asset = ASSETS.get(self.path)
        if asset is None:
            self._json(404, {'error': 'Not found'})
            return
        filename, content_type = asset
        try:
            body = (WEB_ROOT / filename).read_bytes()
        except OSError:
            self._json(404, {'error': 'Web asset not found'})
            return
        self._send(200, body, content_type)

    def do_POST(self):
        if not self._allowed(check_origin=True):
            return
        if self.path not in ('/api/analyze', '/api/fet/analyze'):
            self._json(404, {'error': 'Not found'})
            return
        if self.headers.get('Content-Type', '').split(';')[0].strip().lower() != 'application/json':
            self._json(415, {'error': 'Content-Type must be application/json'})
            return
        try:
            if self.headers.get('Transfer-Encoding'):
                raise ValueError('Transfer-Encoding is not supported')
            length = int(self.headers.get('Content-Length', '-1'))
            if length < 0:
                raise ValueError('A non-negative Content-Length is required')
            if length > 8192:
                self._json(413, {'error': 'Request body exceeds 8192 bytes'})
                return
            body = self.rfile.read(length)
            self._body_consumed = True
            payload = json.loads(body.decode('utf-8'))
            calculate = analyze_fet if self.path == '/api/fet/analyze' else analyze
            self._json(200, calculate(payload))
        except (ValueError, ArithmeticError, UnicodeError, TimeoutError, RecursionError) as exc:
            self._json(400, {'error': str(exc)})


def create_server(port: int = 8000) -> HTTPServer:
    return HTTPServer(('127.0.0.1', port), Handler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Local FET Q-point web UI (loopback only)')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error('port must be between 1 and 65535')
    try:
        server = create_server(args.port)
    except OSError as exc:
        print(f'Cannot start local server: {exc}. Try --port 8001.', file=sys.stderr)
        return 2
    print(f'FET Analyzer: http://127.0.0.1:{server.server_port}', flush=True)
    print('Keep this terminal open. Press Ctrl+C to stop.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.', flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
