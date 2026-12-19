from functools import partial

import pytest

from itsdangerous.url_safe import URLSafeSerializer
from itsdangerous.url_safe import URLSafeTimedSerializer

# A long, repetitive CJK text, so that zlib compression makes it shorter and is applied.
LONG_CJK = "你好，世界。こんにちは世界。안녕하세요 세계. " * 50

PAYLOADS = [
    pytest.param("hello 🎉🚀 world 👨‍👩‍👧‍👦", id="emoji"),
    pytest.param(["🎉", {"emoji": "😀"}], id="emoji-nested"),
    pytest.param("你好，世界", id="chinese"),
    pytest.param("こんにちは世界", id="japanese"),
    pytest.param("안녕하세요 세계", id="korean"),
    pytest.param(LONG_CJK, id="cjk-compressed"),
    pytest.param({"名前": "値", "ключ": "значение"}, id="unicode-key"),
    pytest.param({"🔑": ["日本語", 1, None]}, id="emoji-key"),
    pytest.param("a.b-c", id="dot-dash-text"),
    pytest.param({"a.b": "c-d", "e-f": "g.h"}, id="dot-dash-dict"),
    pytest.param(["...", "---", ".-.-"], id="dot-dash-only"),
    pytest.param({"名前.键-值": "日本.語-🎉"}, id="dot-dash-unicode"),
]


@pytest.fixture(
    params=(
        pytest.param(partial(URLSafeSerializer, secret_key="secret-key"), id="plain"),
        pytest.param(
            partial(URLSafeTimedSerializer, secret_key="secret-key"), id="timed"
        ),
    )
)
def serializer(request):
    return request.param()


@pytest.mark.parametrize("value", PAYLOADS)
def test_roundtrip(serializer, value):
    token = serializer.dumps(value)
    assert serializer.loads(token) == value


@pytest.mark.parametrize("value", PAYLOADS)
def test_token_is_ascii_url_safe(serializer, value):
    token = serializer.dumps(value)
    assert token.isascii()
    assert set(token) <= set(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_."
    )


def test_long_cjk_is_compressed(serializer):
    token = serializer.dumps(LONG_CJK)
    # A compressed payload is marked by a leading "."
    assert token.startswith(".")
    assert serializer.loads(token) == LONG_CJK


@pytest.mark.parametrize("value", PAYLOADS)
def test_timed_roundtrip_with_max_age(value):
    s = URLSafeTimedSerializer("secret-key")
    token = s.dumps(value)
    assert s.loads(token, max_age=60) == value
    assert s.loads(token, max_age=60, return_timestamp=True)[0] == value
