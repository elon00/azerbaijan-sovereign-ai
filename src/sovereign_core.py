"""Local identity records; external settlement and anchoring are unavailable."""
import hashlib
import math
import time


class SovereignNode:
    def __init__(self, country_name: str, iso2: str, iso3: str, capital: str, region: str):
        self.country_name = country_name
        self.iso2 = iso2
        self.iso3 = iso3
        self.capital = capital
        self.region = region
        self.state_root = hashlib.sha256(f"{iso3}:{country_name}:genesis".encode()).hexdigest()
        self.status = "LOCAL_ONLY"
        self.epoch = 1

    def create_citizen_did(self, national_id_hash: str) -> dict:
        if not isinstance(national_id_hash, str) or len(national_id_hash) != 64:
            raise ValueError("Expected a 32-byte identifier hash encoded as hex")
        try:
            raw_identifier = bytes.fromhex(national_id_hash)
            if len(raw_identifier) != 32:
                raise ValueError("Identifier hash must encode exactly 32 bytes")
        except ValueError as exc:
            raise ValueError("Identifier hash must be hexadecimal") from exc
        did_string = f"did:sovereign:{self.iso3.lower()}:{national_id_hash.lower()}"
        commitment = hashlib.sha256(f"{did_string}:{self.state_root}".encode()).hexdigest()
        return {
            "did": did_string,
            "country": self.country_name,
            "iso3": self.iso3,
            "sha256_commitment": commitment,
            "issued_at": int(time.time()),
            "status": "LOCAL_DID_DRAFT_UNANCHORED",
        }

    def execute_sovereign_settlement(self, counterparty_iso3: str, amount_sdr: float, purpose: str) -> dict:
        if not math.isfinite(amount_sdr) or amount_sdr <= 0:
            raise ValueError("Settlement amount must be finite and positive")
        raise NotImplementedError("No settlement adapter or finality evidence is configured")
