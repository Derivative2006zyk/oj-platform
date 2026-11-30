"""Day 70 冲突合并的后端契约测试。

冻结三件事：
1. 版本不一致返回 409，且 detail 是结构化对象
2. detail.conflict.server 包含全部可合并字段
3. 成功更新时版本号自增

注意：service.create_problem / update_problem 都会 publish 事件，
因此需要 event_bus fixture 保持总线连通。
"""
import pytest

from app.plugins.problem_plugin import service
from app.schemas.problem import ProblemCreate, ProblemUpdate

# 与前端 merge.ts 的 MERGEABLE_FIELDS 必须保持一致
MERGEABLE_FIELDS = {
    "title",
    "category_id",
    "bank_id",
    "paper_id",
    "difficulty",
    "description",
    "answer",
    "explanation",
    "tags",
    "options",
    "blanks",
}


async def _create_problem(db, title="conflict_target"):
    return await service.create_problem(
        db,
        ProblemCreate(
            title=title,
            category_id=1,
            description="初始描述",
            type="algorithm",
            difficulty=1,
            tags=["t1"],
            test_cases=[],
        ),
    )


async def test_update_with_stale_version_returns_conflict_snapshot(db_session, event_bus):
    problem = await _create_problem(db_session)
    stale_version = problem.version

    # 第一次更新成功，版本 +1
    await service.update_problem(
        db_session,
        problem.id,
        ProblemUpdate(title="第一次修改", version=stale_version),
    )

    # 用旧版本再改 → 应 409
    with pytest.raises(Exception) as exc:
        await service.update_problem(
            db_session,
            problem.id,
            ProblemUpdate(title="过期修改", version=stale_version),
        )

    err = exc.value
    assert getattr(err, "status_code", None) == 409

    detail = err.detail
    assert isinstance(detail, dict), "409 的 detail 必须是结构化对象"
    assert "conflict" in detail

    conflict = detail["conflict"]
    assert conflict["problem_id"] == problem.id
    assert conflict["client_version"] == stale_version
    assert conflict["server_version"] == stale_version + 1
    assert conflict["server"]["title"] == "第一次修改"


async def test_conflict_snapshot_contains_all_mergeable_fields(db_session, event_bus):
    problem = await _create_problem(db_session, title="字段完整性")
    base_version = problem.version

    await service.update_problem(
        db_session,
        problem.id,
        ProblemUpdate(description="新描述", version=base_version),
    )

    with pytest.raises(Exception) as exc:
        await service.update_problem(
            db_session,
            problem.id,
            ProblemUpdate(title="过期", version=base_version),
        )

    snapshot = exc.value.detail["conflict"]["server"]

    missing = MERGEABLE_FIELDS - set(snapshot.keys())
    assert not missing, f"冲突快照缺少可合并字段：{missing}"

    assert "version" in snapshot, "快照必须包含 version，前端合并时要用它覆盖"


async def test_sequential_updates_increment_version(db_session, event_bus):
    problem = await _create_problem(db_session)
    start_version = problem.version

    for i in range(3):
        await service.update_problem(
            db_session,
            problem.id,
            ProblemUpdate(title=f"第{i + 1}次", version=start_version + i),
        )

    model = type(problem)
    refreshed = await db_session.get(model, problem.id)
    await db_session.refresh(refreshed)
    assert refreshed.version == start_version + 3


async def test_update_nonexistent_problem_returns_none(db_session):
    # 不涉及事件发布，无需 event_bus
    result = await service.update_problem(
        db_session,
        999999,
        ProblemUpdate(title="不存在", version=1),
    )
    assert result is None