from uuid import uuid4

import jwt
import pytest

from app.infrastructure.adapters import JwtTokenProvider


def test_create_and_decode_token():
    provider = JwtTokenProvider()
    user_id = uuid4()
    token = provider.create_access_token(user_id=user_id)

    assert token.count(".") == 2

    payload = provider.decode_token(token=token)
    assert payload["sub"] == str(user_id)


def test_decode_invalid_token():
    provider = JwtTokenProvider()
    with pytest.raises(jwt.InvalidTokenError):
        provider.decode_token("invalid.token.here")
