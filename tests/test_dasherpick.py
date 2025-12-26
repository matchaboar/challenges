from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from challenges.dd.dasherpick import DasherPickTracker


# Passing tests (demonstrate partially working behavior)

def test_pick_adds_in_insertion_order():
    tracker = DasherPickTracker(3)
    tracker.pick("a", 1.0)
    tracker.pick("b", 2.0)
    assert tracker.active_orders() == ["a", "b"]


def test_get_returns_existing_time():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 9.5)
    assert tracker.get("a") == 9.5


def test_contains_for_existing():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    assert "a" in tracker


def test_pick_returns_none_when_room():
    tracker = DasherPickTracker(2)
    assert tracker.pick("a", 1.0) is None


def test_capacity_property():
    tracker = DasherPickTracker(5)
    assert tracker.capacity == 5


# Failing tests (bugs to fix)

def test_capacity_requires_positive():
    with pytest.raises(ValueError):
        DasherPickTracker(0)


def test_len_matches_pickup_count():
    tracker = DasherPickTracker(3)
    tracker.pick("a", 1.0)
    tracker.pick("b", 2.0)
    assert len(tracker) == 2


def test_is_full_at_capacity():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    tracker.pick("b", 2.0)
    assert tracker.is_full() is True


def test_pick_evicts_oldest_when_full():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    tracker.pick("b", 2.0)
    evicted = tracker.pick("c", 3.0)
    assert evicted == "a"
    assert tracker.active_orders() == ["b", "c"]


def test_pick_updates_existing_time_without_duplicates():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    tracker.pick("a", 9.0)
    assert tracker.get("a") == 9.0
    assert tracker.active_orders() == ["a"]


def test_drop_missing_returns_false():
    tracker = DasherPickTracker(2)
    assert tracker.drop("missing") is False


def test_drop_removes_all_occurrences():
    tracker = DasherPickTracker(3)
    tracker.pick("a", 1.0)
    tracker.pick("a", 2.0)
    tracker.pick("b", 3.0)
    tracker.drop("a")
    assert "a" not in tracker.active_orders()
    assert tracker.get("a") is None


def test_active_orders_returns_copy():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    orders = tracker.active_orders()
    orders.append("b")
    assert tracker.active_orders() == ["a"]


def test_oldest_returns_first_pick():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    tracker.pick("b", 2.0)
    assert tracker.oldest() == ("a", 1.0)


def test_newest_returns_last_pick():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    tracker.pick("b", 2.0)
    assert tracker.newest() == ("b", 2.0)


def test_clear_empties_all():
    tracker = DasherPickTracker(2)
    tracker.pick("a", 1.0)
    tracker.clear()
    assert tracker.active_orders() == []
    assert tracker.get("a") is None


def test_get_missing_returns_none():
    tracker = DasherPickTracker(2)
    assert tracker.get("missing") is None
