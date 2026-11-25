"""Job queue: a Redis list in containers, a deque for tests.

The queue only carries job ids. The job itself lives in the store, so a lost
queue entry can be recovered by re-queuing "stale" jobs (see worker.py).
"""
from __future__ import annotations

import threading
from collections import deque
from typing import Protocol


class JobQueue(Protocol):
    def ping(self) -> None: ...
    def push(self, job_id: str) -> None: ...
    def pop(self, timeout: int = 5) -> str | None: ...
    def depth(self) -> int: ...


class MemoryQueue:
    def __init__(self) -> None:
        self._items: deque[str] = deque()
        self._cond = threading.Condition()

    def ping(self) -> None:
        return None

    def push(self, job_id: str) -> None:
        with self._cond:
            self._items.appendleft(job_id)
            self._cond.notify()

    def pop(self, timeout: int = 5) -> str | None:
        with self._cond:
            if not self._items:
                self._cond.wait(timeout)
            return self._items.pop() if self._items else None

    def depth(self) -> int:
        with self._cond:
            return len(self._items)


class RedisQueue:
    def __init__(self, url: str, name: str = "jobs") -> None:
        import redis  # lazy import: unit tests do not need the Redis client

        self._name = name
        self._redis = redis.Redis.from_url(url, decode_responses=True,
                                           socket_connect_timeout=3, health_check_interval=30)

    def ping(self) -> None:
        self._redis.ping()

    def push(self, job_id: str) -> None:
        self._redis.lpush(self._name, job_id)

    def pop(self, timeout: int = 5) -> str | None:
        item = self._redis.brpop([self._name], timeout=timeout)
        return item[1] if item else None

    def depth(self) -> int:
        return int(self._redis.llen(self._name))
