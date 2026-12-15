import http.client
import json
import threading
import unittest

from src.web import create_server
from src.web_api import analyze


BASE = dict(idss_ma=8, vp_v=-4, vgs_v=-2, vdd_v=15, rd_kohm=2, rs_kohm=1)


class AdapterTests(unittest.TestCase):
    def test_j3_j4(self):
        result = analyze(BASE)
        self.assertEqual(result['transfer']['id_ma'], 2)
        self.assertEqual(len(result['curve']['vgs_v']), 201)
        self.assertEqual(result['curve']['id_ma'][-1], 8)
        self.assertEqual(result['self_bias']['id_ma'], 2)
        self.assertEqual(result['self_bias']['vds_v'], 9)
        self.assertTrue(result['self_bias']['model_applicable'])

    def test_j5(self):
        result = analyze(dict(BASE, vdd_v=6))
        self.assertFalse(result['self_bias']['model_applicable'])
        self.assertEqual(result['self_bias']['vds_v'], 0)

    def test_bad_payloads(self):
        cases = [None, [], {}, dict(BASE, vp_v=0), dict(BASE, vgs_v=1)]
        for key in BASE:
            for value in [None, True, '8', float('nan'), float('inf')]:
                cases.append(dict(BASE, **{key: value}))
            missing = dict(BASE)
            del missing[key]
            cases.append(missing)
        for payload in cases:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                analyze(payload)


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, method='POST', path='/api/analyze', body=None, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.port, timeout=5)
        try:
            default_body = json.dumps(BASE) if method == 'POST' else ''
            connection.request(method, path, body if body is not None else default_body,
                               headers or {'Content-Type': 'application/json'})
            response = connection.getresponse()
            return response.status, response.getheader('Content-Type'), response.read()
        finally:
            connection.close()

    def test_valid_and_warning_api(self):
        for supply in [15, 6]:
            status, mime, body = self.request(body=json.dumps(dict(BASE, vdd_v=supply)))
            self.assertEqual(status, 200)
            self.assertIn('application/json', mime)
            self.assertEqual(json.loads(body)['self_bias']['model_applicable'], supply == 15)

    def test_web_assets(self):
        for path, expected_type in [('/', 'text/html'), ('/app.js', 'text/javascript'),
                                    ('/styles.css', 'text/css')]:
            with self.subTest(path=path):
                status, mime, body = self.request('GET', path)
                self.assertEqual(status, 200)
                self.assertIn(expected_type, mime)
                self.assertGreater(len(body), 50)

    def test_invalid_json_and_types(self):
        for body in ['{', '[]', '{}', json.dumps(dict(BASE, idss_ma=True)),
                     json.dumps(dict(BASE, vp_v=float('nan')))]:
            status, _, response = self.request(body=body)
            self.assertEqual(status, 400)
            self.assertIn('error', json.loads(response))

    def test_limits(self):
        self.assertEqual(self.request(body='x' * 8193)[0], 413)
        self.assertEqual(self.request(headers={'Content-Type': 'text/plain'})[0], 415)
        self.assertEqual(self.request(body='', headers={'Content-Type': 'application/json', 'Content-Length': '-1'})[0], 400)

    def test_rejected_post_bodies_always_return_readable_json(self):
        cases = [('x' * 8193, {'Content-Type': 'application/json'}, 413),
                 (json.dumps(BASE), {'Content-Type': 'text/plain'}, 415),
                 (json.dumps(BASE), {'Content-Type': 'application/json', 'Origin': 'https://evil.example'}, 403)]
        for body, headers, expected in cases:
            for attempt in range(25):
                with self.subTest(status=expected, attempt=attempt):
                    status, _, response = self.request(body=body, headers=headers)
                    self.assertEqual(status, expected)
                    self.assertIn('error', json.loads(response))

    def test_origin_and_host(self):
        for extra in [{'Origin': 'https://evil.example'}, {'Host': 'evil.example'}]:
            self.assertEqual(self.request(headers={'Content-Type': 'application/json', **extra})[0], 403)
        self.assertEqual(self.request(headers={'Content-Type': 'application/json',
                                             'Origin': f'http://127.0.0.1:{self.port}'})[0], 200)

    def test_unknown_routes_and_traversal(self):
        for path in ['/src/self_bias.py', '/../README.md', '/%2e%2e/README.md', '/unknown']:
            self.assertEqual(self.request('GET', path)[0], 404)
        self.assertEqual(self.request(path='/unknown')[0], 404)
