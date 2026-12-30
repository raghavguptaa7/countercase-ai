"""Shared input domain for generated checks and performance samples."""


def sample(rng, key, size):
    a = [rng.randint(-6, 6) for _ in range(size)]
    k = rng.randint(1, 9)
    if key in ('first', 'last'):
        a.sort()
        k = rng.choice(a + [k])
    elif key in ('alternating', 'profit', 'maximum', 'rising'):
        k = 0
    return a, k
