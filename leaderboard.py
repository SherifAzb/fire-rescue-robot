"""Persistent leaderboard backed by a JSON file in a public GitHub repo.

Every finished game is appended to ``scores.json`` in
``SherifAzb/fire-rescue-leaderboard`` through the GitHub contents API, so the
table survives app restarts and is shared by every visitor. The app needs a
``GITHUB_TOKEN`` secret with contents write access to that repo.
"""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.request

REPO = 'SherifAzb/fire-rescue-leaderboard'
PATH = 'scores.json'
API = f'https://api.github.com/repos/{REPO}/contents/{PATH}'
MAX_ROWS = 300


def _request(url, token, method='GET', payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('Authorization', f'token {token}')
    req.add_header('Accept', 'application/vnd.github+json')
    req.add_header('User-Agent', 'fire-rescue-robot')
    if data:
        req.add_header('Content-Type', 'application/json')
    with urllib.request.urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode())


def load(token):
    """Return ``(rows, sha, error)``. ``error`` is None when the read worked."""
    if not token:
        return [], None, 'no token configured'
    try:
        info = _request(API, token)
        blob = base64.b64decode(info['content']).decode('utf-8')
        data = json.loads(blob)
    except Exception as exc:  # noqa: BLE001 - any failure means "offline"
        return [], None, str(exc)[:120]
    rows = []
    for row in data.get('scores', []):
        if isinstance(row, dict) and row.get('name'):
            rows.append(row)
    return rows, info.get('sha'), None


def add(row, token, attempts=3):
    """Append one score. Returns ``(rows, error)``."""
    if not token:
        return [], 'no token configured'
    for _ in range(attempts):
        rows, sha, err = load(token)
        if err:
            return [], err
        rows.append(row)
        rows = rows[-MAX_ROWS:]
        payload = {
            'message': f'score: {row.get("name", "?")} {row.get("points", 0)}',
            'content': base64.b64encode(
                json.dumps({'scores': rows}, indent=2, ensure_ascii=False).encode()
            ).decode(),
            'sha': sha,
        }
        try:
            _request(API, token, method='PUT', payload=payload)
            return rows, None
        except urllib.error.HTTPError as exc:
            if exc.code in (409, 422):
                continue  # another write landed first; retry with the fresh sha
            return [], f'GitHub said HTTP {exc.code}'
        except Exception as exc:  # noqa: BLE001
            return [], str(exc)[:120]
    return [], 'too many writes at once, try again'
