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


def entropy_to_mnemonic(entropy_bytes, wordlist):
    # map raw entropy to a checksum-valid mnemonic using the supplied wordlist
    ent_bits = len(entropy_bytes) * 8
    word_count = (ent_bits + ent_bits // 32) // 11
    if word_count not in VALID_WORD_COUNTS:
        raise ValueError("unsupported entropy length: %d bytes" % len(entropy_bytes))
    cs_bits = word_count * 11 - ent_bits
    digest = hashlib.sha256(entropy_bytes).digest()
    cs_val = digest[0] >> (8 - cs_bits)
    combined = (int.from_bytes(entropy_bytes, "big") << cs_bits) | cs_val
    indices = []
    for shift in range(word_count - 1, -1, -1):
        indices.append((combined >> (shift * 11)) & 0x7FF)
    return [wordlist[i] for i in indices]


def repair_checksum(words, wordlist):
    # recompute the trailing checksum word while keeping entropy intact
    indices = [wordlist.index(w) for w in words]
    combined = 0
    for idx in indices:
        combined = (combined << 11) | idx
    ent_bits, cs_bits = _checksum_bits(len(words))
    entropy_int = combined >> cs_bits
    entropy_bytes = entropy_int.to_bytes(ent_bits // 8, "big")
    expected_cs = hashlib.sha256(entropy_bytes).digest()[0] >> (8 - cs_bits)
    new_combined = (entropy_int << cs_bits) | expected_cs
    fixed_index = new_combined & 0x7FF
    repaired = list(words[:-1]) + [wordlist[fixed_index]]
    return repaired


class RecoveryEngine:
    def __init__(self, wordlist):
        self.wordlist = list(wordlist)
        self.index_of = {w: i for i, w in enumerate(self.wordlist)}

    def validate(self, words):
        if len(words) not in VALID_WORD_COUNTS:
            return False, "word count %d is not a valid BIP39 length" % len(words)
        for position, word in enumerate(words):
            if word not in self.index_of:
                return False, "word %d (%s) is not in the wordlist" % (position + 1, word)
        indices = [self.index_of[w] for w in words]
        combined = 0
        for idx in indices:
            combined = (combined << 11) | idx
        ent_bits, cs_bits = _checksum_bits(len(words))
        entropy_int = combined >> cs_bits
        checksum_val = combined & ((1 << cs_bits) - 1)
        entropy_bytes = entropy_int.to_bytes(ent_bits // 8, "big")
        expected_cs = hashlib.sha256(entropy_bytes).digest()[0] >> (8 - cs_bits)
        if checksum_val != expected_cs:
            return False, "checksum mismatch (found %d, expected %d)" % (checksum_val, expected_cs)
        return True, "valid mnemonic"

    def repair(self, words):
        for position, word in enumerate(words):
            if word not in self.index_of:
                raise ValueError("word %d (%s) is not in the wordlist" % (position + 1, word))
        return repair_checksum(words, self.wordlist)

    def search_missing(self, words, missing_positions):
        # brute force every wordlist entry for each blank position, keep checksum-valid hits
        if not missing_positions:
            return []
        positions = sorted(set(missing_positions))
        if positions[0] < 0 or positions[-1] >= len(words):
            raise ValueError("missing position out of range")
        candidates = []
        template = list(words)
        self._fill(template, positions, 0, candidates)
        return candidates

    def _fill(self, template, positions, depth, candidates):
        if depth == len(positions):
            ok, _ = self.validate(template)
            if ok:
                candidates.append(list(template))
            return
        slot = positions[depth]
        for word in self.wordlist:
            template[slot] = word
            self._fill(template, positions, depth + 1, candidates)


def _build_parser():
    parser = argparse.ArgumentParser(prog="safepal-seed-phrase")
    parser.add_argument("--wordlist", required=True, help="path to a 2048-word BIP39 wordlist file")
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    for name in ("validate", "repair"):
        child = sub.add_parser(name)
        child.add_argument("words", nargs="+", help="space separated mnemonic words")
    search = sub.add_parser("search")
    search.add_argument("--missing", required=True, help="comma separated 1-based positions")
    search.add_argument("words", nargs="+", help="space separated mnemonic words, use ? for blanks")
    return parser


def main(argv=None):
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        wordlist = load_wordlist(args.wordlist)
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    engine = RecoveryEngine(wordlist)
    words = [w.strip().lower() for w in args.words]
    if args.command == "validate":
        ok, message = engine.validate(words)
        print(("OK: " if ok else "FAIL: ") + message)
        return 0 if ok else 1
    if args.command == "repair":
        try:
            repaired = engine.repair(words)
        except ValueError as exc:
            print("error: %s" % exc, file=sys.stderr)
            return 2
        print(" ".join(repaired))
        return 0
    positions = []
    for part in args.missing.split(","):
        part = part.strip()
        if part:
            positions.append(int(part) - 1)
    try:
        candidates = engine.search_missing(words, positions)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    for candidate in candidates:
        print(" ".join(candidate))
    print("candidates: %d" % len(candidates))
    return 0 if candidates else 1


if __name__ == "__main__":
    sys.exit(main())
