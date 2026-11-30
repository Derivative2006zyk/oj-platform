import asyncio

import pytest

from app.core.event_bus import EventBus, get_event_bus


@pytest.mark.asyncio
async def test_publish_and_subscribe():
    bus = EventBus(redis_url="redis://localhost:6379/1")
    await bus.connect()

    received = []

    async def handler(payload: dict):
        received.append(payload)

    bus.subscribe("test.channel", handler)
    await bus.start_listening()

    await bus.publish("test.channel", {"a": 1})

    for _ in range(50):
        if received:
            break
        await asyncio.sleep(0.02)

    assert len(received) == 1
    assert received[0]["a"] == 1

    await bus.disconnect()


@pytest.mark.asyncio
async def test_multiple_handlers_same_channel():
    bus = EventBus(redis_url="redis://localhost:6379/1")
    await bus.connect()

    hits = []

    async def h1(payload: dict):
        hits.append(("h1", payload))

    async def h2(payload: dict):
        hits.append(("h2", payload))

    bus.subscribe("multi.channel", h1)
    bus.subscribe("multi.channel", h2)
    await bus.start_listening()

    await bus.publish("multi.channel", {"n": 1})

    for _ in range(50):
        if len(hits) >= 2:
            break
        await asyncio.sleep(0.02)

    assert len(hits) == 2

    await bus.disconnect()


@pytest.mark.asyncio
async def test_list_subscribed_channels():
    bus = EventBus(redis_url="redis://localhost:6379/1")
    await bus.connect()
    await bus.start_listening()

    async def handler(payload: dict):
        pass

    bus.subscribe("ch.a", handler)
    bus.subscribe("ch.b", handler)

    assert set(bus.list_subscribed_channels()) == {"ch.a", "ch.b"}

    bus.clear_handlers()
    assert bus.list_subscribed_channels() == []

    await bus.disconnect()


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """/health 只保证返回 status=ok。

    Day 47 简化了 /health（移除了 redis 字段），此处断言随之收缩。
    """
    res = await client.get("/health")
    assert res.status_code == 200

    data = res.json()
    assert data["status"] == "ok"