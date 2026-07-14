"""Command-line entry point.

Usage:
    passphrase                          # 6 syllable-words, `-` sep
    passphrase --words 8 --sep _
    passphrase --syllables 3 --capitalize --digits 2
    passphrase --count 5
    passphrase --wordlist /usr/share/dict/words
    passphrase --entropy                # just print entropy of chosen config
"""
from __future__ import annotations

import argparse
import sys
from typing import List, Optional, Sequence

from . import __version__
from .core import Config, entropy_bits, generate, load_wordlist


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="passphrase",
        description="Generate memorable passphrases with a computable entropy readout.",
    )
    p.add_argument("-w", "--words", type=int, default=6, help="words per passphrase (default 6)")
    p.add_argument("-s", "--syllables", type=int, default=2, help="syllables per word (default 2, ignored with --wordlist)")
    p.add_argument("--sep", "--separator", dest="separator", default="-", help="separator between words (default '-')")
    p.add_argument("-c", "--capitalize", action="store_true", help="capitalize first letter of each word")
    p.add_argument("-d", "--digits", type=int, default=0, help="append N random decimal digits")
    p.add_argument("-n", "--count", type=int, default=1, help="how many passphrases to print (default 1)")
    p.add_argument("--wordlist", help="path to a wordlist file (one word per line; diceware format ok)")
    p.add_argument("--entropy", action="store_true", help="print entropy of the chosen config and exit")
    p.add_argument("--version", action="version", version="%(prog)s " + __version__)
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.count < 1:
        print("error: --count must be >= 1", file=sys.stderr)
        return 2
    wl: Optional[List[str]] = None
    if args.wordlist:
        try:
            wl = load_wordlist(args.wordlist)
        except (FileNotFoundError, ValueError, OSError) as e:
            print(f"error: could not load wordlist: {e}", file=sys.stderr)
            return 2
    try:
        cfg = Config(
            words=args.words,
            syllables=args.syllables,
            separator=args.separator,
            capitalize=args.capitalize,
            digits=args.digits,
            wordlist=wl,
        )
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if args.entropy:
        bits = entropy_bits(cfg)
        print(f"{bits:.2f} bits of entropy per passphrase")
        return 0
    for _ in range(args.count):
        print(
            generate(
                words=cfg.words,
                syllables=cfg.syllables,
                separator=cfg.separator,
                capitalize=cfg.capitalize,
                digits=cfg.digits,
                wordlist=cfg.wordlist,
            )
        )
    bits = entropy_bits(cfg)
    print(f"# {bits:.2f} bits of entropy per passphrase", file=sys.stderr)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
