import unittest
from build_queue import queue

def item(cve, date):
    return dict(cveID=cve, dateAdded=date, dueDate="2027-01-01", vendorProject="Synthetic", product="Synthetic")

class QueueTests(unittest.TestCase):
    def test_trust_boundary_and_order(self):
        entries = [item("CVE-2026-5555", "2026-12-10"), item("CVE-2026-0342", "2026-12-11")]
        entries[0]["notes"] = "https://untrusted.example"
        report = queue({"vulnerabilities": entries}, 10)["items"]
        self.assertEqual(report[0]["status"], "REVIEWED_RUNBOOK")
        self.assertEqual(report[1]["status"], "VENDOR_REVIEW_REQUIRED")
        self.assertNotIn("vendor_advisory", report[1])
        self.assertNotIn("untrusted.example", str(report))

    def test_bad_input_does_not_generate_report(self):
        for data in ({}, {"vulnerabilities": []}, {"vulnerabilities": [item("bad", "2026-12-11")]}):
            with self.assertRaises(ValueError):
                queue(data, 10)
        entry = item("CVE-2026-0342", "2026-12-10")
        with self.assertRaises(ValueError):
            queue({"vulnerabilities": [entry, entry]}, 10)
