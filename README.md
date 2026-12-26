# Fastest Run-Length Decoder in Python 3.13

![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)
![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/niqiuboom/makefun-rle-decoder/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/niqiuboom/makefun-rle-decoder/reward.svg)

Entry for the [make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8): decode one line of run-length encoding as fast as possible in Python 3.13, standard library only.

## Usage

```sh
echo a3b2c1 | python3 main.py
# aaabbc
```

Input is a single line from stdin: lowercase letters `a`-`z`, each followed by a positive integer count (multi-digit counts are supported, e.g. `z10a1` decodes to `zzzzzzzzzza`). The decoded string is written to stdout. Empty input produces empty output.

## Algorithm

The decoder is a hybrid chosen by input length, because the fastest strategy depends on how many runs there are, and startup overhead counts:

- **Few runs (input ≤ 96 bytes):** a plain byte scan parses each letter/count pair and appends `letter * count` to a list. No translation tables are built and nothing beyond `sys` is imported. A single part (e.g. one huge count) is written directly, and a few huge parts go through `writelines()`, so neither pays for an extra `join()` copy of a large output.
- **Many runs (input > 96 bytes):** the per-run work moves into C. One `bytes.translate` deletes the digits, leaving just the letters; a second `translate` turns letters into spaces so `split()` yields the counts. `map(bytes.__mul__, ...)` then multiplies each letter by its count with no Python-level loop, and a single `join()` assembles the output.

Locally benchmarked against a straightforward scan, a regex `findall` version, and an `eval`-of-generated-expression version: the scan wins for a handful of runs, the `translate` + `split` + `map` pipeline is roughly 2x faster than the scan at 10,000 runs, and the `eval` approach was slowest (expression compilation dominates). All I/O is binary (`stdin.buffer` / `stdout.buffer`) to avoid text decoding/encoding costs.
