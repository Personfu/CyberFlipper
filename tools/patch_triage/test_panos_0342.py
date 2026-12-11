import tempfile
from pathlib import Path
import unittest
from panos_0342 import evaluate, run

class AdvisoryTests(unittest.TestCase):
    def test_vendor_hotfix_floor(self):
        self.assertEqual(evaluate("PAN-OS", "12.2.4-h5", "yes"), ("MEETS_LISTED_FLOOR", "12.2.4-h5"))
        self.assertEqual(evaluate("PAN-OS", "12.1.10-h6", "yes"), ("BELOW_LISTED_FLOOR", "12.1.10-h7"))
        self.assertEqual(evaluate("Panorama", "11.1.16-h12", "yes"), ("MEETS_LISTED_FLOOR", "11.1.16-h8"))

    def test_unreleased_floor_and_unlisted_trains_are_not_guessed(self):
        for v in ("11.2.13-h7", "12.2.5", "12.2", "", "v12.2.4-h5"):
            self.assertEqual(evaluate("PAN-OS", v, "yes")[0], "REVIEW_VENDOR")

    def test_cloud_and_managed_products(self):
        self.assertEqual(evaluate("Cloud NGFW", "", "")[0], "NOT_AFFECTED_PRODUCT")
        self.assertEqual(evaluate("Prisma Access", "12.1.10-h7", "")[0], "REVIEW_VENDOR")
        self.assertEqual(evaluate("Windows", "", "")[0], "REVIEW_VENDOR")

    def test_config_does_not_equal_patch(self):
        self.assertEqual(evaluate("PAN-OS", "11.2.16-h3", "no")[0], "NO_ACTIVE_SAML_RECORDED")
        self.assertEqual(evaluate("PAN-OS", "11.2.16-h3", "unknown")[0], "BELOW_LISTED_FLOOR")
        self.assertEqual(evaluate("PAN-OS", "11.2.16-h3", "unexpected")[0], "BELOW_LISTED_FLOOR")

    def test_input_validation_and_sample(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "input.csv"
            for s in ("", "asset_id,product,running_version,active_saml\n", "asset_id,product,running_version,active_saml\n192.0.2.1,PAN-OS,12.2.4,yes\n"):
                p.write_text(s)
                with self.assertRaises(ValueError):
                    run(p)
        self.assertEqual(len(run(Path(__file__).with_name("example.csv"))), 4)
