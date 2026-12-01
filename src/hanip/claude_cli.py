"""Call Claude Code in print mode (`claude -p`) and parse a JSON answer.

Uses the user's Claude Code subscription on this Mac; no API key.
"""

from __future__ import annotations

import json
import re
import subprocess
from typing import Any

FENCE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


class ClaudeError(Exception):
    pass


class ClaudeAuthError(ClaudeError):
    """Claude Code is not logged in. Retrying won't help; a person has to run /login."""


LOGIN_HINT = "터미널에서 claude 실행 → /login 으로 다시 로그인한 뒤 python -m hanip run"


def _looks_logged_out(text: str) -> bool:
    return "not logged in" in text.lower() or "/login" in text


def check_login(*, runner=subprocess.run, timeout: int = 30) -> None:
    """Raise ClaudeAuthError if `claude auth status` says logged out. Unknown status doesn't block."""
    try:
        proc = runner(
            ["claude", "auth", "status"], capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL
        )
        status = json.loads(proc.stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError, TypeError):
        return
    if isinstance(status, dict) and status.get("loggedIn") is False:
        raise ClaudeAuthError(f"Claude 로그인이 풀려 있어요. {LOGIN_HINT}")


def run_claude_json(prompt: str, *, runner=subprocess.run, timeout: int = 600) -> Any:
    args = ["claude", "-p", prompt, "--output-format", "json"]
    try:
        proc = runner(args, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ClaudeError(f"claude 실행 실패: {e}") from e
    try:
        envelope = json.loads(proc.stdout)
    except json.JSONDecodeError:
        envelope = None
    # With --output-format json the real error is in stdout's "result", not stderr.
    reason = str(envelope.get("result", "")) if isinstance(envelope, dict) else ""
    if proc.returncode != 0 or (isinstance(envelope, dict) and envelope.get("is_error")):
        detail = reason or proc.stderr[-500:] or proc.stdout[:300]
        if _looks_logged_out(detail):
            raise ClaudeAuthError(f"Claude 로그인이 풀려 있어요({detail}). {LOGIN_HINT}")
        raise ClaudeError(f"claude 오류(종료 코드 {proc.returncode}): {detail}")
    if not isinstance(envelope, dict):
        raise ClaudeError(f"claude 출력이 JSON이 아님: {proc.stdout[:300]}")
    text = envelope.get("result", "")
    m = FENCE.search(text)
    if m:
        text = m.group(1)
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ClaudeError(f"답변이 JSON이 아님: {text[:300]}") from e
