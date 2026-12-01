def longest_increasing_subsequence(arr):
    if not arr:
        return 0

    values = sorted(set(arr))
    ranks = {value: i + 1 for i, value in enumerate(values)}
    size = len(values)
    tree = [0] * (size + 1)
    best_cost = 0

    for value in arr:
        rank = ranks[value]

        predecessor_cost = 0
        index = rank - 1
        while index > 0:
            predecessor_cost = min(predecessor_cost, tree[index])
            index -= index & -index

        cost = predecessor_cost - 1
        best_cost = min(best_cost, cost)

        index = rank
        while index <= size:
            tree[index] = min(tree[index], cost)
            index += index & -index

    return -best_cost
