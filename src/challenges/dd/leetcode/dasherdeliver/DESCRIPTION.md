# Dasher Deliver: Peak Picker

Dashers line up their delivery bags in a row. Each bag has a unique order ID
that also represents its "urgency score." The dispatcher follows a quirky rule:
at any moment, a bag is **eligible** if its score is strictly greater than its
immediate neighbor(s). Among all eligible bags, the dispatcher always picks the
smallest ID to deliver next.

When a bag is delivered, it is removed and the remaining bags slide together.
This can create new eligible bags. Keep delivering until none remain.

Your task: **return the full delivery order**.

## Eligibility rule
- A bag in the middle is eligible if it is greater than both neighbors.
- A bag on either end is eligible if it is greater than its single neighbor.
- A single bag is always eligible.

## Example walkthrough
Input: `order_ids = [3, 5, 1, 4, 2]`

Eligible peaks: `5` and `4` -> deliver the smaller one: `4`
Remaining: `[3, 5, 1, 2]`

Eligible peaks: `5` and `2` -> deliver `2`
Remaining: `[3, 5, 1]`

Eligible peaks: `5` -> deliver `5`
Remaining: `[3, 1]`

Eligible peaks: `3` -> deliver `3`
Remaining: `[1]`

Eligible peaks: `1` -> deliver `1`

Output: `[4, 2, 5, 3, 1]`

## More examples
- Input: `[3, 5, 1, 2]` -> Output: `[2, 5, 3, 1]`
- Input: `[3, 5, 1]` -> Output: `[5, 3, 1]`
- Input: `[3, 1]` -> Output: `[3, 1]`
- Input: `[1]` -> Output: `[1]`

## Function signature (Python)
```python
def dasher_deliver(order_ids: list[int]) -> list[int]:
    ...
```

## Constraints
- `1 <= n <= 200000`
- All IDs are distinct.
- `1 <= order_ids[i] <= 200000`

## Interviewer test cases
Use these to validate candidate solutions:
- `[2, 1]` -> `[2, 1]`
- `[1, 3, 2]` -> `[3, 2, 1]`
- `[4, 1, 3, 2]` -> `[3, 2, 4, 1]`
- `[5, 1, 4, 2, 3]` -> `[3, 4, 2, 5, 1]`
