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
