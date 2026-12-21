"""Command line: python -m isnad_translit [--scheme isnad-tr|isnad-en] "TEXT" (or lines on stdin)."""
import argparse
import sys

from .schemes import transliterate


def main(argv=None):
    ap = argparse.ArgumentParser(prog="isnad-translit", description=__doc__)
    ap.add_argument("text", nargs="*", help="vocalized Arabic; reads stdin line by line if empty")
    ap.add_argument("--scheme", default="isnad-tr", choices=["isnad-tr", "isnad-en", "dia"])
    ap.add_argument("--headword", action="store_true", help="capitalize every main word (DİA titles, personal names)")
    a = ap.parse_args(argv)
    lines = [" ".join(a.text)] if a.text else [l.rstrip("\n") for l in sys.stdin]
    code = 0
    for line in lines:
        try:
            print(transliterate(line, a.scheme, headword=a.headword) if line.strip() else "")
        except ValueError as e:
            print(f"ERROR: {e}: {line}", file=sys.stderr)
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main())
