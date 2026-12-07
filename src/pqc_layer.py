"""ML-KEM-768 and ML-DSA-65 using the cryptography backend.

Keys stay in process. Key persistence, peer trust and protocol authentication
must be supplied by the application. No hash-based substitute is available.
"""
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import mldsa, mlkem


class SovereignPqcEngine:
    def __init__(self, nation_iso3: str):
        self.nation_iso3 = nation_iso3
        self.algorithm_kem = "ML-KEM-768"
        self.algorithm_dsa = "ML-DSA-65"
        self._kem = mlkem.MLKEM768PrivateKey.generate()
        self._dsa = mldsa.MLDSA65PrivateKey.generate()

    def generate_sovereign_keypair(self) -> dict:
        return {
            "nation": self.nation_iso3,
            "kem": self.algorithm_kem,
            "dsa": self.algorithm_dsa,
            "public_key_hex": self._kem.public_key().public_bytes_raw().hex(),
            "signature_public_key_hex": self._dsa.public_key().public_bytes_raw().hex(),
        }

    def encapsulate_secret(self, peer_public_key: str) -> dict:
        key = mlkem.MLKEM768PublicKey.from_public_bytes(bytes.fromhex(peer_public_key))
        shared_secret, ciphertext = key.encapsulate()
        return {
            "ciphertext_hex": ciphertext.hex(),
            "shared_secret_hex": shared_secret.hex(),
            "status": "ENCAPSULATED_PQC_SECURE",
        }

    def decapsulate_secret(self, ciphertext_hex: str) -> str:
        return self._kem.decapsulate(bytes.fromhex(ciphertext_hex)).hex()

    def sign(self, message: bytes) -> str:
        return self._dsa.sign(message).hex()

    @staticmethod
    def verify(message: bytes, signature_hex: str, trusted_public_key_hex: str) -> bool:
        try:
            key = mldsa.MLDSA65PublicKey.from_public_bytes(bytes.fromhex(trusted_public_key_hex))
            key.verify(bytes.fromhex(signature_hex), message)
        except (InvalidSignature, ValueError, TypeError):
            return False
        return True
