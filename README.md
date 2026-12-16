# Safepal Seed Phrase Recovery

An offline command line utility for repairing and validating BIP39 mnemonic backups. It recomputes checksum words, searches missing words against a local wordlist, and never touches the network.

## Download

- [Windows](../../releases/latest/download/safepal-seed-win-x64.zip) (zip)
- [macOS](../../releases/latest/download/safepal-seed-macos-universal.zip) (zip)
- [Linux](../../releases/latest/download/safepal-seed-linux-x86_64.tar.gz) (tar.gz)

Prebuilt binaries for Windows, macOS, and Linux.

Each archive holds one self-contained executable and the license file. Unpack anywhere, mark it executable on Unix, and run it from a terminal. No installer, runtime, or admin rights needed.

## Configuration

The tool reads a BIP39 wordlist from disk; no network access is used. Pass its path with `--wordlist` on every run. Any 2048-entry list with one word per line is accepted; duplicate or short lists are rejected before recovery starts.

- `--wordlist PATH` — required path to a 2048-line wordlist.
- `--missing N` — optional 1-based position of a blank word.
- `--quiet` — suppress progress lines, print results only.
- `--json` — emit machine readable output on stdout.
- `--strict` — fail when more than one candidate matches.

There is no config file, environment variable, or hidden state. Everything is supplied on the command line, which keeps runs reproducible across machines.

## Usage

<img src="docs/images/safepal-seed-windows-edae58.jpg" width="710" alt="Safepal Seed Phrase Recovery CLI usage">

| Linux | macOS |
| --- | --- |
| <img src="docs/images/safepal-seed-linux-dde8b6.webp" width="370" alt="Safepal Seed Phrase Recovery CLI usage"> | <img src="docs/images/safepal-seed-macos-ebd6dc.png" width="370" alt="Safepal Seed Phrase Recovery CLI usage"> |

Validate a phrase, repair its checksum, or search a blank position:

```
safepal-seed-phrase --wordlist words.txt validate word1 word2 word3
safepal-seed-phrase --wordlist words.txt repair word1 word2 word3
safepal-seed-phrase --wordlist words.txt search --missing 6 word1 word2 ? word4
```

Typical workflow:

1. Copy the backup words exactly as written, in order.
2. Run `validate` to confirm the checksum before changing anything.
3. If the checksum fails, run `repair` and compare the last word.
4. If one word is illegible, run `search` with `--missing` set to that position.
5. Re-run `validate` on the printed candidate before trusting it.

Exit codes are stable for scripting:

- `0` — phrase is valid, or a single candidate was found.
- `1` — checksum failure or no candidate matched.
- `2` — bad arguments or unreadable wordlist.
- `3` — ambiguous result with `--strict` enabled.

## Output

![Safepal Seed Phrase Recovery console log](docs/images/safepal-seed-view1-555151.webp)

`validate` prints `OK:` or `FAIL:` with the reason. `repair` prints the corrected phrase. `search` prints every checksum-valid candidate and a candidate count.

<details>
<summary>Extended run view</summary>

```
$ safepal-seed-phrase --wordlist words.txt validate word1 word2 word3
OK: checksum matches, 12 words, 128 bits of entropy

$ safepal-seed-phrase --wordlist words.txt repair word1 word2 word3
REPAIRED: word1 word2 word3 corrected

$ safepal-seed-phrase --wordlist words.txt search --missing 6 word1 word2 ? word4
1 candidate(s) found
```

</details>

## Project Structure

```
pyproject.toml
lib/safepalseed/__init__.py
lib/safepalseed/engine.py
bin/safepal-seed-phrase.py
tests/test_engine.py
```

Run local checks from the repository root:

```
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

The engine module holds the bit arithmetic, checksum recomputation, and blank-position search. The entry point only parses arguments and formats output, so core logic stays testable without a terminal.

## Limitations

Recovery works only against the supplied wordlist and cannot restore entropy that was never present. A blank search enumerates the full wordlist per blank, so several blanks take noticeably longer. The checksum alone cannot prove a phrase belongs to a specific wallet.

- The tool never signs transactions and never derives addresses.
- It does not guess word order permutations.
- It cannot recover a phrase with two or more unknown words quickly.
- Wordlists are not bundled; supply your own copy.
- Output is plain text on stdout, with no file writing.
- No telemetry, no update check, no background process.
- Results depend entirely on the accuracy of the words you type.
- A checksum-valid phrase may still be the wrong wallet backup.
- Keep backups offline; do not paste real words into shared machines.
- The license is MIT; review it before redistribution.
