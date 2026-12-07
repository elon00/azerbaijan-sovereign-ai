"""Cryptographic and fail-closed regressions for local identity prototypes."""
import pytest

from src.pqc_layer import SovereignPqcEngine
from src.sovereign_core import SovereignNode
from src.x402_telemetry import X402SovereignGateway


def node():
    return SovereignNode("Unit Test", "TT", "TST", "Test", "Test")


def test_node_reports_local_state_without_anchoring_claims():
    subject = node()
    assert subject.status == "LOCAL_ONLY"
    first = subject.create_citizen_did("01" * 32)
    second = subject.create_citizen_did("01" * 8 + "02" * 24)
    assert first["status"] == "LOCAL_DID_DRAFT_UNANCHORED"
    assert first["did"] != second["did"]
    assert "sha256_commitment" in first
    assert "pedersen_commitment" not in first


@pytest.mark.parametrize("identifier", ["", "01" * 16, "g" * 64, " " * 64])
def test_identifier_hash_requires_32_real_bytes(identifier):
    with pytest.raises(ValueError):
        node().create_citizen_did(identifier)


def test_settlement_without_adapter_does_not_fabricate_a_receipt_or_mutate_state():
    subject = node()
    before = (subject.epoch, subject.state_root)
    with pytest.raises(NotImplementedError):
        subject.execute_sovereign_settlement("TST", 1, "unit-test")
    assert (subject.epoch, subject.state_root) == before


@pytest.mark.parametrize("amount", [0, -1, float("nan"), float("inf")])
def test_invalid_settlement_amounts_are_rejected(amount):
    with pytest.raises(ValueError):
        node().execute_sovereign_settlement("TST", amount, "unit-test")


def test_real_mlkem768_roundtrip_sizes_and_wrong_recipient():
    sender = SovereignPqcEngine("TST")
    recipient = SovereignPqcEngine("TST")
    public = recipient.generate_sovereign_keypair()
    assert len(bytes.fromhex(public["public_key_hex"])) == 1184
    assert len(bytes.fromhex(public["signature_public_key_hex"])) == 1952
    encapsulated = sender.encapsulate_secret(public["public_key_hex"])
    ciphertext = encapsulated["ciphertext_hex"]
    secret = encapsulated["shared_secret_hex"]
    assert len(bytes.fromhex(ciphertext)) == 1088
    assert len(bytes.fromhex(secret)) == 32
    assert recipient.decapsulate_secret(ciphertext) == secret
    assert sender.decapsulate_secret(ciphertext) != secret
    damaged = bytes.fromhex(ciphertext)
    damaged = bytes([damaged[0] ^ 1]) + damaged[1:]
    assert recipient.decapsulate_secret(damaged.hex()) != secret


@pytest.mark.parametrize("key", ["", "aa" * 32, "aa" * 1183])
def test_hashes_are_not_mlkem_public_keys(key):
    with pytest.raises(ValueError):
        SovereignPqcEngine("TST").encapsulate_secret(key)


def test_real_mldsa65_signatures_reject_forgery_wrong_keys_and_tampering():
    signer = SovereignPqcEngine("TST")
    public = signer.generate_sovereign_keypair()["signature_public_key_hex"]
    signature = signer.sign(b"unit-test message")
    assert len(bytes.fromhex(signature)) == 3309
    assert signer.verify(b"unit-test message", signature, public)
    assert not signer.verify(b"changed message", signature, public)
    assert not signer.verify(b"unit-test message", "aa" * 32, public)
    other = SovereignPqcEngine("TST").generate_sovereign_keypair()["signature_public_key_hex"]
    assert not signer.verify(b"unit-test message", signature, other)


def test_unconfigured_payment_backend_is_unavailable_and_rejects_hashes():
    gateway = X402SovereignGateway("TST")
    challenge = gateway.generate_payment_challenge("/unit-test-resource")
    assert challenge["status"] == 503
    assert challenge["payment_enabled"] is False
    for forged in ["a" * 64, "0x" + "b" * 64, "", None]:
        assert gateway.verify_payment_proof(forged) is False
