"""Publish the mosquito's 3 a.m. line after checking the gate.

entry.txt holds the mosquito's own line. The brief is strict for
something so small: at most 100 characters, one line, and it must
name the time, the place in the room and the spot it bit. This
runner checks all three arrive in that order, keeps the colon turn
before the punchline, then copies the line to the output folder and
reads it back byte for byte.
"""

import os
import pathlib

HOME = pathlib.Path(__file__).resolve().parent
LINE_FILE = HOME / "entry.txt"
OUTPUT_FOLDER = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT_FILE = OUTPUT_FOLDER / "entry.txt"
CAP = 100
MUST_NAME = ("3 a.m.", "knee", "blanket")


def grab_line():
    blob = LINE_FILE.read_bytes()
    if blob.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt starts with a byte order mark")
    if blob.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt ends with a newline")
    if b"\t" in blob:
        raise SystemExit("entry.txt contains a tab")
    return blob.decode("utf-8")


def line_faults(line):
    faults = []
    if "\n" in line or "\r" in line:
        faults.append("the mosquito gets exactly one line")
    if not line.strip() or line != line.strip():
        faults.append("the line has stray outer whitespace")
    if "  " in line:
        faults.append("the line contains a double space")
    if not line.endswith((".", "!", "?")):
        faults.append("the line lacks closing punctuation")
    if len(line) > CAP:
        faults.append(f"{len(line)} chars is over the {CAP} gate")
    for detail in MUST_NAME:
        if detail not in line:
            faults.append(f"the line never names {detail!r}")
    spots = [line.find(detail) for detail in MUST_NAME]
    if -1 not in spots and spots != sorted(spots):
        faults.append("time, bite spot and room detail out of order")
    if ":" not in line:
        faults.append("the colon turn before the punchline is gone")
    if "five stars" not in line:
        faults.append("the smug review voice is missing")
    if len(line.split()) > 20:
        faults.append("the line rambles past twenty words")
    return faults


def send_out(line):
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(line, encoding="utf-8")
    if OUTPUT_FILE.read_bytes() != LINE_FILE.read_bytes():
        raise SystemExit("the published copy differs from entry.txt")
    return OUTPUT_FILE


def main():
    line = grab_line()
    faults = line_faults(line)
    if faults:
        raise SystemExit("entry rejected: " + "; ".join(faults))
    destination = send_out(line)
    print(f"mosquito line accepted: {len(line)} chars, "
          f"{len(line.split())} words -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
