"""Tests for passphrase.core."""
from __future__ import annotations

import math
import re
from pathlib import Path

import pytest

from passphrase import (
    CONSONANTS,
    VOWELS,
    Config,
    entropy_bits,
    generate,
    load_wordlist,
    make_syllable,
    make_word,
)


ALPHABET = set(CONSONANTS + VOWELS)


def test_alphabet_sanity():
    # Alphabets must be disjoint and non-empty; sizes drive entropy math.
    assert len(CONSONANTS) == 18
    assert len(VOWELS) == 5
    assert set(CONSONANTS).isdisjoint(set(VOWELS))
    for ch in CONSONANTS + VOWELS:
        assert ch.isalpha() and ch.islower()


def test_make_syllable_shape():
    for _ in range(200):
        s = make_syllable()
        assert len(s) == 2
        assert s[0] in CONSONANTS
        assert s[1] in VOWELS


def test_make_word_length_matches_syllables():
    for n in range(1, 6):
        w = make_word(n)
        assert len(w) == 2 * n
        assert set(w).issubset(ALPHABET)


def test_make_word_rejects_bad_syllables():
    with pytest.raises(ValueError):
        make_word(0)
    with pytest.raises(ValueError):
        make_word(-1)


def test_generate_default_shape():
    out = generate()
    parts = out.split("-")
    assert len(parts) == 6
    for p in parts:
        assert len(p) == 4  # 2 syllables x 2 chars
        assert set(p).issubset(ALPHABET)


def test_generate_custom_separator_and_count():
    out = generate(words=4, separator="_")
    parts = out.split("_")
    assert len(parts) == 4
    for p in parts:
        assert set(p).issubset(ALPHABET)


def test_generate_capitalize():
    out = generate(words=5, capitalize=True)
    for p in out.split("-"):
        assert p[0].isupper()
        assert p[1:].islower()


def test_generate_digits_are_digits():
    out = generate(words=3, digits=4, separator=".")
    parts = out.split(".")
    assert len(parts) == 4  # 3 words + digits trailer
    assert parts[-1].isdigit()
    assert len(parts[-1]) == 4


def test_generate_variety():
    # 500 default generations should yield many distinct outputs
    outs = {generate() for _ in range(500)}
    assert len(outs) > 400  # essentially all unique


def test_config_validation():
    for bad in (0, -1):
        with pytest.raises(ValueError):
            Config(words=bad)
        with pytest.raises(ValueError):
            Config(syllables=bad)
    with pytest.raises(ValueError):
        Config(digits=-1)
    with pytest.raises(ValueError):
        Config(wordlist=["only"])
    with pytest.raises(ValueError):
        Config(wordlist=["ok", ""])


def test_entropy_math_syllable_mode():
    per_syll = math.log2(18 * 5)  # ~6.4919
    cfg = Config(words=6, syllables=2)
    assert entropy_bits(cfg) == pytest.approx(6 * 2 * per_syll)
    cfg2 = Config(words=6, syllables=2, digits=4)
    assert entropy_bits(cfg2) == pytest.approx(6 * 2 * per_syll + 4 * math.log2(10))


def test_entropy_math_wordlist_mode():
    wl = [f"w{i}" for i in range(1024)]
    cfg = Config(words=5, wordlist=wl)
    assert entropy_bits(cfg) == pytest.approx(5 * 10.0)  # log2(1024)=10


def test_entropy_ignores_separator_and_capitalization():
    a = entropy_bits(Config(words=6, syllables=2, separator="-"))
    b = entropy_bits(Config(words=6, syllables=2, separator="__"))
    c = entropy_bits(Config(words=6, syllables=2, capitalize=True))
    assert a == b == c


def test_wordlist_generation(tmp_path):
    wl = ["alpha", "beta", "gamma", "delta"]
    out = generate(words=4, wordlist=wl, separator=" ")
    parts = out.split(" ")
    assert len(parts) == 4
    for p in parts:
        assert p in wl


def test_load_wordlist_plain(tmp_path):
    p = tmp_path / "wl.txt"
    p.write_text("# comment\nalpha\nbeta\n\ngamma\n")
    got = load_wordlist(p)
    assert got == ["alpha", "beta", "gamma"]


def test_load_wordlist_diceware_format(tmp_path):
    p = tmp_path / "dw.txt"
    p.write_text("11111 abandon\n11112 ability\n11113 able\n")
    got = load_wordlist(p)
    assert got == ["abandon", "ability", "able"]


def test_load_wordlist_deduplicates(tmp_path):
    p = tmp_path / "dup.txt"
    p.write_text("alpha\nalpha\nbeta\n")
    assert load_wordlist(p) == ["alpha", "beta"]


def test_load_wordlist_too_small(tmp_path):
    p = tmp_path / "tiny.txt"
    p.write_text("only\n")
    with pytest.raises(ValueError):
        load_wordlist(p)


def test_generate_matches_pattern():
    out = generate(words=5, syllables=3, separator="-", capitalize=True, digits=2)
    # 5 capitalized 6-char words joined by '-', then '-' + 2 digits
    m = re.fullmatch(r"([A-Z][a-z]{5}-){5}\d{2}", out)
    assert m is not None, out
