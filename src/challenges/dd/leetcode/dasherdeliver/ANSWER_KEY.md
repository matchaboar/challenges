The problem was a variation of finding local peaks.

Example:

order_ids = [3, 5, 1, 4, 2]
Eligible order = an order whose number is greater than its neighbors
→ eligible: 5, 4
Process the eligible order with the smallest value
→ process: 4

order_ids = [3, 5, 1, 2]
eligible orders = 5, 2
→ process: 2

order_ids = [3, 5, 1]
eligible orders = 5
→ process: 5

order_ids = [3, 1]
eligible orders = 3
→ process: 3

order_ids = [1]
eligible orders = 1
→ process: 1

Final output → [4, 2, 5, 3, 1]

Additional explanation notes from OP:

eligible_list = [5, 4]
→ after processing 1, 2 → [5, 2]

array = [-1]
arraylist = [3, 5, 1, 4, 2]
After marking processed elements:
→ [3, -1, -1, -1, 2]