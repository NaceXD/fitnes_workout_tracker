from app.infrastructure.adapters import Argon2PasswordHasher


def test_hash_and_verify():
    hasher = Argon2PasswordHasher()
    password = "TestP@ss123"
    hashed = hasher.hash(password=password)

    assert hashed
    assert hashed != password
    assert hashed.startswith("$argon2")
    assert hasher.verify(plain_password=password, hashed_password=hashed) is True


def test_verify_wrong_password():
    hasher = Argon2PasswordHasher()
    password = "TestP@ss123"
    hashed = hasher.hash(password=password)
    assert hasher.verify(plain_password="TestP@sssss12321", hashed_password=hashed) is False


def test_hash_duplicate_password():
    hasher = Argon2PasswordHasher()
    password = "TestP@ss123"
    hashed_1 = hasher.hash(password=password)
    hashed_2 = hasher.hash(password=password)

    assert hashed_1 != hashed_2
    assert hasher.verify(plain_password=password, hashed_password=hashed_1) is True
    assert hasher.verify(plain_password=password, hashed_password=hashed_2) is True
