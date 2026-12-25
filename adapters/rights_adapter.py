#!/usr/bin/env python3
"""Rights & provenance adapter: native mncs-rp output -> mncs.check-result/1.

Delegates classification and check projection directly to the canonical
``mncs_rights_provenance.check_projection`` authority contract (Phase V-C),
retaining no duplicate policy or outcome-classification logic in mncs-actions.

Usage:
  rights_adapter.py --input rp-report.json --output check-result.json \\
    --check-id rights-provenance --provider mncs-rights-provenance \\
    [--scope release] [--contract-revision v0.3.0] [--producer-revision REV]
    [--manifest-path RIGHTS.json] [--manifest-digest HEX]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "lib"))


def _ensure_rights_provenance_importable() -> None:
    try:
        import mncs_rights_provenance.check_projection  # noqa: F401
        return
    except ImportError:
        pass
    candidates: list[Path] = []
    env_root = os.environ.get("MNCS_RIGHTS_PROVENANCE_ROOT")
    if env_root:
        candidates.append(Path(env_root).expanduser().resolve() / "src")
    for parent in REPO_ROOT.parents[:4]:
        cand = parent / "mncs-rights-provenance" / "src"
        if cand.is_dir():
            candidates.append(cand)
    for cand in candidates:
        s = str(cand)
        if cand.is_dir() and s not in sys.path:
            sys.path.insert(0, s)
            break


_ensure_rights_provenance_importable()
from mncs_actions import subject_stamp, validate_check_result  # noqa: E402
from mncs_rights_provenance.check_projection import project_report_to_check  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Map mncs-rp report to check-result.")
    parser.add_argument("--input", required=True, help="mncs-rp validate JSON report")
    parser.add_argument("--output", required=True, help="check-result/1 output path")
    parser.add_argument("--check-id", default="rights-provenance")
    parser.add_argument("--provider", default="mncs-rights-provenance")
    parser.add_argument("--scope", default="")
    parser.add_argument("--claim", default="")
    parser.add_argument("--contract-revision", default="")
    parser.add_argument("--producer-revision", default="")
    parser.add_argument("--manifest-path", default="")
    parser.add_argument("--manifest-digest", default="")
    parser.add_argument("--subject-repository", default="")
    parser.add_argument("--subject-commit", default="")
    args = parser.parse_args()

    stamp, stamp_error = subject_stamp(args.subject_repository, args.subject_commit)
    if stamp_error:
        print(f"error: {stamp_error}", file=sys.stderr)
        return 2

    try:
        report = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"error: cannot read rights report: {exc}", file=sys.stderr)
        return 2
    if not isinstance(report, dict):
        print("error: rights report must be a JSON object", file=sys.stderr)
        return 2

    check, projection_error = project_report_to_check(
        report,
        check_id=args.check_id,
        provider=args.provider,
        scope=args.scope,
        claim=args.claim,
        contract_revision=args.contract_revision,
        producer_revision=args.producer_revision,
        manifest_path=args.manifest_path,
        manifest_digest=args.manifest_digest,
    )
    if projection_error is not None or check is None:
        print(f"error: {projection_error}", file=sys.stderr)
        return 2

    identity = str(report.get("manifest_identity_expected", ""))
    refs = check.get("references")
    if isinstance(refs, list) and refs and isinstance(refs[0], dict):
        ref = refs[0]
        ref["authority"] = "mncs-rights-provenance"
        ref["authority_status"] = (
            report.get("authority_status")
            if report.get("authority_status") in {"PASS", "FAIL", "UNKNOWN"}
            else "UNKNOWN"
        )
        if identity:
            ref["authority_record_identity"] = identity

    if stamp:
        check["subject"] = stamp

    errors = validate_check_result(check)
    if errors:
        for err in errors:
            print(f"error: {err}", file=sys.stderr)
        return 2
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(check, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    outcome = str(report.get("outcome", ""))
    print(f"rights {outcome!r} -> {check['verdict']} ({args.output})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
