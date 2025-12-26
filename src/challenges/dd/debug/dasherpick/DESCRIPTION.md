# Debug Dasher Pickups

You're given a buggy pickup tracker used to track which orders a Dasher (delivery driver) has picked up.
Each pickup has an `order_id` and `pickup_time` and the tracker enforces a fixed capacity.

## Your task
Fix the implementation so all tests pass.

## Expected behavior (high level)
- Active pickups are stored in insertion order (oldest -> newest).
- When the tracker is full and a new pickup arrives, evict the oldest pickup, then add the new one.
- If an existing `order_id` is picked again, update its pickup time without creating duplicates.
- Removing an order updates all internal structures consistently.
- Helper methods should not expose mutable internal state.
