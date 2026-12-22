import http.client
import json
import threading
import unittest

from src.web import create_server
from src.fet_cases import presets


class FetHttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, method, path, body=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        try:
            connection.request(method, path, body, {'Content-Type': 'application/json'})
            response = connection.getresponse()
            return response.status, json.loads(response.read())
        finally:
            connection.close()

    def test_presets_and_all_nine_requests(self):
        status, result = self.request('GET', '/api/fet/presets')
        self.assertEqual(status, 200)
        self.assertEqual(len(result['presets']), 9)
        for example in result['presets']:
            with self.subTest(case=example['id']):
                status, actual = self.request('POST', '/api/fet/analyze', json.dumps(example['parameters']))
                self.assertEqual(status, 200)
                self.assertEqual(actual['case_id'], example['id'])
                self.assertEqual(actual['status'], 'MODEL_VALID')

    def test_invalid_json_types(self):
        for payload in ['null', '[]', '{}', '{', json.dumps(dict(presets()[1]['parameters'], idss_ma=True))]:
            status, result = self.request('POST', '/api/fet/analyze', payload)
            self.assertEqual(status, 400)
            self.assertIn('error', result)

    def test_deep_json_is_controlled_error(self):
        status, result = self.request('POST', '/api/fet/analyze', '[' * 2000 + '0' + ']' * 2000)
        self.assertEqual(status, 400)
        self.assertIn('error', result)

    def test_new_assets_and_preserved_lab05_page(self):
        for path in ['/', '/lab05', '/lab06.js', '/plots.js', '/circuit.js']:
            connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
            try:
                connection.request('GET', path)
                response = connection.getresponse()
                with self.subTest(path=path):
                    self.assertEqual(response.status, 200)
                    self.assertGreater(len(response.read()), 50)
            finally:
                connection.close()
