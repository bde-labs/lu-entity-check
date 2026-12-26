import os
import sys

WEIGHTS = (5, 4, 3, 2, 7, 6, 5, 4, 3, 2)


def judge(raw: bytes) -> tuple:
    if len(raw) == 65:
        return 1, b"error too-large\n"
    if raw.endswith(b"\n"):
        raw = raw[:-1]
    if any(byte < 48 or byte > 57 for byte in raw):
        return 1, b"error bad-char\n"
    if len(raw) != 11:
        return 1, b"error bad-length\n"
    remainder = sum((byte - 48) * weight for byte, weight in zip(raw, WEIGHTS)) % 11
    digit = raw[10] - 48
    if remainder == 1 or digit != (0 if remainder == 0 else 11 - remainder):
        return 1, b"error bad-check\n"
    return 0, b"lu-entity-check " + raw + b"\n"


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1 or (argv[0].startswith("-") and argv[0] not in ("-", "-h", "--help")):
        sys.stderr.write("usage: lu-entity-check <file>\n")
        return 2
    if argv[0] in ("-h", "--help"):
        sys.stdout.write("lu-entity-check <file>\nCheck one saved Luxembourg entity identifier.\n")
        return 0
    try:
        fd = os.open(argv[0], os.O_RDONLY)
        try:
            raw = os.read(fd, 65)
        finally:
            os.close(fd)
    except OSError:
        code, output = 1, b"error unreadable\n"
    else:
        code, output = judge(raw)
    sys.stdout.buffer.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
