# passphrase

Memorable, high-entropy passphrase generator. Stdlib only. CSPRNG-backed. No wordlist file required.

The default mode builds pronounceable pseudo-words from a fixed consonant + vowel alphabet, so entropy is exactly computable and reproducible — no ambient wordlist size to argue about. A custom wordlist file (plain or diceware format) is also supported.

## Install

```bash
pip install .
```

Requires Python 3.9+. Zero runtime dependencies.

## CLI

```bash
$ passphrase
mici-muri-fege-pawo-beta-yine
# 77.90 bits of entropy per passphrase

$ passphrase --count 3
tawu-mesi-gogi-puha-sisu-gami
leci-fevi-meyu-doto-padu-gomu
mici-muri-fege-pawo-beta-yine
# 77.90 bits of entropy per passphrase

$ passphrase --words 5 --syllables 3 --capitalize --digits 2 --sep .
Pupuna.Janeva.Gigena.Pimajo.Hapapi.13
# 104.02 bits of entropy per passphrase

$ passphrase --entropy --words 6 --syllables 3
# 116.85 bits of entropy per passphrase
```

Flags:

| flag | default | meaning |
|------|---------|---------|
| `-w, --words N` | 6 | words per passphrase |
| `-s, --syllables N` | 2 | syllables per word (ignored with `--wordlist`) |
| `--sep S` | `-` | separator between words |
| `-c, --capitalize` | off | capitalize first letter of each word |
| `-d, --digits N` | 0 | append N random decimal digits |
| `-n, --count N` | 1 | how many passphrases to print |
| `--wordlist FILE` | — | use a wordlist file; supports diceware `11111 word` lines |
| `--entropy` | off | print entropy of the chosen config and exit |

Entropy is written to stderr after the passphrases (or to stdout with `--entropy`).

## Library

```python
from passphrase import generate, entropy_bits, Config

generate()                                # 6 words, 2 syllables each
generate(words=8, syllables=3, digits=4)
generate(wordlist=["alpha","beta","gamma","delta"], words=5, separator=" ")

entropy_bits(Config(words=6, syllables=2))            # 77.90
entropy_bits(Config(words=5, wordlist=["a","b","c","d"]))  # 10.0
```

## Entropy math

- Alphabet: 18 pronounceable consonants × 5 vowels = 90 CV syllables (~6.49 bits per syllable).
- A word of N syllables therefore contributes `N * log2(90)` bits.
- A passphrase of W words contributes `W * N * log2(90)` bits.
- Each appended digit adds `log2(10)` ≈ 3.32 bits.
- Separator choice and capitalization contribute **zero** entropy (deterministic transforms). This tool is honest about that.
- Wordlist mode uses `log2(len(wordlist))` bits per word.

## Security notes

- All randomness comes from `secrets` (system CSPRNG). `random` is never used for passphrase material.
- Entropy is reported per passphrase, not per session; generating N passphrases and picking a favourite reduces effective entropy.
- Pronounceability trades a small amount of raw entropy for memorability; if that matters more than memorability, use `--wordlist` with a large diceware list.

## Tests

```bash
python3 -m pytest -q
```

## Built by

Sentinel Dev Network. This is an AI-authored, human-shipped micro-tool: designed, coded, red-teamed, and tested by an autonomous Claude agent, then gated on green tests before release. MIT-licensed. Report issues on the repo.
