"""Tests for the CLI entry point."""
from __future__ import annotations

import re

import pytest

from passphrase.cli import main


def _run(capsys, argv):
    rc = main(argv)
    out = capsys.readouterr()
    return rc, out.out, out.err


def test_default_prints_one_passphrase(capsys):
    rc, out, err = _run(capsys, [])
    assert rc == 0
    lines = out.strip().splitlines()
    assert len(lines) == 1
    parts = lines[0].split("-")
    assert len(parts) == 6
    for p in parts:
        assert re.fullmatch(r"[a-z]{4}", p)
    assert "bits of entropy" in err


def test_count_multiple(capsys):
    rc, out, _ = _run(capsys, ["--count", "5"])
    assert rc == 0
    assert len(out.strip().splitlines()) == 5


def test_entropy_only(capsys):
    rc, out, _ = _run(capsys, ["--entropy", "--words", "6", "--syllables", "2"])
    assert rc == 0
    assert "bits of entropy" in out
    # No passphrase should be produced when --entropy is set
    numeric_lines = [l for l in out.splitlines() if l and "bits" not in l]
    assert numeric_lines == []


def test_bad_count(capsys):
    rc, _, err = _run(capsys, ["--count", "0"])
    assert rc == 2
    assert "count" in err


def test_bad_words(capsys):
    rc, _, err = _run(capsys, ["--words", "0"])
    assert rc == 2
    assert "words" in err


def test_wordlist_missing_file(capsys, tmp_path):
    rc, _, err = _run(capsys, ["--wordlist", str(tmp_path / "nope.txt")])
    assert rc == 2
    assert "wordlist" in err


def test_wordlist_used(capsys, tmp_path):
    p = tmp_path / "wl.txt"
    p.write_text("alpha\nbeta\ngamma\ndelta\n")
    rc, out, _ = _run(capsys, ["--wordlist", str(p), "--words", "3", "--sep", " "])
    assert rc == 0
    words = out.strip().split(" ")
    assert len(words) == 3
    for w in words:
        assert w in {"alpha", "beta", "gamma", "delta"}


def test_digits_appended(capsys):
    rc, out, _ = _run(capsys, ["--words", "2", "--digits", "3", "--sep", "."])
    assert rc == 0
    tail = out.strip().split(".")[-1]
    assert tail.isdigit() and len(tail) == 3


def test_capitalize_flag(capsys):
    rc, out, _ = _run(capsys, ["--capitalize", "--words", "3"])
    assert rc == 0
    for p in out.strip().split("-"):
        assert p[0].isupper()
