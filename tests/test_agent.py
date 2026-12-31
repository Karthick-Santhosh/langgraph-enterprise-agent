import unittest
from app.agent import run_workflow
class TestAgent(unittest.TestCase):
    def test_billing_ticket(self):
        r=run_workflow("I was charged twice on my invoice, please refund")
        self.assertEqual(r["category"],"billing"); self.assertIn("draft_reply",r)
        self.assertEqual(r["route"],["supervisor","researcher","analyst","reviewer"])
    def test_high_priority_needs_human(self):
        r=run_workflow("URGENT outage, cannot login, security issue")
        self.assertEqual(r["priority"],"high"); self.assertTrue(r["needs_human"]); self.assertEqual(r["sla_hours"],4)
    def test_feature_request_low(self):
        r=run_workflow("Feature request: add support for dark mode")
        self.assertEqual(r["category"],"feature_request"); self.assertFalse(r["needs_human"])
if __name__=="__main__": unittest.main()
