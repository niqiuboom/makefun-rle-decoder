import sys

# _LETTERS[c] is the one-byte bytes for chr(c); indexed directly by the
# letter's byte value so the hot loop needs no c - 97 subtraction.
_LETTERS = tuple(bytes((c,)) if c >= 97 else b"" for c in range(128))


def _manual(data):
    # Sentinel newline: guarantees data[j] always exists, so the loop
    # needs no bounds checks, and terminates the loop via c < 97.
    data += b"\n"
    parts = []
    append = parts.append
    letters = _LETTERS
    i = 0
    while True:
        c = data[i]
        if c < 97:  # newline sentinel (input is one line of [a-z] runs)
            break
        d = data[i + 1] - 48
        j = i + 2
        e = data[j]
        if 48 <= e <= 57:  # count has at least two digits
            count = d * 10 + e - 48
            j += 1
            e = data[j]
            while 48 <= e <= 57:
                count = count * 10 + e - 48
                j += 1
                e = data[j]
            append(letters[c] * count)
            i = j
        else:  # single-digit count: the common case, no int() call
            append(letters[c] * d)
            i = j
    return parts


def _regex(data):
    # Only used for very large inputs dominated by long counts, where
    # C-level findall + int() beats the Python digit loop by enough to
    # repay the ~5 ms cost of importing re (measured; see README).
    from re import findall

    get = {str(i).encode(): i for i in range(100)}.get
    return [c * (get(n) or int(n)) for c, n in findall(rb"([a-z])(\d+)", data)]


def main():
    data = sys.stdin.buffer.read()
    if len(data) > 1048576:
        sample = data[:8192]
        letters = len(sample.translate(None, b"0123456789\n"))
        # Average digits per run >= 2.5  <=>  2 * digits >= 5 * letters.
        if letters and 2 * (len(sample) - letters) >= 5 * letters:
            parts = _regex(data)
        else:
            parts = _manual(data)
    else:
        parts = _manual(data)
    out = sys.stdout.buffer
    if len(parts) <= 1024:
        # Few (possibly huge) parts: avoid copying the whole output
        # through a join; the buffered writer streams each part.
        out.writelines(parts)
    else:
        # Many small parts: one join + one write is far faster than
        # per-part writes (measured ~2 ms vs ~27 ms for 200k parts).
        out.write(b"".join(parts))


if __name__ == "__main__":
    main()
