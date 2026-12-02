"""Validate operator-owned production acceptance evidence bundles.

Structural validation does not authenticate evidence or certify production readiness.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
GATE_IDS = (
    "oidc_gateway",
    "tls_and_certificates",
    "external_secret_sync",
    "redis_tls_acl",
    "network_policy_and_egress",
    "immutable_image_and_pack_digests",
    "durable_audit_retention",
    "backup_and_disaster_recovery",
    "rollback_drill",
    "load_soak_and_failure_tests",
    "independent_penetration_test",
    "on_call_and_data_retention",
)
GATE_FIELDS = {"status", "owner", "verified_at", "verified_by", "evidence", "exception_reason"}
EVIDENCE_FIELDS = {"uri", "description", "sha256"}
DEPLOYMENT_FIELDS = {"environment", "source_commit", "image_digest", "pack_manifest_sha256"}
_SHA256 = re.compile(r"^sha256:[0-9a-f]{64}$")
_COMMIT = re.compile(r"^[0-9a-f]{40}$")


class EvidenceValidationError(ValueError):
    """Raised when an evidence record is incomplete or structurally unsafe."""


def _timestamp(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value:
        raise EvidenceValidationError(f"{field} must be an ISO-8601 timestamp with timezone")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise EvidenceValidationError(f"{field} must be an ISO-8601 timestamp with timezone") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise EvidenceValidationError(f"{field} must include an explicit timezone")


def validate_production_evidence(record: Any) -> dict:
    if not isinstance(record, dict) or set(record) != {"schema_version", "deployment", "gates"}:
        raise EvidenceValidationError("record must contain exactly schema_version, deployment, and gates")
    if record["schema_version"] != SCHEMA_VERSION:
        raise EvidenceValidationError(f"schema_version must be {SCHEMA_VERSION}")
    deployment = record["deployment"]
    if not isinstance(deployment, dict) or set(deployment) != DEPLOYMENT_FIELDS:
        raise EvidenceValidationError("deployment must contain exactly environment, source_commit, image_digest, and pack_manifest_sha256")
    if not isinstance(deployment["environment"], str) or not deployment["environment"].strip():
        raise EvidenceValidationError("deployment.environment must be non-empty text")
    if deployment["source_commit"] is not None and (
        not isinstance(deployment["source_commit"], str) or not _COMMIT.fullmatch(deployment["source_commit"])
    ):
        raise EvidenceValidationError("deployment.source_commit must be a full lowercase commit SHA or null")
    for field in ("image_digest", "pack_manifest_sha256"):
        value = deployment[field]
        if value is not None and (not isinstance(value, str) or not _SHA256.fullmatch(value)):
            raise EvidenceValidationError(f"deployment.{field} must use sha256:<64 lowercase hex> or null")

    gates = record["gates"]
    if not isinstance(gates, dict) or set(gates) != set(GATE_IDS):
        missing = sorted(set(GATE_IDS) - set(gates)) if isinstance(gates, dict) else list(GATE_IDS)
        extra = sorted(set(gates) - set(GATE_IDS)) if isinstance(gates, dict) else []
        raise EvidenceValidationError(f"gate inventory mismatch (missing={missing}, extra={extra})")

    verified_count = 0
    for gate_id in GATE_IDS:
        gate = gates[gate_id]
        if not isinstance(gate, dict) or set(gate) != GATE_FIELDS:
            raise EvidenceValidationError(f"{gate_id} must contain exactly {sorted(GATE_FIELDS)}")
        status = gate["status"]
        if not isinstance(status, str) or status not in {"pending", "verified", "failed", "exception"}:
            raise EvidenceValidationError(f"{gate_id}.status is invalid")
        owner = gate["owner"]
        if owner is not None and (not isinstance(owner, str) or not owner.strip()):
            raise EvidenceValidationError(f"{gate_id}.owner must be non-empty text or null")
        evidence = gate["evidence"]
        if not isinstance(evidence, list) or len(evidence) > 100:
            raise EvidenceValidationError(f"{gate_id}.evidence must be an array of at most 100 records")
        for index, item in enumerate(evidence):
            field = f"{gate_id}.evidence[{index}]"
            if not isinstance(item, dict) or set(item) != EVIDENCE_FIELDS:
                raise EvidenceValidationError(f"{field} must contain exactly {sorted(EVIDENCE_FIELDS)}")
            uri = item["uri"]
            if not isinstance(uri, str) or not uri.startswith("https://") or len(uri) > 2048:
                raise EvidenceValidationError(f"{field}.uri must be an HTTPS reference")
            if not isinstance(item["description"], str) or not item["description"].strip():
                raise EvidenceValidationError(f"{field}.description must be non-empty")
            digest = item["sha256"]
            if digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
                raise EvidenceValidationError(f"{field}.sha256 must be 64 lowercase hex characters or null")
        if status == "verified":
            verified_count += 1
            if owner is None or not isinstance(gate["verified_by"], str) or not gate["verified_by"].strip():
                raise EvidenceValidationError(f"{gate_id}: verified gates require owner and verified_by")
            _timestamp(gate["verified_at"], f"{gate_id}.verified_at")
            if not evidence:
                raise EvidenceValidationError(f"{gate_id}: verified gates require at least one evidence reference")
            if any(value is None for value in (deployment["source_commit"], deployment["image_digest"], deployment["pack_manifest_sha256"])):
                raise EvidenceValidationError("verified production gates require source commit, image digest, and pack manifest digest")
            if gate["exception_reason"] is not None:
                raise EvidenceValidationError(f"{gate_id}: verified gate cannot have exception_reason")
        else:
            if gate["verified_at"] is not None or gate["verified_by"] is not None:
                raise EvidenceValidationError(f"{gate_id}: non-verified gates cannot claim verification metadata")
            if status == "exception":
                if not isinstance(gate["exception_reason"], str) or not gate["exception_reason"].strip():
                    raise EvidenceValidationError(f"{gate_id}: exception status requires an explicit reason")
            elif gate["exception_reason"] is not None:
                raise EvidenceValidationError(f"{gate_id}: exception_reason is only valid for exception status")
    return {"valid": True, "gate_count": len(GATE_IDS), "verified_count": verified_count,
            "remaining_count": len(GATE_IDS) - verified_count,
            "production_ready": verified_count == len(GATE_IDS)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="Path to a private operator evidence JSON file")
    args = parser.parse_args(argv)
    try:
        path = Path(args.record).expanduser().resolve(strict=True)
        if not path.is_file() or path.stat().st_size > 1_000_000:
            raise EvidenceValidationError("evidence record must be a regular file no larger than 1 MB")
        result = validate_production_evidence(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, UnicodeError, json.JSONDecodeError, EvidenceValidationError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({**result, "evidence_authenticity_verified": False,
                      "notice": "Structural validation only; evidence authenticity and production readiness require independent operator verification."},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
