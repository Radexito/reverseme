# reverseme

Fast Unicode grapheme-cluster (UAX #29) reversal for Python, written in Rust (PyO3).
Drop-in replacement for `"".join(reversed(regex.findall(r"\X", s)))` — same output, no
regex dependency, ~6x faster on emoji-heavy text and ~500x faster on pure ASCII.

Source: https://github.com/Radexito/reverseme.git

PyPI: https://pypi.org/project/reverseme/

## Install

```bash
pip install reverseme        # or: uv add reverseme
```

From source:

```bash
git clone https://github.com/Radexito/reverseme.git
cd reverseme
uvx maturin build --release -o dist
pip install dist/reverseme-*.whl
```

One `abi3` wheel per platform works on CPython 3.9+ (tested 3.9–3.14 in CI; 3.11–3.15a locally).

## API

```python
from reverseme import reverse_graphemes, graphemes

reverse_graphemes("🇧🇬abcd")   # 'dcba🇧🇬'   (naive a[::-1] gives 'dcba🇬🇧')
graphemes("🇧🇬abcd")           # ['🇧🇬', 'a', 'b', 'c', 'd']
```

- Segmentation: `unicode-segmentation` crate (full UAX #29 extended grapheme clusters —
  same rules as `regex` `\X`: flags, ZWJ sequences, skin tones, combining marks,
  variation selectors, keycaps, tag sequences, CRLF, Hangul).
- Fast path: pure ASCII without `\r` is reversed at byte level.
- `__version__` exposed.

## Build

```bash
uvx maturin build --release -o dist
uvx maturin sdist --out dist
```

## Test

```bash
uv run --no-project --with regex --with pytest --with ./dist/reverseme-*.whl pytest -q tests/
```

Verified: 9 known cases (🇧🇬abcd, ZWJ family, combining accent, skin tone, keycap, CRLF,
tag flag, empty, ASCII) + 3000 fuzzed random strings equal `regex` `\X` output; 20 tests pass.

## Benchmark (Python 3.11.14, min of 5 timeit repeats)

| input | stdlib loop | regex compiled | regex 1-liner | **Rust** | rust vs regex |
|---|---:|---:|---:|---:|---:|
| `🇧🇬abcd` (6 cp) | 1.4 µs | 1.2 µs | 4.0 µs | **0.3 µs** | 3.7x |
| mixed 37 cp | 5.2 µs | 2.9 µs | 5.9 µs | **0.7 µs** | 3.9x |
| mixed x200 (~7.4k) | 1062 µs | 513 µs | 517 µs | **90 µs** | 5.7x |
| ascii 10k | 2090 µs | 1231 µs | 1218 µs | **2.3 µs** | 530x |
| ascii 500k | 110 ms | 61 ms | 60 ms | **0.12 ms** | 504x |

Same ~6x ratio on 3.12.13, 3.13.18, 3.14.10, 3.15.0a3 (mixed x200: rust 87–91 µs vs regex 506–556 µs).

## Layout

- `src/lib.rs` — PyO3 module (`reverse_graphemes`, `graphemes`, `__version__`)
- `pyproject.toml` / `Cargo.toml` — maturin + crate metadata
- `tests/test_correctness.py` — known cases + fuzz vs `regex` `\X`
- `.github/workflows/ci.yml` — build wheel + sdist once, test on CPython 3.9–3.14
