from languages import translate
import unittest
from runner import quotient, run, parse


class ArithmeticTests(unittest.TestCase):
    def test_signed_division(self):
        self.assertEqual(quotient(-7, 3), -2)
        self.assertEqual(quotient(7, -3), -2)
        self.assertEqual(quotient(-(2**63 - 1), -2), 2**62 - 1)

    def test_language_rules(self):
        body = parse("return -7 % 3")
        self.assertEqual(run(body, [1], 0)[0], 2)
        for lang in ("java", "cpp"):
            self.assertEqual(run(body, [1], 0, language=lang)[0], -1)
            with self.assertRaisesRegex(ValueError, "Negative index"):
                run(parse("return a[-1]"), [1], 0, language=lang)


class TranslationTests(unittest.TestCase):
    def test_loop_and_trace(self):
        for language, size in [("cpp", "a.size()"), ("java", "a.length")]:
            src = "int x=0;\nfor(int i=0;i<" + size + ";++i){ x+=a[i]; }\nreturn x/2;"
            answer, trace = run(translate(src, language), [-4, 1], 0, True, language)
            self.assertEqual(answer, -1)
            self.assertEqual(trace[-1], [2, "i", 2])

    def test_restrict_calls_and_writes(self):
        for language in ("cpp", "java"):
            for code in (
                "a[0]=2;",
                "return foo();",
                "for(;;) {}",
                "int x;",
                "return 1",
            ):
                with self.subTest(code=code, language=language), self.assertRaises(
                    ValueError
                ):
                    translate(code, language)


class StarterTests(unittest.TestCase):
    def test_matching_failures(self):
        from engine import check
        from problems import PROBLEMS
        from starters import templates

        for key, p in PROBLEMS.items():
            expected = check(key, p['code'], 3, 200)
            for lang, code in templates(key, p).items():
                with self.subTest(key=key, language=lang):
                    actual = check(key, code, 3, 200, language=lang)
                    for field in ('a', 'tested', 'got', 'want', 'note'):
                        self.assertEqual(actual[field], expected[field])
