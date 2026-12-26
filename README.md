# makefun-rle-decoder

![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)
![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/niqiuboom/makefun-rle-decoder/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/niqiuboom/makefun-rle-decoder/reward.svg)

Fastest run-length decoder in Python 3.13, built for the
[make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8).
Standard library only, fully offline.

## Usage

```sh
$ echo a3b2c1 | python3 main.py
aaabbc
$ echo z10a1 | python3 main.py
zzzzzzzzzza
```

Input is one line from stdin: lowercase letters each followed by a
positive integer count (multi-digit counts allowed). The decoded
string is written to stdout. Empty input produces empty output.

## Algorithm

Everything is done on `bytes` (`sys.stdin.buffer` / `sys.stdout.buffer`),
so there is no decode/encode step at all. Two decoders are implemented
and the program picks between them based on measured crossovers:

- **Manual byte loop (default).** A sentinel newline is appended to the
  input so the loop needs no bounds checks and terminates on `c < 97`.
  Single-digit counts (the common case) take a fast path with no
  `int()` call; two-digit counts are unrolled; longer counts fall back
  to a digit-accumulation loop. A prebuilt 128-entry tuple maps a
  letter's byte value directly to its one-byte `bytes`, avoiding
  per-run subtraction and slicing. Crucially, this path never imports
  `re`, which alone costs ~5 ms of process startup (measured:
  bare Python 27.7 ms vs `import re` 32.6 ms per run on a tiny input).
- **Regex path (very large, long-count inputs only).** When the input
  exceeds 1 MiB and an 8 KiB sample shows an average of at least 2.5
  digits per run, C-level `re.findall(rb"([a-z])(\d+)")` plus a
  0–99 count lookup table (falling back to `int()`) wins by enough to
  repay the `re` import.

Output is also adaptive: with at most 1024 parts (few, possibly huge
runs) the parts are streamed with `writelines`, avoiding a full-output
copy through `join`; with many small parts, one `b"".join(parts)` plus
one `write` is used instead.

## Benchmarks

Measured locally (Python 3.12.3, best of repeated runs, decode only,
all schemes verified to produce identical output):

| Case | Manual loop (chosen) | Regex `findall` + lookup | Regex `findall` + `int()` |
| --- | ---: | ---: | ---: |
| 200k runs, 1-digit counts | **48.1 ms** | 66.2 ms | 73.2 ms |
| 100k runs, 2-digit counts | **37.0 ms** | 43.1 ms | 45.0 ms |
| 20k runs, mixed multi-digit | **8.1 ms** | 8.7 ms | 8.0 ms |
| 50k runs, 3-digit counts | 32.6 ms | **31.6 ms** | — |

Other schemes tried and rejected: `re.sub` with a callback (97.8 ms on
the 200k-run case), `str` regex with decode/encode (76.3 ms), a naive
manual loop using `int()` on a slice per run (92.7 ms), generator-fed
`join` (slower than a list comprehension), `writelines` for many small
parts (27.4 ms vs 2.0 ms for join+write on 200k parts; but 0.014 ms vs
0.092 ms for a few huge parts, hence the adaptive output), and
`os.writev` (4.5 ms on many small parts, plus partial-write handling).

The 3-digit row is the one case regex wins in-process (~1 ms saved per
200 KB of input), which is why the regex path only activates above
1 MiB with long counts: below that, the ~5 ms `re` import costs more
than regex saves.

## License

MIT. See [LICENSE](LICENSE).
