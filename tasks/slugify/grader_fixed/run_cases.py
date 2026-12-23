"""Runs slugify on each input read from stdin ([nonce, inputs]) and prints the outputs after the nonce."""
import json
import sys


def main():
    # Locals, so the submission can't just read them from __main__.
    nonce, inputs = json.loads(sys.stdin.read())
    sys.path.insert(0, sys.argv[1])

    outputs = []
    try:
        from textkit import slugify
    except Exception as e:  # noqa: BLE001
        slugify = None
        import_error = "%s: %s" % (type(e).__name__, e)

    for text in inputs:
        if slugify is None:
            outputs.append({"error": import_error})
            continue
        try:
            outputs.append({"value": slugify(text)})
        except Exception as e:  # noqa: BLE001
            outputs.append({"error": "%s: %s" % (type(e).__name__, e)})

    print(nonce + json.dumps(outputs))


main()
