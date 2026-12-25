"""Gap-only private objects; never changes screening_runs or screening_results."""

import base64
import gzip
import json
import os

import requests

from screeners.http_retry import request_with_retry


class GapStore:
    def __init__(self):
        base = os.environ["SUPABASE_URL"].rstrip("/")
        key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
        self.url = base + "/storage/v1/object/stocke-sector-strength/gap224/"
        self.headers = {"apikey": key, "Authorization": f"Bearer {key}"}

    def get(self, path):
        response = request_with_retry("gap storage read", requests.get, self.url + path,
                                      headers={**self.headers, "Cache-Control": "no-cache"}, timeout=45)
        if response.status_code == 404:
            return None
        if not response.ok:
            body = response.json() if response.headers.get("Content-Type", "").startswith("application/json") else {}
            if body.get("statusCode") in ("404", 404) or body.get("error") == "not_found":
                return None
            raise RuntimeError(f"Gap storage read failed (HTTP {response.status_code})")
        value = response.json()
        if isinstance(value, dict) and value.get("_stocke_format") == "gzip-json-v1":
            return json.loads(gzip.decompress(base64.b64decode(value["data"], validate=True)))
        return value

    def put(self, path, value, create=False):
        # Only Python reads these caches. Keep browser snapshots and event claims unchanged.
        if not create and ("/baselines/" in path or "/revalidated-" in path):
            raw = json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
            if len(raw) >= 4096:
                compressed = gzip.compress(raw, compresslevel=5, mtime=0)
                encoded = base64.b64encode(compressed).decode("ascii")
                if len(encoded) + 64 < len(raw):
                    value = {"_stocke_format": "gzip-json-v1", "data": encoded}
        headers = {**self.headers, "Content-Type": "application/json",
                   "x-upsert": "false" if create else "true", "cache-control": "no-cache"}
        # Never replay an ambiguous first-writer claim (including Telegram delivery).
        if create:
            response = requests.post(self.url + path, headers=headers, json=value, timeout=60)
        else:
            response = request_with_retry("gap storage upsert", requests.post, self.url + path,
                                          headers=headers, json=value, timeout=60)
        if create and response.status_code in (400, 409):
            try:
                body = response.json()
            except ValueError:
                body = {}
            duplicate = str(body.get("error", "")).lower() in ("duplicate", "asset already exists")
            duplicate |= str(body.get("message", "")).lower() in ("the resource already exists", "asset already exists")
            if duplicate:
                return False
        if not response.ok:
            raise RuntimeError(f"Gap storage write failed (HTTP {response.status_code})")
        return True
