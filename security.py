import hashlib
import hmac
import os

def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return "pbkdf2_sha256${}${}".format(salt.hex(), digest.hex())

def verify_password(password, stored):
    if not stored:
        return False
    try:
        algorithm, salt_hex, digest_hex = stored.split("$")
        if algorithm != "pbkdf2_sha256":
            return hmac.compare_digest(password, stored)  # legacy plain-text account
        calculated = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), 200_000
        )
        return hmac.compare_digest(calculated.hex(), digest_hex)
    except (ValueError, TypeError):
        return False
