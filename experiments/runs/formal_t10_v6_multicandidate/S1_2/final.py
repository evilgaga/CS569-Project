def longest_increasing_subsequence(arr):
    if not arr:
        return 0

    labels = sorted(set(arr))
    ranks = {value: i for i, value in enumerate(labels, 1)}
    size = len(labels)
    tree = [0] * (size + 1)
    answer = 0

    for value in arr:
        rank = ranks[value]

        # Maximum depth among earlier vertices with smaller labels.
        index = rank - 1
        predecessor_depth = 0
        while index > 0:
            if tree[index] > predecessor_depth:
                predecessor_depth = tree[index]
            index -= index & -index

        depth = predecessor_depth + 1
        if depth > answer:
            answer = depth

        # Make this vertex's depth available to subsequent vertices.
        index = rank
        while index <= size:
            if depth > tree[index]:
                tree[index] = depth
            index += index & -index

    return answer
