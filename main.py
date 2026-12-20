"""Fastest run-length encoder.

Reads the single input file in /input (one line of lowercase letters)
and writes its run-length encoding to the matching file in /output:
aaabbc -> a3b2c1, with a count on every run, including runs of one.

Three paths, chosen by cheap C-level probes before any Python loop:

* One run for the whole line: strip() of the first letter empties the
  line, so the answer is that letter plus the line length.
* No two neighbours equal (checked by searching for each doubled
  letter, all in C): every run has length 1, so the answer is the
  line interleaved with '1' bytes, built with two slice assignments.
* Anything else: a single byte loop that appends the letter and,
  for the common short runs, the count as one precomputed byte;
  longer counts come from a small table of encoded decimals.
"""

from os import getenv, listdir

PAIR = [bytes((c, 49)) for c in range(256)]  # letter + b'1'
# Only two-digit counts are tabled: building a bigger table at import
# costs more startup time than the rare longer count saves.
DIGITS = [str(i).encode() for i in range(100)]
DOUBLED = [bytes((c, c)) for c in range(97, 123)]


def encode(s):
    if not s.strip(s[:1]):
        return s[:1] + str(len(s)).encode()
    for pair in DOUBLED:
        if pair in s:
            break
    else:
        out = bytearray(2 * len(s))
        out[0::2] = s
        out[1::2] = b"1" * len(s)
        return bytes(out)
    out = bytearray()
    append = out.append
    prev = s[0]
    count = 1
    for c in s[1:]:
        if c == prev:
            count += 1
        else:
            if count == 1:
                out += PAIR[prev]
            elif count < 10:
                append(prev)
                append(48 + count)
            else:
                append(prev)
                out += DIGITS[count] if count < 100 else str(count).encode()
            prev = c
            count = 1
    if count == 1:
        out += PAIR[prev]
    elif count < 10:
        append(prev)
        append(48 + count)
    else:
        append(prev)
        out += DIGITS[count] if count < 100 else str(count).encode()
    return bytes(out)


def main():
    in_dir = getenv("MAKEFUN_INPUT_DIR", "/input")
    out_dir = getenv("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        line = f.read().strip()
    with open(out_dir + "/" + name[:-2] + "out", "wb") as f:
        f.write(encode(line) + b"\n")


if __name__ == "__main__":
    main()
