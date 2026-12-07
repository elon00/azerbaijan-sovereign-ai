"""Reject release while the repository contains known unimplemented capabilities."""
import json
from pathlib import Path


def main() -> None:
    path = Path(__file__).resolve().parents[1] / "SECURITY_READINESS.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    blockers = record.get("blockers", [])
    # This prototype has no settlement/deployment verifier. A local JSON flag
    # cannot confer release authority or replace that missing implementation.
    message = "; ".join(str(item) for item in blockers) or "Release evidence verifier is not implemented"
    raise SystemExit("BLOCKED: " + message)


if __name__ == "__main__":
    main()
