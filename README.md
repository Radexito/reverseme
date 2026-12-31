# reverseme

Safely reverse a string in Python without mangling emoji.

## The problem

The obvious way to reverse a string is:

```python
"abcd"[::-1]        # 'dcba'      — fine
"🇧🇬abcd"[::-1]    # 'dcba🇬🇧'  — oops
```

It works until emoji show up. Python reverses code points, so the Bulgarian flag 🇧🇬
turns into the British flag 🇬🇧, the family 👨‍👩‍👧‍👦 falls apart, 👍🏽 loses its
skin colour, and the accent in `é` jumps onto the wrong letter.

## The fix

```python
from reverseme import reverse_graphemes

reverse_graphemes("🇧🇬abcd")     # 'dcba🇧🇬'
reverse_graphemes("👨‍👩‍👧‍👦abc")   # 'cba👨‍👩‍👧‍👦'
reverse_graphemes("xe\u0301y")    # 'ye\u0301x'
```

`reverseme` reverses what a person actually sees — whole characters (Unicode grapheme
clusters), not code points. One call, no regex, and it is ~6x faster than the common
`regex` workaround `"".join(reversed(regex.findall(r"\X", s)))`.

| input | `s[::-1]` | `reverse_graphemes(s)` |
|---|---|---|
| `🇧🇬abcd` | `dcba🇬🇧` | `dcba🇧🇬` |
| `a👨‍👩‍👧‍👦b` | `b👦‍👧‍👩‍👨a` | `b👨‍👩‍👧‍👦a` |
| `xe\u0301y` | `ýex` | `ye\u0301x` |
| `👍🏽z` | `z🏽👍` | `z👍🏽` |
| `1️⃣!` | `!⃣️1` | `!1️⃣` |

## Install

```bash
pip install reverseme        # or: uv add reverseme
```

Prebuilt wheel for Linux (x86_64) on CPython 3.9+; on other platforms `pip` builds it
from source (needs a Rust toolchain).

## API

- `reverse_graphemes(s)` — the string reversed the human way
- `graphemes(s)` — split into grapheme clusters, e.g. `graphemes("🇧🇬ab") == ["🇧🇬", "a", "b"]`
- `__version__`

## Under the hood

- Rust extension (PyO3, `abi3-py39`), segmentation by the `unicode-segmentation`
  crate — full UAX #29 extended grapheme clusters: flags, ZWJ sequences, skin tones,
  combining marks, variation selectors, keycaps, tag sequences, CRLF, Hangul.
- Fast path: pure ASCII without `\r` is reversed at byte level (~4 GB/s).
- Tests (`tests/test_correctness.py`): known cases + 3000 fuzzed random strings
  checked against `regex` `\X`; 20 tests total.

```bash
uv run --no-project --with regex --with pytest --with ./dist/reverseme-*.whl pytest -q tests/
```

### Benchmark (Python 3.11, min of 5 `timeit` repeats)

| input | stdlib loop | regex `\X` | **reverseme** | speedup vs regex |
|---|---:|---:|---:|---:|
| `🇧🇬abcd` (6 cp) | 1.4 µs | 1.2 µs | **0.3 µs** | 3.7x |
| mixed 37 cp | 5.2 µs | 2.9 µs | **0.7 µs** | 3.9x |
| mixed x200 (~7.4k) | 1062 µs | 513 µs | **90 µs** | 5.7x |
| ascii 10k | 2090 µs | 1231 µs | **2.3 µs** | 530x |
| ascii 500k | 110 ms | 61 ms | **0.12 ms** | 504x |

### Build from source

```bash
git clone https://github.com/Radexito/reverseme.git
cd reverseme
uvx maturin build --release -o dist
pip install dist/reverseme-*.whl
```

Source: https://github.com/Radexito/reverseme.git · PyPI: https://pypi.org/project/reverseme/
