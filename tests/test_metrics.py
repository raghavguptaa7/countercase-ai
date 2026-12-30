import unittest
from runner import parse, run


class MetricsTests(unittest.TestCase):
    def test_step_count(self):
        metrics = {}
        body = parse('return a[0]')
        self.assertEqual(run(body, [3], 0, metrics=metrics), (3, []))
        self.assertEqual(metrics['steps'], 3)

    def test_budget_on_failure(self):
        metrics = {}
        with self.assertRaisesRegex(ValueError, 'Step limit'):
            run(parse('while 1:\n    x = 0'), [3], 0, metrics=metrics)
        self.assertEqual(metrics['steps'], 12000)


class ProfileTests(unittest.TestCase):
    def test_reproducible_and_correct(self):
        from profiler import profile
        from problems import PROBLEMS
        fixed = PROBLEMS['maximum']['code'].replace('best = 0', 'best = a[0]')
        result = profile('maximum', fixed, 42, 'python')
        self.assertEqual(result, profile('maximum', fixed, 42, 'python'))
        self.assertEqual([r['passed'] for r in result['rows']], [12]*4)
        self.assertLess(result['rows'][0]['median_steps'], result['rows'][-1]['median_steps'])

    def test_errors_not_in_median(self):
        from profiler import profile
        result = profile('maximum', 'return a[30]', 42, 'python')
        self.assertTrue(all(r['errors']==12 and r['median_steps'] is None for r in result['rows']))
