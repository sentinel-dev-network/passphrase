"""Core generator + entropy math.

Design:
* Default mode uses syllables of consonant+vowel (CV).
* 18 pronounceable consonants x 5 vowels = 90 distinct syllables.
* A word is N syllables (default 2). Entropy per word = N * log2(90).
* Extra tokens (digits, separator choice from a fixed set of one) add
  only if their alphabet is >1, so entropy accounting stays honest.
"""
from __future__ import annotations

import math
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

# Pronounceable subset: excludes q (needs u), x (rare), z (rare).
CONSONANTS: str = "bcdfghjklmnprstvwy"  # 18 chars
VOWELS: str = "aeiou"  # 5 chars
DIGITS: str = "0123456789"

# Pre-computed sizes for entropy math.
_N_CONS = len(CONSONANTS)  # 18
_N_VOW = len(VOWELS)  # 5
_SYLLABLES_PER_ALPHABET = _N_CONS * _N_VOW  # 90


@dataclass(frozen=True)
class Config:
    """Configuration for a single passphrase.

    Attributes
    ----------
    words: number of words in the passphrase (>=1).
    syllables: syllables per generated pseudo-word (>=1). Ignored if
        `wordlist` is supplied.
    separator: string between words. Fixed choice, contributes no entropy.
    capitalize: capitalize the first letter of each word.
    digits: number of random decimal digits appended to the end.
    wordlist: optional list of candidate words. When set, `syllables` is
        ignored and entropy is computed from `len(wordlist)`.
    """

    words: int = 6
    syllables: int = 2
    separator: str = "-"
    capitalize: bool = False
    digits: int = 0
    wordlist: Optional[Sequence[str]] = None

    def __post_init__(self) -> None:
        if self.words < 1:
            raise ValueError("words must be >= 1")
        if self.syllables < 1:
            raise ValueError("syllables must be >= 1")
        if self.digits < 0:
            raise ValueError("digits must be >= 0")
        if self.wordlist is not None:
            if len(self.wordlist) < 2:
                raise ValueError("wordlist must have at least 2 entries")
            for w in self.wordlist:
                if not isinstance(w, str) or not w:
                    raise ValueError("wordlist entries must be non-empty strings")


def make_syllable() -> str:
    """Return one pronounceable CV syllable using CSPRNG."""
    return secrets.choice(CONSONANTS) + secrets.choice(VOWELS)


def make_word(syllables: int = 2) -> str:
    """Return a pseudo-word of `syllables` CV syllables."""
    if syllables < 1:
        raise ValueError("syllables must be >= 1")
    return "".join(make_syllable() for _ in range(syllables))


def _pick_from_wordlist(wordlist: Sequence[str]) -> str:
    return secrets.choice(list(wordlist))


def entropy_bits(config: Config) -> float:
    """Return total entropy of a passphrase produced under `config`, in bits.

    Separator does not add entropy (fixed choice). Capitalization does not
    add entropy (deterministic transform). Digits add log2(10) bits each.
    """
    if config.wordlist is not None:
        per_word = math.log2(len(config.wordlist))
    else:
        per_word = config.syllables * math.log2(_SYLLABLES_PER_ALPHABET)
    total = config.words * per_word + config.digits * math.log2(10)
    return total


def generate(
    words: int = 6,
    syllables: int = 2,
    separator: str = "-",
    capitalize: bool = False,
    digits: int = 0,
    wordlist: Optional[Sequence[str]] = None,
) -> str:
    """Generate a single passphrase.

    Kwargs mirror `Config`. Returns the assembled string.
    """
    cfg = Config(
        words=words,
        syllables=syllables,
        separator=separator,
        capitalize=capitalize,
        digits=digits,
        wordlist=wordlist,
    )
    parts: List[str] = []
    for _ in range(cfg.words):
        if cfg.wordlist is not None:
            w = _pick_from_wordlist(cfg.wordlist)
        else:
            w = make_word(cfg.syllables)
        if cfg.capitalize:
            w = w[:1].upper() + w[1:]
        parts.append(w)
    out = cfg.separator.join(parts)
    if cfg.digits > 0:
        out += cfg.separator + "".join(secrets.choice(DIGITS) for _ in range(cfg.digits))
    return out


def load_wordlist(path: str | Path) -> List[str]:
    """Load a wordlist from a file: one word per line, `#` comments allowed.

    Diceware-format lines like `11111 abandon` are supported; the trailing
    token is taken as the word.
    """
    p = Path(path)
    words: List[str] = []
    seen: set[str] = set()
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        # Diceware format: <index> <word>
        parts = line.split()
        w = parts[-1]
        if not w or any(c.isspace() for c in w):
            continue
        if w in seen:
            continue
        seen.add(w)
        words.append(w)
    if len(words) < 2:
        raise ValueError(f"wordlist {p} has fewer than 2 usable entries")
    return words
