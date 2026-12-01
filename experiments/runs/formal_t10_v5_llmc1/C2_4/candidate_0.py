def longest_increasing_subsequence(arr):
    if not arr:
        return 0

    values = sorted(set(arr))
    ranks = {value: i + 1 for i, value in enumerate(values)}
    size = len(values)
    tree = [0] * (size + 1)
    answer = 0

    for value in arr:
        rank = ranks[value]

        best = 0
        index = rank - 1
        while index > 0:
            best = max(best, tree[index])
            index -= index & -index

        length = best + 1
        answer = max(answer, length)

        index = rank
        while index <= size:
            tree[index] = max(tree[index], length)
            index += index & -index

    return answer
