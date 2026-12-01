def longest_increasing_subsequence(arr):
    if not arr:
        return 0

    values = sorted(set(arr))
    ranks = {value: rank for rank, value in enumerate(values, 1)}
    size = len(values)
    tree = [0] * (size + 1)
    best = 0

    for value in arr:
        rank = ranks[value]

        predecessor_best = 0
        index = rank - 1
        while index > 0:
            if tree[index] > predecessor_best:
                predecessor_best = tree[index]
            index -= index & -index

        length = predecessor_best + 1
        if length > best:
            best = length

        index = rank
        while index <= size:
            if length > tree[index]:
                tree[index] = length
            index += index & -index

    return best
