# backend/tests/test_judge_python.py
import os

import pytest

from app.plugins.judge_plugin.judge_python import judge_python

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("RUN_INTEGRATION"),
        reason="需要 Docker 沙箱镜像 judge-python，设置 RUN_INTEGRATION=1 启用",
    ),
]


PY_AC = """
a, b = map(int, input().split())
print(a + b)
"""

PY_WA = """
print(999)
"""

PY_RE = """
raise RuntimeError("boom")
"""

PY_CE = """
def broken(
"""

PY_TLE = """
while True:
    pass
"""


def test_python_ac():
    cases = [{"input_data": "1 2\n", "expected_output": "3\n"}]
    result = judge_python(PY_AC, cases, timeout_s=10)
    assert result["status"] == "AC"
    assert result["passed_cases"] == 1


def test_python_wa():
    cases = [{"input_data": "", "expected_output": "3\n"}]
    result = judge_python(PY_WA, cases, timeout_s=10)
    assert result["status"] == "WA"


def test_python_re():
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_python(PY_RE, cases, timeout_s=10)
    assert result["status"] == "RE"


def test_python_ce():
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_python(PY_CE, cases, timeout_s=10)
    assert result["status"] == "CE"


def test_python_tle():
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_python(PY_TLE, cases, timeout_s=2)
    assert result["status"] == "TLE"


def test_python_multiple_cases():
    cases = [
        {"input_data": "1 2\n", "expected_output": "3\n"},
        {"input_data": "10 20\n", "expected_output": "30\n"},
    ]
    result = judge_python(PY_AC, cases, timeout_s=10)
    assert result["status"] == "AC"
    assert result["passed_cases"] == 2


def test_python_runtime_error_not_ce():
    """运行期异常必须是 RE，不能是 CE。"""
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_python(PY_RE, cases, timeout_s=10)
    assert result["status"] == "RE"
    assert result["status"] != "CE"