import unittest
from audit import audit_rows

def row(**changes):
    base = {"invoice_id":"INV-1","shipment_id":"SHP-1","carrier":"Carrier A","base_rate":"100","billed_base":"100","fuel_surcharge":"10","accessorial_code":"NONE","accessorial_billed":"0","accessorial_approved":"0"}
    return {**base, **changes}

class AuditTests(unittest.TestCase):
    def test_clean_invoice(self):
        result = audit_rows([row()])[0]
        self.assertEqual(result["flags"], "OK")
        self.assertEqual(result["expected_total"], 110.0)
    def test_base_overcharge(self):
        result = audit_rows([row(billed_base="125")])[0]
        self.assertIn("BASE_RATE_OVERCHARGE", result["flags"])
        self.assertEqual(result["variance"], 25.0)
    def test_unapproved_accessorial(self):
        self.assertIn("UNAPPROVED_ACCESSORIAL", audit_rows([row(accessorial_billed="40")])[0]["flags"])
    def test_duplicate_invoice(self):
        result = audit_rows([row(), row(shipment_id="SHP-2")])
        self.assertTrue(all("DUPLICATE_INVOICE_ID" in item["flags"] for item in result))
    def test_negative_amount_rejected(self):
        with self.assertRaises(ValueError):
            audit_rows([row(base_rate="-1")])

if __name__ == "__main__":
    unittest.main()
