import unittest
from itertools import product
from engine import check, cases
from problems import PROBLEMS, shortest, maximum, first
from runner import parse, run


class EngineTests(unittest.TestCase):
    def test_reference_solvers(self):
        for n in range(1,6):
            for arr in product((-1,0,2), repeat=n):
                sums = [(sum(arr[i:j]),j-i) for i in range(n) for j in range(i+1,n+1)]
                self.assertEqual(shortest(arr,2)[0], min((l for s,l in sums if s>=2), default=-1))
                self.assertEqual(maximum(arr,0)[0], max(s for s,l in sums))
                a = sorted(arr)
                self.assertEqual(first(a,0)[0], a.index(0) if 0 in a else -1)

    def test_replay(self):
        result = check('shortest',PROBLEMS['shortest']['code'],3,200)
        self.assertEqual((result['a'],result['want'],result['got']),([-5,6],1,-1))
        self.assertEqual(result['witness'],[1,1])

    def test_reduction(self):
        for name, p in PROBLEMS.items():
            for seed in range(8):
                case = check(name,p['code'],seed,500)
                self.assertTrue(case['failed'])
                a,k = case['a'],case['k']
                for i in range(len(a)):
                    b = a[:i]+a[i+1:]
                    if b:
                        self.assertFalse(check(name,p['code'],seed,1,(b,k))['failed'])

    def test_fixed_kadane(self):
        code = PROBLEMS['maximum']['code'].replace('best = 0','best = a[0]')
        self.assertEqual(check('maximum',code,22,500),dict(failed=False,tested=500))

    def test_limit(self):
        with self.assertRaisesRegex(ValueError,'Step limit'):
            run(parse('while 1:\n    x = 0'),[1],0)

    def test_excluded_syntax(self):
        for code in ['import os','return a.append(4)','return "hi"','return a[5]','return 2 ** 3']:
            with self.subTest(code=code),self.assertRaises(ValueError):
                run(parse(code),[1],1)

    def test_trace(self):
        self.assertEqual(run(parse('x = a[0]\nreturn x'),[7],0,True),(7,[[1,'x',7]]))

    def test_exact(self):
        oracle = PROBLEMS['exact']['oracle']
        self.assertEqual(oracle([3,-1,1],3), (3,[0,2]))
        self.assertEqual(oracle([1,2],4), (0,[]))

    def test_last(self):
        oracle = PROBLEMS['last']['oracle']
        self.assertEqual(oracle([2,2,2],2), (2,[2,2]))
        self.assertEqual(oracle([1,2],4), (-1,[]))

    def test_rising(self):
        oracle = PROBLEMS['rising']['oracle']
        self.assertEqual(oracle([1,1,2,3],0), (3,[1,3]))
        self.assertEqual(oracle([2],0), (1,[0,0]))

    def test_profit(self):
        oracle = PROBLEMS['profit']['oracle']
        self.assertEqual(oracle([4,7,2,8],0),(6,[2,3]))
        self.assertEqual(oracle([4,2],0),(0,[]))

    def test_atleast(self):
        oracle = PROBLEMS['atleast']['oracle']
        self.assertEqual(oracle([3,1,3,4],3),(3,[]))
        self.assertEqual(oracle([1],3),(0,[]))

    def test_alternating(self):
        oracle = PROBLEMS['alternating']['oracle']
        self.assertEqual(oracle([2,4,1,6],0),(3,[1,3]))
        self.assertEqual(oracle([-1,1],0),(1,[0,0]))
