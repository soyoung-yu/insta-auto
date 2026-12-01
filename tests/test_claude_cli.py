import json
import subprocess

import pytest

from hanip.claude_cli import ClaudeAuthError, ClaudeError, check_login, run_claude_json


def fake_runner(stdout, code=0, seen=None):
    def run(args, **kwargs):
        if seen is not None:
            seen.append(args)
        return subprocess.CompletedProcess(args, code, stdout=stdout, stderr="boom")

    return run


def test_parses_fenced_json():
    out = json.dumps({"result": '```json\n{"a": 1}\n```', "is_error": False})
    assert run_claude_json("x", runner=fake_runner(out)) == {"a": 1}


def test_parses_plain_json():
    out = json.dumps({"result": '[1, 2]', "is_error": False})
    assert run_claude_json("x", runner=fake_runner(out)) == [1, 2]


def test_calls_claude_print_mode_with_json_output():
    seen = []
    run_claude_json("hello", runner=fake_runner(json.dumps({"result": "{}"}), seen=seen))
    assert seen[0][:3] == ["claude", "-p", "hello"]
    assert "--output-format" in seen[0] and "json" in seen[0]


def test_invalid_json_raises_claude_error():
    out = json.dumps({"result": "죄송해요", "is_error": False})
    with pytest.raises(ClaudeError):
        run_claude_json("x", runner=fake_runner(out))


def test_is_error_raises():
    out = json.dumps({"result": "{}", "is_error": True})
    with pytest.raises(ClaudeError):
        run_claude_json("x", runner=fake_runner(out))


def test_nonzero_exit_raises():
    with pytest.raises(ClaudeError):
        run_claude_json("x", runner=fake_runner("", code=1))


def test_stdin_is_closed_so_claude_does_not_wait_for_input():
    seen = {}

    def run(args, **kwargs):
        seen.update(kwargs)
        return subprocess.CompletedProcess(args, 0, stdout=json.dumps({"result": "{}"}), stderr="")

    run_claude_json("x", runner=run)
    assert seen["stdin"] is subprocess.DEVNULL


def _proc(stdout, code=0):
    return lambda args, **k: subprocess.CompletedProcess(args, code, stdout=stdout, stderr="")


def test_logged_out_with_exit_1_raises_auth_error_with_reason():
    out = json.dumps({"is_error": True, "result": "Not logged in · Please run /login"})
    with pytest.raises(ClaudeAuthError, match="Not logged in"):
        run_claude_json("x", runner=_proc(out, code=1))


def test_other_failure_reports_result_text_instead_of_empty_stderr():
    out = json.dumps({"is_error": True, "result": "Overloaded"})
    with pytest.raises(ClaudeError, match="Overloaded") as e:
        run_claude_json("x", runner=_proc(out, code=1))
    assert not isinstance(e.value, ClaudeAuthError)


def test_check_login_raises_when_logged_out():
    with pytest.raises(ClaudeAuthError):
        check_login(runner=_proc(json.dumps({"loggedIn": False})))


def test_check_login_passes_when_logged_in_or_unknown():
    check_login(runner=_proc(json.dumps({"loggedIn": True})))
    check_login(runner=_proc("not json", code=1))
