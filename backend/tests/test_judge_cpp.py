import os

import pytest

from app.plugins.judge_plugin.judge_cpp import judge_cpp

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("RUN_INTEGRATION"),
        reason="需要 Docker 沙箱镜像 judge-cpp，设置 RUN_INTEGRATION=1 启用",
    ),
]


CPP_AC = """
#include <iostream>
using namespace std;

int main() {
    int a, b;
    cin >> a >> b;
    cout << a + b << endl;
    return 0;
}
"""

CPP_WA = """
#include <iostream>
int main() {
    std::cout << 999 << std::endl;
    return 0;
}
"""

CPP_CE = """
#include <iostream>
int main() {
    std::cout << "no semicolon"
    return 0;
}
"""

CPP_RE_SEGV = """
#include <iostream>
int main() {
    int *p = nullptr;
    *p = 42;
    return 0;
}
"""

CPP_TLE = """
int main() {
    while (1) {}
    return 0;
}
"""


def test_cpp_ac():
    cases = [{"input_data": "1 2\n", "expected_output": "3\n"}]
    result = judge_cpp(CPP_AC, cases, timeout_s=10)
    assert result["status"] == "AC"
    assert result["passed_cases"] == 1


def test_cpp_wa():
    cases = [{"input_data": "", "expected_output": "3\n"}]
    result = judge_cpp(CPP_WA, cases, timeout_s=10)
    assert result["status"] == "WA"


def test_cpp_ce():
    """KI-001 回归测试：编译失败必须返回 CE，且带编译器输出。"""
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_cpp(CPP_CE, cases, timeout_s=10)

    assert result["status"] == "CE", f"期望 CE，实际 {result['status']}"
    assert result["passed_cases"] == 0
    assert result["error_message"], "CE 必须携带编译器输出"
    assert "error" in result["error_message"].lower()


def test_cpp_re_segv():
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_cpp(CPP_RE_SEGV, cases, timeout_s=10)
    assert result["status"] == "RE"


def test_cpp_tle():
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_cpp(CPP_TLE, cases, timeout_s=3)
    assert result["status"] == "TLE"


def test_cpp_runtime_error_not_ce():
    """KI-001 反向回归：运行期崩溃必须是 RE，不能被误判为 CE。"""
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_cpp(CPP_RE_SEGV, cases, timeout_s=10)

    assert result["status"] == "RE", "运行期崩溃必须是 RE，不能是 CE"
    assert result["error_message"] is None or "Runtime Error" in result["error_message"]