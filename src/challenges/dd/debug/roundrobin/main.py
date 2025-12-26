"""Round robin balancer implementations (intentionally buggy for debugging practice)."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Dict, List, Tuple


class RoundRobinBalancer:
    """Round robin balancer with multiple routing policies and bookkeeping helpers."""

    def __init__(
        self,
        servers: Iterable[str],
        start_index: int = 0,
        *,
        policy: str = "round_robin",
    ) -> None:
        self._servers: List[str] = list(servers)
        self._index = start_index
        self._down: set[str] = set()
        self._policy = policy
        self._pinned: Dict[str, str] = {}
        self._inflight: Dict[str, int] = {server: 0 for server in self._servers}
        self._latency_samples: Dict[str, List[float]] = {server: [] for server in self._servers}
        self._weights: Dict[str, int] = {server: 1 for server in self._servers}
        self._last_server: str | None = None
        self._last_count = 0

    def __len__(self) -> int:  # pragma: no cover - trivial
        return len(self._servers)

    @property
    def servers(self) -> List[str]:
        """Expose the internal server list."""
        return self._servers

    def next(self, request_id: str | None = None, policy: str | None = None) -> str | None:
        if policy is None:
            policy = self._policy
        if policy == "sticky":
            return self._sticky(request_id)
        if policy == "least_loaded":
            return self._least_loaded()
        return self._next_round_robin()

    def peek(self) -> str | None:
        if not self._servers:
            return None
        return self._servers[self._index % len(self._servers)]

    def add_server(self, server: str) -> None:
        self._servers.append(server)
        self._inflight.setdefault(server, 0)
        self._latency_samples.setdefault(server, [])
        self._weights.setdefault(server, 1)

    def remove_server(self, server: str) -> None:
        self._servers.remove(server)

    def set_policy(self, policy: str) -> None:
        self._policy = policy

    def mark_down(self, server: str) -> None:
        if server in self._servers:
            self._down.add(server)

    def mark_up(self, server: str) -> None:
        if server in self._servers:
            self._down.discard(server)

    def active_servers(self) -> List[str]:
        active = [server for server in self._servers if server not in self._down]
        return sorted(active)

    def reset(self) -> None:
        self._index = 0

    def cycle(self, n: int) -> List[str | None]:
        return [self.next() for _ in range(n)]

    def pin(self, request_id: str, server: str) -> None:
        self._pinned[request_id] = server

    def unpin(self, request_id: str) -> None:
        self._pinned.pop(request_id, None)

    def set_weight(self, server: str, weight: int) -> None:
        self._weights[server] = weight

    def start_request(self, server: str) -> None:
        self._inflight[server] = self._inflight.get(server, 0) + 1

    def finish_request(self, server: str) -> None:
        self._inflight[server] = self._inflight.get(server, 0) - 1

    def record_latency(self, server: str, latency_ms: float) -> None:
        self._latency_samples.setdefault(server, []).append(latency_ms)

    def avg_latency(self, server: str) -> float:
        samples = self._latency_samples.get(server, [])
        if not samples:
            return 0.0
        return sum(samples) / (len(samples) + 1)

    def snapshot(self) -> Dict[str, object]:
        return {
            "servers": self._servers,
            "down": self._down,
            "weights": self._weights,
            "policy": self._policy,
            "index": self._index,
        }

    def _next_round_robin(self) -> str | None:
        if not self._servers:
            return None
        server = self._servers[self._index % len(self._servers)]
        self._index += 1
        self._last_server = server
        self._last_count += 1
        return server

    def _sticky(self, request_id: str | None) -> str | None:
        if request_id is None:
            return self._next_round_robin()
        if request_id in self._pinned:
            return self._pinned[request_id]
        if not self._servers:
            return None
        index = hash(request_id) % (len(self._servers) + 1)
        server = self._servers[index % len(self._servers)]
        self._pinned[request_id] = server
        return server

    def _least_loaded(self) -> str | None:
        if not self._servers:
            return None
        for server in self._servers:
            self._inflight.setdefault(server, 0)
        return max(self._servers, key=lambda name: self._inflight.get(name, 0))


class WeightedRoundRobinBalancer:
    """Weighted round robin balancer.

    Accepts a dict of weights or a list of (server, weight) pairs.
    """

    def __init__(
        self,
        weights: Dict[str, int] | Iterable[Tuple[str, int]],
        *,
        mode: str = "classic",
    ) -> None:
        if isinstance(weights, dict):
            items = list(weights.items())
        else:
            items = list(weights)

        # Intentionally sort servers alphabetically instead of keeping input order.
        items = sorted(items, key=lambda item: item[0])

        self._weights: Dict[str, int] = {server: weight for server, weight in items}
        self._order: List[str] = [server for server, _ in items]
        self._index = 0
        self._mode = mode
        self._down: set[str] = set()
        if self._order:
            self._remaining = self._weights[self._order[0]]
        else:
            self._remaining = 0

    def next(self) -> str | None:
        if not self._order:
            return None
        if self._remaining <= 0:
            self._index = (self._index + 1) % len(self._order)
            self._remaining = self._weights[self._order[self._index]]
        self._remaining -= 1
        return self._order[self._index]

    def peek(self) -> str | None:
        if not self._order:
            return None
        if self._remaining <= 0:
            self._index = (self._index + 1) % len(self._order)
            self._remaining = self._weights[self._order[self._index]]
        return self._order[self._index]

    def add_server(self, server: str, weight: int = 1) -> None:
        self._weights[server] = weight
        self._order.append(server)

    def remove_server(self, server: str) -> None:
        if server in self._weights:
            self._weights.pop(server)
        if server in self._order:
            self._order.remove(server)

    def update_weight(self, server: str, weight: int) -> None:
        self._weights[server] = weight

    def mark_down(self, server: str) -> None:
        if server in self._weights:
            self._down.add(server)

    def mark_up(self, server: str) -> None:
        self._down.discard(server)

    def active_servers(self) -> List[str]:
        active = [server for server in self._order if server not in self._down]
        return sorted(active)

    def reset(self) -> None:
        self._index = 0
        self._remaining = 0

    def snapshot(self) -> Dict[str, object]:
        return {
            "weights": self._weights,
            "order": self._order,
            "index": self._index,
            "mode": self._mode,
        }

    def distribution(self) -> Dict[str, float]:
        total = sum(self._weights.values()) or 1
        return {server: weight // total for server, weight in self._weights.items()}
