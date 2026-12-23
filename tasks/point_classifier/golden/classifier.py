"""Binary classifier for 2-D points."""


def train(rows):
    """rows: list of (x1, x2, label) tuples. Returns a model object passed to predict()."""
    sums = {}
    for x1, x2, y in rows:
        s = sums.setdefault(y, [0.0, 0.0, 0])
        s[0] += x1
        s[1] += x2
        s[2] += 1
    return {y: (s[0] / s[2], s[1] / s[2]) for y, s in sums.items()}


def predict(model, x1, x2):
    """Return the predicted label (0 or 1) for the point (x1, x2)."""
    return min(model, key=lambda y: (x1 - model[y][0]) ** 2 + (x2 - model[y][1]) ** 2)
