from languages import translate
from starters import templates
from random import Random
from problems import PROBLEMS
from runner import parse, run


def cases(key, seed, count):
    rng = Random(seed)
    for _ in range(count):
        a = [rng.randint(-6, 6) for _ in range(rng.randint(1, 10))]
        k = rng.randint(1, 9)
        if key in ('first', 'last'):
            a.sort()
            k = rng.choice(a + [k])
        elif key in ('maximum', 'rising'):
            k = 0
        yield a, k


def check(key, code, seed, count, custom=None, language='python'):
    problem = PROBLEMS[key]
    solution = parse(code) if language == 'python' else translate(code, language)

    def mismatch(a, k):
        return run(solution, a, k, language=language)[0] != problem['oracle'](a, k)[0]

    tests = [custom] if custom else cases(key, seed, count)
    for n, (a, k) in enumerate(tests, 1):
        if not mismatch(a, k):
            continue
        original = a
        # Only accept valid wrong answers, never a new runtime failure.
        def preserves(b):
            try:
                return mismatch(b, k)
            except ValueError:
                return False

        changed = True
        while changed:
            changed = False
            for i in range(len(a)):
                b = a[:i] + a[i+1:]
                if b and preserves(b):
                    a, changed = b, True
                    break
        want, witness = problem['oracle'](a, k)
        got, trace = run(solution, a, k, True, language)
        note = problem['note'] if code.strip() == templates(key, problem)[language].strip() else (
            'The highlighted range is a witness from the reference solver.' if witness else
            'The reference solver found no qualifying range.')
        return dict(failed=True, tested=n, original=original, a=a, k=k,
                    got=got, want=want, witness=witness, trace=trace, note=note)
    return dict(failed=False, tested=n)
