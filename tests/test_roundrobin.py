from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from challenges.dd.roundrobin import RoundRobinBalancer, WeightedRoundRobinBalancer


# Passing tests (demonstrate partially working behavior)

def test_next_cycles_in_order_basic():
    rr = RoundRobinBalancer(["a", "b", "c"])
    assert [rr.next() for _ in range(4)] == ["a", "b", "c", "a"]


def test_peek_does_not_advance():
    rr = RoundRobinBalancer(["a", "b"])
    assert rr.peek() == "a"
    assert rr.next() == "a"


def test_reset_starts_over():
    rr = RoundRobinBalancer(["a", "b", "c"])
    assert rr.next() == "a"
    assert rr.next() == "b"
    rr.reset()
    assert rr.next() == "a"


def test_add_server_appends():
    rr = RoundRobinBalancer(["a", "b"])
    assert rr.next() == "a"
    rr.add_server("c")
    assert rr.next() == "b"
    assert rr.next() == "c"


def test_remove_server_existing():
    rr = RoundRobinBalancer(["a", "b", "c"])
    rr.remove_server("b")
    assert [rr.next() for _ in range(3)] == ["a", "c", "a"]


def test_len_returns_total():
    rr = RoundRobinBalancer(["a", "b", "c"])
    assert len(rr) == 3


def test_cycle_returns_expected_length_and_order():
    rr = RoundRobinBalancer(["x", "y"])
    assert rr.cycle(4) == ["x", "y", "x", "y"]


def test_next_on_empty_returns_none():
    rr = RoundRobinBalancer([])
    assert rr.next() is None


def test_active_servers_basic_sorted_input():
    rr = RoundRobinBalancer(["a", "b", "c"])
    rr.mark_down("b")
    assert rr.active_servers() == ["a", "c"]


def test_weighted_basic_sequence_sorted_input():
    rr = WeightedRoundRobinBalancer([("a", 2), ("b", 1)])
    assert [rr.next() for _ in range(3)] == ["a", "a", "b"]


def test_weighted_single_server():
    rr = WeightedRoundRobinBalancer({"a": 3})
    assert [rr.next() for _ in range(4)] == ["a", "a", "a", "a"]


def test_weighted_empty_returns_none():
    rr = WeightedRoundRobinBalancer({})
    assert rr.next() is None


# Failing tests (bugs to fix)

def test_start_index_negative_rejected():
    with pytest.raises(ValueError):
        RoundRobinBalancer(["a", "b"], start_index=-1)


def test_start_index_too_large_rejected():
    with pytest.raises(ValueError):
        RoundRobinBalancer(["a", "b"], start_index=2)


def test_next_skips_down():
    rr = RoundRobinBalancer(["a", "b", "c"])
    rr.mark_down("b")
    assert [rr.next() for _ in range(3)] == ["a", "c", "a"]


def test_peek_skips_down():
    rr = RoundRobinBalancer(["a", "b", "c"])
    rr.mark_down("a")
    assert rr.peek() == "b"


def test_all_down_returns_none():
    rr = RoundRobinBalancer(["a", "b"])
    rr.mark_down("a")
    rr.mark_down("b")
    assert rr.next() is None


def test_add_duplicate_ignored():
    rr = RoundRobinBalancer(["a", "b"])
    rr.add_server("a")
    assert len(rr) == 2


def test_remove_missing_raises_keyerror():
    rr = RoundRobinBalancer(["a", "b"])
    with pytest.raises(KeyError):
        rr.remove_server("c")


def test_remove_adjusts_index_after_removal_before_pointer():
    rr = RoundRobinBalancer(["a", "b", "c"])
    assert rr.next() == "a"
    assert rr.next() == "b"
    rr.remove_server("a")
    assert rr.next() == "c"


def test_servers_returns_copy():
    rr = RoundRobinBalancer(["a", "b"])
    servers = rr.servers
    servers.append("c")
    assert rr.servers == ["a", "b"]


def test_active_servers_preserves_original_order():
    rr = RoundRobinBalancer(["c", "a", "b"])
    rr.mark_down("a")
    assert rr.active_servers() == ["c", "b"]


def test_weighted_preserves_input_order():
    rr = WeightedRoundRobinBalancer([("b", 1), ("a", 1)])
    assert [rr.next() for _ in range(3)] == ["b", "a", "b"]


def test_weighted_rejects_non_positive():
    with pytest.raises(ValueError):
        WeightedRoundRobinBalancer([("a", 0)])
