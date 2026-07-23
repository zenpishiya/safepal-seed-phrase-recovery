# Quickstart

1. Obtain a 2048-word BIP39 wordlist and store it locally.
2. Run `safepal-seed-phrase --wordlist words.txt validate <words>` to check a phrase.
3. Run `safepal-seed-phrase --wordlist words.txt repair <words>` to fix the checksum word.
4. Run `safepal-seed-phrase --wordlist words.txt search --missing 6 <words with ?>` to fill a blank.
