import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gap_store import GapStore


class CacheTests(unittest.TestCase):
    @patch.dict(os.environ, SUPABASE_URL="https://example.invalid", SUPABASE_SERVICE_ROLE_KEY="test")
    def test_storage_round_trip(self):
        store = GapStore()
        value = {"candles": [{"close": n, "name": "샘플"} for n in range(500)]}
        for path in ("KOSDAQ/baselines/test.json", "KOSDAQ/day/revalidated-test.json",
                     "KOSDAQ/day/summary.json", "KOSDAQ/day/charts/000001.json"):
            response = Mock(ok=True, status_code=200)
            with patch("gap_store.requests.post", return_value=response) as send:
                store.put(path, value)
                saved = send.call_args.kwargs["json"]
            if "baselines" in path or "revalidated" in path:
                self.assertLess(len(json.dumps(saved)), len(json.dumps(value)))
            else:
                self.assertEqual(saved, value)
            with patch("gap_store.requests.get", return_value=response):
                for payload in (saved, value):
                    response.json.return_value = payload
                    self.assertEqual(store.get(path), value)
