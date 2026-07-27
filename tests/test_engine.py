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
