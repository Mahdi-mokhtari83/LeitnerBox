import hashlib
import hmac
import secrets
ITERATIONS = 600000

class PasswordHasher:

    def __init__(self, iterations=ITERATIONS):
        self.iterations = iterations

    def hash_password(self, password):
        salt = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), self.iterations)
        return f'pbkdf2_sha256${self.iterations}${salt}${digest.hex()}'

    def verify_password(self, password, encoded):
        try:
            algorithm, iterations, salt, expected = encoded.split('$')
            if algorithm != 'pbkdf2_sha256':
                return False
            actual = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), int(iterations))
            return hmac.compare_digest(actual.hex(), expected)
        except (ValueError, TypeError):
            return False

def hash_password(password):
    return PasswordHasher().hash_password(password)

def verify_password(password, encoded):
    return PasswordHasher().verify_password(password, encoded)
