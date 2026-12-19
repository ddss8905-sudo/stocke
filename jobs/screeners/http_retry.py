"""Bounded retries for reads and repeatable writes only."""

import time

import requests


TRANSIENT = (requests.Timeout, requests.ConnectionError, requests.exceptions.ChunkedEncodingError)
RETRY_STATUS = {408, 429, 500, 502, 503, 504}


def request_with_retry(label, method, *args, **kwargs):
    for attempt in range(3):
        delay = 2 ** (attempt + 1)
        try:
            response = method(*args, **kwargs)
            if response.status_code not in RETRY_STATUS or attempt == 2:
                return response
            reason = f"HTTP {response.status_code}"
            retry_after = response.headers.get("Retry-After")
            if retry_after:
                if not retry_after.isdigit() or int(retry_after) > 60:
                    return response
                delay = max(delay, int(retry_after))
        except TRANSIENT as exc:
            if isinstance(exc, requests.exceptions.SSLError) or attempt == 2:
                raise
            reason = type(exc).__name__
        print(f"[WARN] {label}: {reason}; retry {attempt + 1}/2 in {delay}s", flush=True)
        time.sleep(delay)
