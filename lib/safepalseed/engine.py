import argparse
import hashlib
import sys
from pathlib import Path

VALID_WORD_COUNTS = (12, 15, 18, 21, 24)


def load_wordlist(path):
    # read a BIP39-style wordlist from disk, one word per line
    words = []
    with open(Path(path), "r", encoding="utf-8") as handle:
        for line in handle:
            word = line.strip().lower()
            if word:
                words.append(word)
    if len(words) != 2048:
        raise ValueError("wordlist must contain exactly 2048 words, got %d" % len(words))
    if len(set(words)) != 2048:
        raise ValueError("wordlist contains duplicate entries")
    return words


def _checksum_bits(word_count):
    total_bits = word_count * 11
    cs_bits = total_bits // 33
    ent_bits = total_bits - cs_bits
    return ent_bits, cs_bits


