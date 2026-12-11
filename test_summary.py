# Created and owned by Shoukhin.
import unittest
from summary import summarize


class SummaryTests(unittest.TestCase):
    def test_tcp(self):
        report = {"start": {"connected": [{"remote_host": "example.invalid"}]}, "end": {"sum_sent": {"bits_per_second": 500_000_000, "retransmits": 4}, "sum_received": {"bits_per_second": 490_000_000}}}
        result = summarize(report)
        self.assertEqual(result["sum_sent"], {"mbps": 500.0, "retransmits": 4})
        self.assertNotIn("example.invalid", str(result))

    def test_udp(self):
        self.assertEqual(summarize({"end": {"sum": {"bits_per_second": 2_000_000, "lost_percent": 1.5}}})["sum"]["lost_percent"], 1.5)

    def test_intervals(self):
        report = {"end": {"sum": {"bits_per_second": 3_000_000}}, "intervals": [{"sum": {"bits_per_second": x * 1_000_000}} for x in (2, 4, 6)] + [{"sum": {"bits_per_second": 100_000_000, "omitted": True}}]}
        self.assertEqual(summarize(report)["interval_mbps"], {"count": 3, "min": 2.0, "max": 6.0, "median": 4.0})

    def test_invalid(self):
        for report in ({}, {"error": "failed"}, {"end": {"sum": {"bits_per_second": float("nan")}}}, {"end": {"sum": {"bits_per_second": -1}}}):
            with self.subTest(report=report), self.assertRaises(ValueError):
                summarize(report)

    def test_whitelist(self):
        result = summarize({"end": {"sum": {"bits_per_second": 100, "host": "example.invalid", "user": "private", "token": "private"}}})
        self.assertEqual(set(result["sum"]), {"mbps"})
