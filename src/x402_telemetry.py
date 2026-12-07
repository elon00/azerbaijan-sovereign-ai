"""Payment settlement is unavailable without a real chain settlement verifier."""


class X402SovereignGateway:
    def __init__(self, nation_iso3: str):
        self.nation_iso3 = nation_iso3
        self.base_fee_sats = 402

    def generate_payment_challenge(self, resource_path: str) -> dict:
        return {
            "status": 503,
            "error": "SETTLEMENT_VERIFIER_NOT_CONFIGURED",
            "resource": resource_path,
            "payment_enabled": False,
        }

    def verify_payment_proof(self, proof_hash: str) -> bool:
        return False
