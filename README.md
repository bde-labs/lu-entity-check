A saved Luxembourg entity identifier is eleven digits. The eleventh digit is 0 when the remainder is 0, and it is 11 minus the remainder when that remainder is 2 through 10.

[![Checks](https://github.com/bde-labs/lu-entity-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/lu-entity-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
uvx --from git+https://github.com/bde-labs/lu-entity-check lu-entity-check samples/clean.txt
pipx install git+https://github.com/bde-labs/lu-entity-check
python3 -B -m lu_entity_check samples/clean.txt
```

```text
lu-entity-check 00000000019
```

The failing sample prints:

```text
error bad-check
```

## What it checks

The file holds one number. One trailing line feed is optional. The number is eleven ASCII digits. The first ten digits use weights 5, 4, 3, 2, 7, 6, 5, 4, 3, and 2 from the left. Divide the sum by 11. Remainder 0 requires check digit 0. Remainder 1 is not allocated, so every eleventh digit fails. Remainder 2 through 10 requires 11 minus the remainder. A space, a dot, a letter, or an LU prefix is rejected and is not removed. The tool does not look up a register.

The number 00000000019 has products 0, 0, 0, 0, 0, 0, 0, 0, 0, and 2. The sum is 2. 2 divided by 11 leaves remainder 2, and 11 minus 2 is 9.

The published sheet is https://www.oecd.org/tax/automatic-exchange/crs-implementation-and-assistance/tax-identification-numbers/Luxembourg-TIN.pdf section II. It prints no example number.

## Scope and non-goals

The tool reads one saved file. It does not accept a 13-digit natural-person number, strip punctuation, or treat remainder 1 as digit 0 or digit 10. It does not multiply from the right. It does not copy an address list.

## Contributing

Issues, fixtures, and pull requests are welcome. From this directory, run `bash check`. The tests use the Python standard library and need no network.
