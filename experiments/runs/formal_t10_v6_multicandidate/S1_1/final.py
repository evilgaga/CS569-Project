def longest_increasing_subsequence(arr):
    if not arr:
        return 0

    values = sorted(set(arr))
    ranks = {value: rank for rank, value in enumerate(values, 1)}
    size = len(values)
    tree = [0] * (size + 1)
    longest = 0

    for value in arr:
        rank = ranks[value]

        predecessor_depth = 0
        index = rank - 1
        while index > 0:
            if tree[index] > predecessor_depth:
                predecessor_depth = tree[index]
            index -= index & -index

        depth = predecessor_depth + 1
        if depth > longest:
            longest = depth

        index = rank
        while index <= size:
            if depth > tree[index]:
                tree[index] = depth
            index += index & -index

    return longest
