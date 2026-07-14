"""passphrase: memorable, high-entropy passphrase generator (stdlib only).

Default mode builds pronounceable CV-syllable pseudo-words from a fixed
consonant and vowel alphabet, so entropy is exactly computable and no
external wordlist is needed. A custom wordlist file may also be supplied.

All randomness comes from `secrets` (CSPRNG).
"""
from .core import (
    CONSONANTS,
    VOWELS,
    Config,
    entropy_bits,
    generate,
    load_wordlist,
    make_syllable,
    make_word,
)

__version__ = "0.1.0"
__all__ = [
    "CONSONANTS",
    "VOWELS",
    "Config",
    "entropy_bits",
    "generate",
    "load_wordlist",
    "make_syllable",
    "make_word",
    "__version__",
]
