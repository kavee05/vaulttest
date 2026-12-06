import sys, yaml
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "vaulttest"))
import generate_test as g

ROOT = Path(__file__).resolve().parents[1]
REQ = yaml.safe_load((ROOT / "requirements" / "REQ-JOY-01.yaml").read_text())
BOARD = yaml.safe_load((ROOT / "boards" / "mcbstm32f400.yaml").read_text())
GOOD = {"id": "TC-JOY-01", "requirement": "REQ-JOY-01", "steps": [
    {"action": "reset_board"}, {"action": "press", "input": "joystick_left", "hold_ms": 100},
    {"action": "release", "input": "joystick_left"}, {"action": "wait_ms", "value": 200}],
    "checks": [{"source": "lcd_text", "equals": "LEFT", "within_ms": 200}, {"source": "uart_log", "contains": "JOY:LEFT"}]}

def test_good_case_passes():
    assert g.validate(GOOD, REQ, BOARD) == []

def test_bad_input_caught():
    bad = {**GOOD, "steps": [{"action": "reset_board"}, {"action": "press", "input": "joystick_sideways"}]}
    assert any("unknown input" in e for e in g.validate(bad, REQ, BOARD))

def test_missing_reset_caught():
    bad = {**GOOD, "steps": GOOD["steps"][1:]}
    assert "first step must be reset_board" in g.validate(bad, REQ, BOARD)

def test_cloud_host_refused():
    import pytest
    with pytest.raises(SystemExit):
        g.check_local("https://api.openai.com")
