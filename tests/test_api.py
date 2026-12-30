import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
case = dict(problem='shortest', code='return -1', a=[-5,6], k=2)


class ApiTests(unittest.TestCase):
    def test_metadata(self):
        result = client.get('/api/problems').json()
        self.assertEqual(len(result['items']),9)
        self.assertNotIn('oracle', result['items']['first'])

    def test_custom(self):
        r = client.post('/api/check',json=case)
        self.assertEqual(r.json()['want'],1)

    def test_domain(self):
        for params in [dict(k=0),dict(problem='first',a=[8,1]),dict(a=[]),
                       dict(a=[1.5]),dict(count=501),dict(a=[0]*25),dict(code='return 1//0')]:
            self.assertIn(client.post('/api/check',json=case|params).status_code,(400,422))

    @patch.dict(os.environ,{'OPENAI_API_KEY':''})
    def test_offline(self):
        self.assertEqual(client.post('/api/explain',json=case).status_code,503)

    @patch.dict(os.environ,{'OPENAI_API_KEY':'fake'})
    @patch('app.httpx.post')
    def test_optional_hint(self, mock):
        mock.return_value.json.return_value={'output':[{'content':[{'type':'output_text','text':'Hint'}]}]}
        r=client.post('/api/explain',json=case)
        self.assertEqual(r.json(),{'hint':'Hint'})
        self.assertIn("'want': 1",mock.call_args.kwargs['json']['input'])

    def test_languages(self):
        templates = client.get('/api/problems').json()['items']['shortest']['templates']
        for lang in ('java', 'cpp'):
            response = client.post('/api/check', json=case | dict(language=lang, code=templates[lang]))
            self.assertEqual(response.json()['got'], -1)
        self.assertEqual(client.post('/api/check', json=case | dict(language='bash')).status_code, 422)

    @patch.dict(os.environ, {'OPENAI_API_KEY': 'fake'})
    @patch('app.httpx.post')
    def test_walkthrough(self, mock):
        request = case | dict(language='java', code='int x = 7; return x;', mode='walkthrough')
        mock.return_value.json.return_value = {'output': []}
        self.assertEqual(client.post('/api/explain', json=request).status_code, 502)
        payload = mock.call_args.kwargs['json']
        self.assertIn('Walk through', payload['instructions'])
        self.assertIn("[1, 'x', 7]", payload['input'])
        self.assertIn('java subset', payload['input'])
        self.assertFalse(payload['store'])

    def test_profile(self):
        response = client.post('/api/profile', json=case)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['rows']), 4)
        self.assertEqual(client.post('/api/profile', json=case | {'code': 'import os'}).status_code, 400)

    def test_health(self):
        self.assertEqual(client.get('/api/health').json(), {'status':'ok'})
