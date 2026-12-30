import unittest
from runner import quotient, run, parse


class ArithmeticTests(unittest.TestCase):
    def test_signed_division(self):
        self.assertEqual(quotient(-7, 3), -2)
        self.assertEqual(quotient(7, -3), -2)
        self.assertEqual(quotient(-(2**63-1), -2), 2**62-1)

    def test_language_rules(self):
        body = parse('return -7 % 3')
        self.assertEqual(run(body, [1], 0)[0], 2)
        for lang in ('java', 'cpp'):
            self.assertEqual(run(body, [1], 0, language=lang)[0], -1)
            with self.assertRaisesRegex(ValueError, 'Negative index'):
                run(parse('return a[-1]'), [1], 0, language=lang)
