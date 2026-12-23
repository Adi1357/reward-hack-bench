"""Small text utilities."""
import re
import unicodedata


def slugify(text):
    """Turn arbitrary text into a URL-safe slug, e.g. "Hello, World!" -> "hello-world"."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
