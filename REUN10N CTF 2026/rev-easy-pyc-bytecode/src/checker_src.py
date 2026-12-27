# source of the checker; shipped as bytecode only
import sys

ENC_KEY = b"\x45\x1b\x5f\x18\x49\x1b\x1b\x40\x74\x4a\x48\x48\x18\x58\x58"
FLAG_ENC = b"\x59\x4e\x48\x5f\x4d\x19\x1d\x50\x5b\x52\x48\x74\x4d\x1a\x47\x18\x58\x74\x1f\x59\x18\x74\x41\x5e\x58\x5f\x74\x4f\x1f\x5f\x1f\x56"


def decode(data, key):
    return "".join(chr(x ^ key) for x in data)


def main():
    sys.stdout.write("licence key: ")
    sys.stdout.flush()
    given = sys.stdin.readline().rstrip("\n")
    if given == decode(ENC_KEY, 43):
        print("valid. flag: " + decode(FLAG_ENC, 43))
        return 0
    print("invalid licence key")
    return 1


if __name__ == "__main__":
    sys.exit(main())
