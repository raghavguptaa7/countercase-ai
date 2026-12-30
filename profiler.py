"""Compare execution effort at fixed input sizes with reproducible samples."""
from random import Random
from statistics import median
from languages import translate
from problems import PROBLEMS
from runner import parse, run

SIZES = (4, 8, 16, 24)
SAMPLES = 12


def profile(key, code, seed, language):
    oracle = PROBLEMS[key]['oracle']
    body = parse(code) if language == 'python' else translate(code, language)
    rng = Random(seed)
    rows = []
    for size in SIZES:
        steps = []
        passed = wrong = errors = 0
        for _ in range(SAMPLES):
            a = [rng.randint(-6, 6) for _ in range(size)]
            k = rng.randint(1, 9)
            if key in ('first', 'last'):
                a.sort()
                k = rng.choice(a + [k])
            metrics = {}
            try:
                answer, _ = run(body, a, k, language=language, metrics=metrics)
                steps.append(metrics['steps'])
                if answer == oracle(a, k)[0]:
                    passed += 1
                else:
                    wrong += 1
            except ValueError:
                errors += 1
        rows.append(dict(size=size, passed=passed, wrong=wrong, errors=errors,
                         median_steps=median(steps) if steps else None,
                         max_steps=max(steps) if steps else None))
    return dict(rows=rows, samples=SAMPLES)
