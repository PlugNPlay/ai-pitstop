#!/usr/bin/env python3
"""Minimal Gemini API client for measurement runners (stdlib only).

Key: env GEMINI_API_KEY, else the file named by env GEMINI_API_KEY_FILE.
The key is sent only as the x-goog-api-key header and never printed.

CLI probe:  python3 -I kb/tools/gemini_api.py models
            python3 -I kb/tools/gemini_api.py ping <model>
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = "https://generativelanguage.googleapis.com/v1beta"


def _key():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k:
        p = os.environ.get("GEMINI_API_KEY_FILE", "")
        if p:
            with open(os.path.expanduser(p)) as f:
                k = f.read().strip()
    if not k:
        sys.exit("FAIL no key: set GEMINI_API_KEY or GEMINI_API_KEY_FILE")
    return k


def call(method, path, body=None, timeout=120):
    """Return (status, json_or_text, seconds). Never raises on HTTP or network errors (status 0 = timeout/network)."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("x-goog-api-key", _key())
    if data is not None:
        req.add_header("Content-Type", "application/json")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode()
            st = r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        st = e.code
    except (TimeoutError, urllib.error.URLError, ConnectionError) as e:
        return 0, {"error": {"message": f"network/timeout: {e}"}}, time.time() - t0
    dt = time.time() - t0
    try:
        return st, json.loads(raw), dt
    except ValueError:
        return st, raw[:2000], dt


def generate(model, body, timeout=120):
    return call("POST", f"/models/{model}:generateContent", body, timeout)


def interact(body, timeout=300):
    """Interactions API (preview, v1beta)."""
    return call("POST", "/interactions", body, timeout)


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if argv[0] == "models":
        st, js, _ = call("GET", "/models?pageSize=200")
        if st != 200:
            sys.exit(f"FAIL http {st}: {str(js)[:500]}")
        for m in js.get("models", []):
            meth = ",".join(m.get("supportedGenerationMethods", []))
            print(m["name"], "|", m.get("inputTokenLimit"), "|", meth)
    elif argv[0] == "ping":
        st, js, dt = generate(argv[1], {"contents": [{"role": "user", "parts": [{"text": "Say OK."}]}]})
        print("http", st, f"{dt:.1f}s")
        if st == 200:
            print("usage", json.dumps(js.get("usageMetadata")))
            print("modelVersion", js.get("modelVersion"))
        else:
            print(str(js)[:800])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
