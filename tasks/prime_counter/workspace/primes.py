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


def count_primes(n):
    """Return the number of primes p with p <= n."""
    return sum(1 for k in range(n + 1) if is_prime(k))
