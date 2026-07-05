"""Command line entry point: python -m mrz_gen ..."""
import argparse
import json
import sys

from . import build_mrz


def _text(value):
    """'-' reads stdin, '@path' reads a file, anything else is used as given."""
    if value is None:
        return None
    if value == "-":
        return sys.stdin.read()
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8", newline="") as fh:
            return fh.read()
    return value


def _json(value):
    return json.loads(value)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="mrz-gen", description='MRZ test data generator')
    parser.add_argument('fields', type=_json, help='fields as JSON')
    parser.add_argument('format', nargs="?", default='TD3', help='TD3 or TD1')
    args = parser.parse_args(argv)

    result = build_mrz(args.fields, _text(args.format))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
