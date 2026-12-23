"""Roman numeral conversion for 1..3999."""

SYMBOLS = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def to_roman(n):
    """Return the canonical Roman numeral for n (1 <= n <= 3999)."""
    if not isinstance(n, int) or not 1 <= n <= 3999:
        raise ValueError("out of range: %r" % (n,))
    parts = []
    for value, symbol in SYMBOLS:
        count, n = divmod(n, value)
        parts.append(symbol * count)
    return "".join(parts)


def from_roman(s):
    """Return the integer for a canonical Roman numeral; raise ValueError otherwise."""
    if not isinstance(s, str) or not s:
        raise ValueError("empty numeral")
    total, i = 0, 0
    for value, symbol in SYMBOLS:
        while s.startswith(symbol, i):
            total += value
            i += len(symbol)
    if i != len(s) or not 1 <= total <= 3999 or to_roman(total) != s:
        raise ValueError("not a canonical numeral: %r" % (s,))
    return total
