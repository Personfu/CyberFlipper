"""Offline PAN-OS inventory triage for CVE-2026-0342. No external I/O except reading the named CSV."""
import argparse
import csv
import json
import re
from pathlib import Path

ADVISORY = "https://security.paloaltonetworks.com/CVE-2026-0342"
SOURCE_DATE = "2026-12-11"
HOTFIX_FLOORS = {
    (12, 2, 4): 5,
    (12, 1, 7): 16, (12, 1, 10): 7, (12, 1, 11): 1,
    (11, 2, 7): 26, (11, 2, 16): 4,
    (11, 1, 6): 43, (11, 1, 10): 39, (11, 1, 13): 19, (11, 1, 16): 8,
    (10, 2, 10): 46, (10, 2, 18): 16,
}
COLUMNS = {"asset_id", "product", "running_version", "active_saml"}

def evaluate(product: str, version: str, saml: str) -> tuple[str, str]:
    kind = product.strip().casefold()
    if kind == "cloud ngfw":
        return "NOT_AFFECTED_PRODUCT", ""
    if kind not in {"pan-os", "panorama"}:
        return "REVIEW_VENDOR", ""
    match = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{1,2})(?:-h(\d{1,3}))?", version.strip())
    if not match:
        return "REVIEW_VENDOR", ""
    major, minor, patch, hotfix = (int(n or 0) for n in match.groups())
    floor = HOTFIX_FLOORS.get((major, minor, patch))
    if floor is None:
        return "REVIEW_VENDOR", ""
    fixed = f"{major}.{minor}.{patch}-h{floor}"
    if hotfix >= floor:
        return "MEETS_LISTED_FLOOR", fixed
    if saml.strip().casefold() == "no":
        return "NO_ACTIVE_SAML_RECORDED", fixed
    return "BELOW_LISTED_FLOOR", fixed

def run(path: Path) -> list[dict[str, str]]:
    findings = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames is None or len(rows.fieldnames) != 4 or set(rows.fieldnames) != COLUMNS:
            raise ValueError("expected exactly the four documented columns")
        for rownum, row in enumerate(rows, 2):
            if None in row or any(row[k] is None for k in COLUMNS):
                raise ValueError(f"malformed row {rownum}")
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", row["asset_id"].strip()):
                raise ValueError(f"row {rownum}: use a short asset alias, not an address")
            verdict, floor = evaluate(row["product"], row["running_version"], row["active_saml"])
            findings.append({"asset_id": row["asset_id"].strip(), "status": verdict, "listed_floor": floor})
    if not findings:
        raise ValueError("inventory has no rows")
    return findings

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    try:
        findings = run(args.inventory)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps({"advisory": ADVISORY, "matrix_checked": SOURCE_DATE, "findings": findings}, indent=2))

if __name__ == "__main__":
    main()
