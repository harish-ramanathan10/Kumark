"""The laptop and screen stay on while Kumark runs (Windows only)."""
import ctypes
import types

from station import awake


def test_asks_windows_to_stay_awake_then_lets_go(monkeypatch):
    calls = []
    fake = types.SimpleNamespace(kernel32=types.SimpleNamespace(SetThreadExecutionState=lambda f: calls.append(f) or 1))
    monkeypatch.setattr(awake.sys, "platform", "win32")
    monkeypatch.setattr(ctypes, "windll", fake, raising=False)
    assert awake.keep_awake(True) is True
    assert awake.keep_awake(False) is True
    assert calls == [awake.ES_CONTINUOUS | awake.ES_SYSTEM_REQUIRED | awake.ES_DISPLAY_REQUIRED, awake.ES_CONTINUOUS]


def test_does_nothing_elsewhere(monkeypatch):
    monkeypatch.setattr(awake.sys, "platform", "darwin")
    assert awake.keep_awake(True) is False
