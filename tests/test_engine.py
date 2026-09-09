import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "lib"
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

from safepalseed.engine import (
    RecoveryEngine,
    entropy_to_mnemonic,
    repair_checksum,
)


def sample_wordlist():
    # deterministic 2048-entry wordlist: 64 roots x 32 tails
    roots = ["ba", "be", "bi", "bo", "bu", "ca", "ce", "ci", "co", "cu",
             "da", "de", "di", "do", "du", "fa", "fe", "fi", "fo", "fu",
             "ga", "ge", "gi", "go", "gu", "ha", "he", "hi", "ho", "hu",
             "ja", "je", "ji", "jo", "ju", "ka", "ke", "ki", "ko", "ku",
             "la", "le", "li", "lo", "lu", "ma", "me", "mi", "mo", "mu",
             "na", "ne", "ni", "no", "nu", "pa", "pe", "pi", "po", "pu",
             "ra", "re", "ri", "ro"]
    tails = ["na", "ne", "ni", "no", "nu", "ra", "re", "ri", "ro", "ru",
             "sa", "se", "si", "so", "su", "ta", "te", "ti", "to", "tu",
             "va", "ve", "vi", "vo", "vu", "wa", "we", "wi", "wo", "wu",
             "ya", "ye"]
    words = []
    for i in range(2048):
        words.append(roots[i // 32] + tails[i % 32])
    return words


class RecoveryEngineTest(unittest.TestCase):
    def setUp(self):
        self.wordlist = sample_wordlist()
        self.engine = RecoveryEngine(self.wordlist)

    def test_entropy_roundtrip_is_valid(self):
        phrase = entropy_to_mnemonic(bytes(range(16)), self.wordlist)
        self.assertEqual(len(phrase), 12)
        ok, message = self.engine.validate(phrase)
        self.assertTrue(ok, message)

    def test_repair_checksum_restores_valid_phrase(self):
        phrase = entropy_to_mnemonic(bytes(range(16)), self.wordlist)
        broken = list(phrase)
        broken[-1] = self.wordlist[(self.wordlist.index(broken[-1]) + 1) % 2048]
        ok, _ = self.engine.validate(broken)
        self.assertFalse(ok)
        repaired = repair_checksum(broken, self.wordlist)
        ok_after, message = self.engine.validate(repaired)
        self.assertTrue(ok_after, message)
        self.assertEqual(repaired[:-1], phrase[:-1])

    def test_missing_word_search_finds_original(self):
        phrase = entropy_to_mnemonic(bytes(range(16)), self.wordlist)
        blanked = list(phrase)
        blanked[5] = "?"
        candidates = self.engine.search_missing(blanked, [5])
        self.assertIn(phrase, candidates)
        self.assertGreaterEqual(len(candidates), 1)
        for candidate in candidates:
            ok, message = self.engine.validate(candidate)
            self.assertTrue(ok, message)


if __name__ == "__main__":
    unittest.main()
