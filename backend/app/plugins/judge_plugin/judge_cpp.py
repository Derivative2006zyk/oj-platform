# backend/app/plugins/judge_plugin/judge_cpp.py

from typing import List, Optional

from app.plugins.judge_plugin.sandbox import run_cpp_in_sandbox


def _normalize_output(s: str) -> str:
    lines = s.replace("\r\n", "\n").split("\n")
    lines = [line.rstrip() for line in lines]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def judge_cpp(
    code: str,
    test_cases: List[dict],
    timeout_s: int = 5,
) -> dict:
    """判 C++ 代码。"""
    total = len(test_cases)
    if total == 0:
        return {
            "status": "AC",
            "passed_cases": 0,
            "total_cases": 0,
            "runtime_ms": 0,
            "error_message": None,
        }

    first_input = test_cases[0].get("input_data") or ""
    first_result = run_cpp_in_sandbox(code, first_input, timeout_s=timeout_s)

    if first_result.status == "CE":
        return {
            "status": "CE",
            "passed_cases": 0,
            "total_cases": total,
            "runtime_ms": 0,
            "error_message": (first_result.compile_error or first_result.stderr or "")[:2000],
        }

    passed = 0
    max_runtime = first_result.runtime_ms
    first_error: Optional[str] = None
    final_status = "AC"

    def check_one(idx: int, result) -> bool:
        nonlocal max_runtime, first_error, final_status
        max_runtime = max(max_runtime, result.runtime_ms)

        if result.status == "TLE":
            final_status = "TLE"
            first_error = f"Test case #{idx}: Time Limit Exceeded"
            return False
        if result.status == "MLE":
            final_status = "MLE"
            first_error = f"Test case #{idx}: Memory Limit Exceeded"
            return False
        if result.status == "RE":
            final_status = "RE"
            first_error = f"Test case #{idx}: Runtime Error (exit={result.exit_code})"
            return False

        expected = _normalize_output(test_cases[idx - 1].get("expected_output") or "")
        actual = _normalize_output(result.stdout)

        if expected != actual:
            final_status = "WA"
            first_error = f"Test case #{idx}: Wrong Answer"
            return False

        return True

    if check_one(1, first_result):
        passed += 1

    if passed < total and final_status == "AC":
        for i in range(2, total + 1):
            case = test_cases[i - 1]
            result = run_cpp_in_sandbox(
                code, case.get("input_data") or "", timeout_s=timeout_s
            )
            if check_one(i, result):
                passed += 1
            else:
                break

    return {
        "status": final_status,
        "passed_cases": passed,
        "total_cases": total,
        "runtime_ms": max_runtime,
        "error_message": first_error,
    }