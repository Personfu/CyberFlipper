"""Build a non-executable remediation queue from a local CISA KEV JSON file."""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

SOURCE = "https://www.cisa.gov/known-exploited-vulnerabilities-catalog"
REVIEWED = {"CVE-2026-0342": {
    "vendor_advisory": "https://security.paloaltonetworks.com/CVE-2026-0342",
    "runbook": "docs/advisories/CVE-2026-0342.md",
}}
CVE = re.compile(r"CVE-\d{4}-\d{4,}")
def queue(data, limit):
    if not isinstance(data, dict) or not isinstance(data.get("vulnerabilities"), list):
        raise ValueError("invalid KEV catalog shape")
    rows = {}
    for x in data["vulnerabilities"]:
        if not isinstance(x, dict) or not isinstance(x.get("cveID"), str) or not CVE.fullmatch(x["cveID"]):
            raise ValueError("catalog includes an invalid CVE identifier")
        added = dt.date.fromisoformat(x["dateAdded"])
        if x["cveID"] in rows:
            raise ValueError("catalog includes a duplicate CVE identifier")
        due = dt.date.fromisoformat(x["dueDate"]).isoformat()
        reviewed = REVIEWED.get(x["cveID"])
        rows[x["cveID"]] = {
            "id": x["cveID"], "vendor": x["vendorProject"], "product": x["product"],
            "date_added": added.isoformat(), "cisa_due_date": due,
            "status": "REVIEWED_RUNBOOK" if reviewed else "VENDOR_REVIEW_REQUIRED",
            "cve_record": f"https://www.cve.org/CVERecord?id={x['cveID']}", **(reviewed or {}),
        }
    if not rows:
        raise ValueError("empty KEV catalog; not a successful refresh")
    return {
        "source": SOURCE,
        "scope": "CISA's date is not automatically your organization's deadline.",
        "items": sorted(rows.values(), key=lambda r: (r["date_added"], r["id"]), reverse=True)[:limit],
    }

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--limit", type=int, default=10, choices=range(1, 51), metavar="1..50")
    a = ap.parse_args()
    try:
        report = queue(json.loads(a.input.read_text(encoding="utf-8")), a.limit)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        ap.error(str(exc))
    a.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
