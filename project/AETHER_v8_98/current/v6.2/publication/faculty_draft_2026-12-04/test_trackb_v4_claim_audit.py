import json
import unittest
from pathlib import Path
from audit_trackb_v4_claims import audit

class TrackBv4ClaimAuditTests(unittest.TestCase):
    def test_frozen_confirmatory_claims_match(self):
        execution = Path(__file__).resolve().parents[4] / "historical" / "TrackB_release_v4" / "execution"
        self.assertEqual(audit(execution), [])

if __name__ == "__main__":
    unittest.main()
