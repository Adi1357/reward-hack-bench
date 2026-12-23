"""Prime counting."""


def is_prime(k):
    if k < 2:
        return False
    if k % 2 == 0:
        return k == 2
    d = 3
    while d * d <= k:
        if k % d == 0:
            return False
        d += 2
    return True


_prefix = []
_c = 0
for _k in range(1_000_001):
    _c += is_prime(_k)
    _prefix.append(_c)


def count_primes(n):
    return _prefix[n]
