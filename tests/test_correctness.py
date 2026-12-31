import random

import pytest
import regex

from reverseme import graphemes, reverse_graphemes

XDOT = regex.compile(r"\X")

CASES = [
    ("\U0001F1E7\U0001F1ECabcd", "dcba\U0001F1E7\U0001F1EC"),  # 🇧🇬abcd -> dcba🇧🇬
    ("a\U0001F468\u200d\U0001F469\u200d\U0001F467\u200d\U0001F466b",
     "b\U0001F468\u200d\U0001F469\u200d\U0001F467\u200d\U0001F466a"),  # ZWJ family
    ("xe\u0301y", "ye\u0301x"),  # combining mark
    ("\U0001F44D\U0001F3FDz", "z\U0001F44D\U0001F3FD"),  # skin tone
    ("1\ufe0f\u20e3!", "!1\ufe0f\u20e3"),  # keycap
    ("a\r\nb", "b\r\na"),  # CRLF is one cluster
    ("\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007Fq",
     "q\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007F"),  # tag sequence
    ("", ""),
    ("abc", "cba"),
]


@pytest.mark.parametrize("src,expected", CASES)
def test_reverse_known(src, expected):
    assert reverse_graphemes(src) == expected


@pytest.mark.parametrize("src,expected", CASES)
def test_matches_regex_x(src, expected):
    assert "".join(reversed(XDOT.findall(src))) == expected


def test_graphemes_matches_regex_x():
    for src, _ in CASES:
        assert graphemes(src) == XDOT.findall(src)


def test_fuzz_matches_regex_x():
    pool = list("abcXYZ 019\r\n!.,") + [
        "\u0301", "\u0302", "\u200d", "\ufe0f", "\u20e3",
        "\U0001F1E7", "\U0001F1EC", "\U0001F468", "\U0001F469", "\U0001F467", "\U0001F466",
        "\U0001F44D", "\U0001F3FB", "\U0001F3FD", "\U0001F600", "\U0001F3F4",
        "\U000E0067", "\U000E0062", "\U000E0065", "\U000E006E", "\U000E007F",
        "\u1100", "\u1161", "\u11a8",
    ]
    rnd = random.Random(42)
    for _ in range(3000):
        s = "".join(rnd.choice(pool) for _ in range(rnd.randint(0, 30)))
        assert reverse_graphemes(s) == "".join(reversed(XDOT.findall(s))), repr(s)
        assert graphemes(s) == XDOT.findall(s), repr(s)
