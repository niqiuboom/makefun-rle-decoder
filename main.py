from sys import stdin, stdout

s = stdin.buffer.readline().strip()
out = stdout.buffer

if len(s) > 96:
    # Many runs: keep the per-run work in C. One translate deletes the
    # digits (leaving the letters), another turns letters into spaces so
    # split() yields the counts; map() then multiplies each letter by its
    # count without a Python-level loop. join() copies the output once.
    single = [b""] * 97 + [bytes([i]) for i in range(97, 123)]
    letters = s.translate(None, b"0123456789")
    counts = s.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)
    ).split()
    out.write(
        b"".join(
            map(bytes.__mul__, map(single.__getitem__, letters), map(int, counts))
        )
    )
else:
    # Few runs: a plain scan avoids building translation tables. A single
    # part (e.g. one huge count) is written directly, and a few huge parts
    # go through writelines(), so neither pays for a join() copy.
    parts = []
    total = 0
    i = 0
    n = len(s)
    while i < n:
        j = i + 1
        while j < n and 48 <= s[j] <= 57:
            j += 1
        c = int(s[i + 1:j])
        parts.append(s[i:i + 1] * c)
        total += c
        i = j
    if len(parts) == 1:
        out.write(parts[0])
    elif total > 1048576:
        out.writelines(parts)
    else:
        out.write(b"".join(parts))
