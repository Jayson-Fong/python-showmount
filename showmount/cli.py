import argparse
import sys
from typing import List, Tuple

from .nfs import get_exports


def _display_exports(exports: List[Tuple[str, List[str]]], host: str) -> None:
    print(f"Exports list on {host}:", file=sys.stderr)
    for path, clients in exports:
        clients_str = ",".join(clients) if clients else "(everyone)"
        print(f"{path}\t{clients_str}")


def _parser():
    parser: argparse.ArgumentParser = argparse.ArgumentParser()

    group = parser.add_mutually_exclusive_group(required=True)

    # fmt: off
    group.add_argument(
        "-e", "--exports",
        action="store_true",
        help="List exported NFS shares"
    )
    # fmt: on

    parser.add_argument("host", help="Hostname or IP address of the NFS server")

    return parser


def main() -> None:
    parser: argparse.ArgumentParser = _parser()
    args = parser.parse_args()

    if args.exports:
        exports = get_exports(0x0, 3, args.host)
        _display_exports(exports, args.host)
