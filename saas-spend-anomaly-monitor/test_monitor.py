"""Unit tests for the SaaS spend anomaly monitor."""
import unittest

from monitor import build_report


def row(month, service, spend, usage=1000):
    return {"month": month, "service": service, "category": "Test",
            "owner": "Team", "spend_usd": spend, "usage_units": usage}


class MonitorTests(unittest.TestCase):
    def test_flags_spend_spike_against_prior_three_months(self):
        rows = [row("2026-08", "AI API", 100), row("2026-09", "AI API", 100),
                row("2026-10", "AI API", 100), row("2026-11", "AI API", 130)]
        result = build_report(rows)
        self.assertEqual(result[0]["status"], "ANOMALY")
        self.assertEqual(result[0]["variance_percent"], 30.0)

    def test_normal_variation_is_not_flagged(self):
        rows = [row("2026-08", "Tool", 100), row("2026-09", "Tool", 110),
                row("2026-10", "Tool", 105), row("2026-11", "Tool", 108)]
        self.assertEqual(build_report(rows)[0]["status"], "OK")

    def test_skips_service_without_four_months(self):
        rows = [row("2026-09", "New Tool", 10), row("2026-10", "New Tool", 12),
                row("2026-11", "New Tool", 15)]
        self.assertEqual(build_report(rows), [])

    def test_zero_usage_has_blank_unit_cost(self):
        rows = [row("2026-08", "Tool", 10, 0), row("2026-09", "Tool", 10, 0),
                row("2026-10", "Tool", 10, 0), row("2026-11", "Tool", 10, 0)]
        self.assertEqual(build_report(rows)[0]["cost_per_1000_units_usd"], "")


if __name__ == "__main__":
    unittest.main()
