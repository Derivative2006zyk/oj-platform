import os

import pytest

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not os.getenv("RUN_INTEGRATION"),
        reason="需要 Docker 沙箱镜像 judge-java，设置 RUN_INTEGRATION=1 启用",
    ),
]

from app.plugins.judge_plugin.judge_java import judge_java


JAVA_EMPTY_OUTPUT = """
public class Main {
    public static void main(String[] args) {
    }
}
"""

JAVA_TRAILING_SPACE = """
public class Main {
    public static void main(String[] args) {
        System.out.print("3   ");
    }
}
"""

JAVA_MULTI_LINE = """
public class Main {
    public static void main(String[] args) {
        System.out.println(1);
        System.out.println(2);
    }
}
"""


def test_java_empty_output_matches_empty_expected():
    cases = [{"input_data": "", "expected_output": ""}]
    result = judge_java(JAVA_EMPTY_OUTPUT, cases, timeout_s=10)
    assert result["status"] == "AC"


def test_java_trailing_space_ignored():
    cases = [{"input_data": "", "expected_output": "3\n"}]
    result = judge_java(JAVA_TRAILING_SPACE, cases, timeout_s=10)
    assert result["status"] == "AC"


def test_java_multiline_output():
    cases = [{"input_data": "", "expected_output": "1\n2\n"}]
    result = judge_java(JAVA_MULTI_LINE, cases, timeout_s=10)
    assert result["status"] == "AC"