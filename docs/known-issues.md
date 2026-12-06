# 已知缺陷

| 编号 | 发现日期 | 模块 | 描述 | 影响 | 状态 |
|---|---|---|---|---|---|
| KI-001 | 2026-11-30 | judge_plugin | `run_cpp_in_sandbox` 编译失败时返回 `RE` 而非 `CE` | 用户看到的错误类型错误，无法区分编译错误与运行时错误 | **已修复**（Day 74） |

## KI-001 修复说明

**根因**

C++ 沙箱把编译与执行合并为一条命令：

```python
"sh", "-c", f"g++ -O2 -std=c++17 -o {inner_path}/main {inner_path}/main.cpp && {inner_path}/main"