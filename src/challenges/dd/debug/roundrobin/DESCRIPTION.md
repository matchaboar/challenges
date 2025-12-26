# Debug Round Robin Load Balancer (Expanded)

This challenge mirrors a common interview debugging prompt: a round-robin scheduler
that should send each request to the next server in order. The supplied code is
intentionally buggy and now includes extra features that often appear as follow-ups
in interviews.

## Scenario
You own a tiny load balancer used by a service mesh. Requests should normally be
distributed in round-robin order, but the team also added:
- Sticky routing by request ID
- A least-loaded policy that uses in-flight counts
- Basic health tracking (mark up/down)
- Weighted routing for uneven server capacity
- Simple latency statistics

The code compiles but does not behave correctly under many edge cases.

## Provided components
### RoundRobinBalancer
Supports:
- `next()` and `peek()` for basic round-robin
- `add_server()` / `remove_server()`
- `mark_down()` / `mark_up()` and `active_servers()`
- Policy selection (`round_robin`, `sticky`, `least_loaded`)
- Sticky pins (`pin()`, `unpin()`)
- In-flight tracking (`start_request()`, `finish_request()`)
- Latency sampling (`record_latency()`, `avg_latency()`)

### WeightedRoundRobinBalancer
Supports:
- Weighted routing for uneven capacity
- Updates to membership and weights
- Health tracking hooks (down/up)
- Snapshot and distribution helpers

## Expected behavior (high level)
Use this as a guide while debugging:
- `next()` should be deterministic and fair for a fixed membership list.
- Down servers should never receive traffic.
- The index should not drift when servers are removed.
- Sticky routing should only point at active servers.
- Weights should influence routing order without starving any server.
- Helper methods should not expose mutable internal state.

## Example flow
Servers: `[a, b, c]`
1) Round robin: `a -> b -> c -> a`
2) Mark `b` down: `a -> c -> a`
3) Add `d`: `c -> a -> d -> c` (continues from current index)
4) Weighted example: weights `{a: 2, b: 1}` -> `a, a, b, a, a, b, ...`

## Debug focus areas
1. Concurrency / race conditions (non-atomic index updates)
2. Indexing mistakes (overflow, bad modulo, negative indices)
3. Dynamic membership (add/remove while iterating)
4. Health checks (skipping down nodes)
5. Uneven load (weights, slow servers, skewed traffic)
6. Sticky routing correctness (pins on down/removed servers)
7. Stats correctness (in-flight counters, latency averages)

## Follow-up discussion prompts
- Why round robin breaks with churn
- Cache misses and reshuffling
- When to use consistent hashing instead
