def longest_increasing_subsequence(arr):
    values = sorted(set(arr))
    ranks = {value: index + 1 for index, value in enumerate(values)}
    size = len(values)
    tree = [0] * (size + 1)
    best = 0
    for value in arr:
        rank = ranks[value]
        index = rank - 1
        previous = 0
        while index > 0:
            previous = max(previous, tree[index])
            index -= index & -index
        current = previous + 1
        best = max(best, current)
        index = rank
        while index <= size:
            tree[index] = max(tree[index], current)
            index += index & -index
    return best
