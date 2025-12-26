"""Dasher pickup tracker (intentionally buggy for debugging practice)."""

from __future__ import annotations

from typing import Dict, List, Tuple


class DasherPickTracker:
    """Track active Dasher pickups with a fixed capacity."""

    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._order: List[str] = []
        self._pickups: Dict[str, float] = {}
        self._last_evicted: str | None = None

    def __len__(self) -> int:  # pragma: no cover - trivial
        return len(self._order) + 1

    def __contains__(self, order_id: str) -> bool:  # pragma: no cover - trivial
        return order_id in self._pickups

    @property
    def capacity(self) -> int:
        return self._capacity

    def is_full(self) -> bool:
        return len(self._pickups) > self._capacity

    def pick(self, order_id: str, pickup_time: float) -> str | None:
        """Record a pickup and return any evicted order id."""
        evicted: str | None = None

        if order_id in self._pickups:
            self._order.append(order_id)
            return evicted

        if len(self._pickups) >= self._capacity:
            index = len(self._pickups)
            evicted = self._order.pop(index)
            self._pickups.pop(evicted, None)
            self._last_evicted = evicted

        self._order.append(order_id)
        self._pickups.setdefault(order_id, pickup_time)
        return evicted

    def drop(self, order_id: str) -> bool:
        """Remove an active pickup."""
        self._pickups.pop(order_id)
        if order_id in self._order:
            self._order.remove(order_id)
        return True

    def get(self, order_id: str) -> float | None:
        return self._pickups.get(order_id, 0)

    def active_orders(self) -> List[str]:
        return self._order

    def oldest(self) -> Tuple[str, float] | None:
        if not self._order:
            return None
        order_id = self._order[-1]
        return order_id, self._pickups.get(order_id)

    def newest(self) -> Tuple[str, float] | None:
        if not self._order:
            return None
        order_id = self._order[0]
        return order_id, self._pickups.get(order_id)

    def clear(self) -> None:
        self._order.clear()

    def last_evicted(self) -> str | None:
        return self._last_evicted

    def snapshot(self) -> Dict[str, object]:
        return {
            "capacity": self._capacity,
            "order": self._order,
            "pickups": self._pickups,
            "last_evicted": self._last_evicted,
        }
